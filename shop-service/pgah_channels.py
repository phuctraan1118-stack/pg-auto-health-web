"""Sales channels in the admin (/api/shop/admin/channels): one shared stock count, and TikTok Shop products.

The owner enters how many kits can still be sold. From then on every web, hand-typed and TikTok order
takes its kits off that number, and TikTok is told the new number. Nothing is limited until the owner
has entered one. A cancelled order gives its kits back; a returned one does not, because the kit may be
faulty: the owner corrects the number after looking at it.

Web and hand-typed orders: what paid and COD orders take now, minus what they took at the count.
TikTok: stock_holds has one row per order and SKU, with what it takes now (`qty`) and what was already
taken off when the owner counted (`base`).
"""
import html
import json
import logging
import re
import secrets
import sqlite3
import threading
import time
from datetime import datetime

from pgah_admin import ADMIN, MARKET_SQL, VN, money, now_iso, when
from pgah_icons import icon
from pgah_tiktok import CALLBACK, STOCK_OK, TikTokError, TikTokUnknown

log = logging.getLogger('pgah-shop.channels')
CHANNELS = ADMIN + '/channels'
CHECK_SECONDS = 20                 # look for a changed number; no network
SYNC_SECONDS = 300                 # ask TikTok for new orders
REPEAT_SECONDS = 1800              # the same number is not sent again sooner, see _push
OVERLAP_SECONDS = 3600
FIRST_DAYS = 30
STATE_SECONDS = 1800
MAX_STOCK = 99999
MIN_PRICE, MAX_PRICE = 1000, 180_000_000
STATUS = {'ACTIVATE': ('good', 'Đang bán'), 'PENDING': ('wait', 'Chờ TikTok duyệt'), 'FAILED': ('stop', 'TikTok từ chối'),
          'DRAFT': ('', 'Bản nháp'), 'SELLER_DEACTIVATED': ('', 'Đang tắt bán'),
          'PLATFORM_DEACTIVATED': ('stop', 'TikTok đã tắt'), 'FREEZE': ('stop', 'TikTok đã khóa'),
          'DELETED': ('stop', 'Đã xóa trên TikTok')}
UNKNOWN = 'TikTok chưa trả lời. Bấm Cập nhật ngay để xem đã đổi chưa.'

SCHEMA = """
CREATE TABLE IF NOT EXISTS stock_holds (
  ref TEXT PRIMARY KEY,            -- TikTok order id:sku id
  sku_id TEXT NOT NULL,
  qty INTEGER NOT NULL,
  base INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS channel_skus (
  sku_id TEXT PRIMARY KEY,
  product_id TEXT NOT NULL,
  title TEXT NOT NULL,
  seller_sku TEXT,
  status TEXT NOT NULL,
  reason TEXT,                     -- why TikTok refused it
  image TEXT,
  price INTEGER,
  qty INTEGER,                     -- what TikTok can still sell
  held INTEGER,                    -- in TikTok orders not finished yet
  warehouse TEXT,                  -- empty when there is not exactly one
  linked INTEGER NOT NULL DEFAULT 0,   -- follows the shared count
  pushed INTEGER,
  pushed_at REAL,
  note TEXT
);
"""

HAND = 'hand'                      # sku_id in stock_holds of TikTok orders typed in by the owner, see pgah_ttorder
WEB_TAKEN = f"SELECT COALESCE(SUM(qty),0) FROM orders WHERE method NOT IN {MARKET_SQL} AND status IN ('paid','cod') AND fulfilment<>'cancelled'"
SHOPEE_TAKEN = "SELECT COALESCE(SUM(qty),0) FROM orders WHERE method='shopee' AND fulfilment<>'cancelled'"


def to_price(value):
    try:
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return None


def whole(text, low, high):
    """A typed whole number such as "349.000", or None."""
    text = re.sub(r'[.\s]|đ$', '', (text or '').strip())
    return int(text) if text.isascii() and text.isdigit() and len(text) < 12 and low <= int(text) <= high else None


class ChannelsMixin:
    """Needs cfg, store, tiktok, channel_lock, channels_wake and _shell from App."""

    # ------------------------------------------------------------ shared count
    @staticmethod
    def _setting(db, key):
        r = db.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
        return json.loads(r['value']) if r else None

    @staticmethod
    def _keep(db, key, value):
        db.execute('INSERT OR REPLACE INTO settings(key,value,at) VALUES(?,?,?)', (key, json.dumps(value), now_iso()))

    def _taken(self, db, count):
        """Kits taken since the count, by channel."""
        return {'web': db.execute(WEB_TAKEN).fetchone()[0] - count['web'],
                'shopee': db.execute(SHOPEE_TAKEN).fetchone()[0] - count.get('shopee', 0),      # counts made before Shopee have no key
                'tiktok': db.execute('SELECT COALESCE(SUM(qty-base),0) FROM stock_holds WHERE sku_id=? OR sku_id IN'
                                     ' (SELECT sku_id FROM channel_skus WHERE linked=1)', (HAND,)).fetchone()[0]}

    @staticmethod
    def tiktok_counted(db, ref):
        """The row of this TikTok order that the connection keeps and the shared count uses, or None."""
        return db.execute('SELECT ref FROM stock_holds WHERE ref LIKE ? AND sku_id IN (SELECT sku_id FROM channel_skus WHERE linked=1) ORDER BY ref',
                          (ref + ':%',)).fetchone()

    def stock_left(self, db):
        """Kits that can still be sold (may be negative), or None while the owner has not counted."""
        count = self._setting(db, 'stock')
        return None if count is None else count['n'] - sum(self._taken(db, count).values())

    def sellable(self):
        """Limit for one web order, or None. A failure here must never close the shop."""
        try:
            with self.store.connect() as db:
                left = self.stock_left(db)
        except sqlite3.Error:
            log.exception('stock count failed')
            return None
        return None if left is None else max(left, 0)

    def stock_set(self, n):
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            before = self.stock_left(db)
            db.execute('UPDATE stock_holds SET base=qty')
            self._keep(db, 'stock', {'n': n, 'at': time.time(), 'web': db.execute(WEB_TAKEN).fetchone()[0], 'shopee': db.execute(SHOPEE_TAKEN).fetchone()[0]})
            self.store.event(db, None, 'stock_set', {'from': before, 'to': n})
        self.channels_wake.set()

    # ------------------------------------------------------------ TikTok
    def _pull_orders(self):
        with self.store.connect() as db:
            last, count = self._setting(db, 'tiktok_orders'), self._setting(db, 'stock')
        started = time.time()
        since = (last or started - FIRST_DAYS * 86400) - OVERLAP_SECONDS
        rows, seen = [], []
        for o in self.tiktok.orders(since):
            seen.append(o)
            units = {}
            for item in o.get('line_items') or ():      # one line is one unit
                gone = 'CANCELLED' in (o.get('status'), item.get('display_status'))
                units[item['sku_id']] = units.get(item['sku_id'], 0) + (0 if gone else 1)
            counted = count is not None and (o.get('create_time') or 0) < int(count['at'])
            rows += [(f'{o["id"]}:{sku}', sku, n, n if counted else 0) for sku, n in units.items()]
        with self.store.connect() as db:                # only after every page was read
            db.executemany('INSERT INTO stock_holds(ref,sku_id,qty,base) VALUES(?,?,?,?)'
                           ' ON CONFLICT(ref) DO UPDATE SET qty=excluded.qty', rows)
            for hand in db.execute('SELECT * FROM stock_holds WHERE sku_id=?', (HAND,)).fetchall():
                same = self.tiktok_counted(db, hand['ref'].partition(':')[0])
                if same:                                # from now on TikTok says what this order takes
                    db.execute('UPDATE stock_holds SET base=? WHERE ref=?', (hand['base'], same['ref']))
                    db.execute('DELETE FROM stock_holds WHERE ref=?', (hand['ref'],))
            self._keep(db, 'tiktok_orders', started)
        self.tiktok_seen(seen)

    def _pull_products(self):
        rows = []
        for p in self.tiktok.products():
            reasons = [x for r in p.get('audit_failed_reasons') or () for x in r.get('reasons') or ()]
            image = next((u for i in p.get('main_images') or () for u in i.get('thumb_urls') or ()), '')
            for s in p.get('skus') or ():
                price = s.get('price') or {}
                rows.append({'sku_id': s['id'], 'product_id': p['id'], 'title': str(p.get('title') or '')[:300],
                             'seller_sku': str(s.get('seller_sku') or '')[:80], 'status': p.get('status') or '',
                             'reason': ' '.join(reasons)[:500], 'image': image if image.startswith('https://') else '',
                             'price': to_price(price.get('sale_price') or price.get('tax_exclusive_price'))})
        stock = self.tiktok.stock([r['sku_id'] for r in rows]) if rows else {}
        for r in rows:
            r['qty'], r['held'], places = stock.get(r['sku_id'], (None, None, []))
            r['warehouse'] = places[0] if len(places) == 1 else ''
        with self.store.connect() as db:
            for r in rows:
                db.execute(f'INSERT INTO channel_skus({",".join(r)}) VALUES({",".join("?" * len(r))}) ON CONFLICT(sku_id) DO UPDATE SET '
                           + ','.join(f'{k}=excluded.{k}' for k in r if k != 'sku_id'), list(r.values()))
            marks = ','.join('?' * len(rows))
            gone = f'sku_id NOT IN ({marks})', [r['sku_id'] for r in rows]
            db.execute(f'DELETE FROM channel_skus WHERE linked=0 AND {gone[0]}', gone[1])
            # A linked one stays until the owner unlinks it: its sales are part of the shared count.
            db.execute(f"UPDATE channel_skus SET status='DELETED', qty=NULL WHERE {gone[0]}", gone[1])

    def _push(self):
        """Tell TikTok the shared number where it differs.

        The same number is not sent twice within half an hour: when TikTok shows less than we sent, a buyer
        has most likely just ordered there, and sending again would put the sold kit back on sale.
        """
        with self.store.connect() as db:
            left = self.stock_left(db)
            rows = db.execute('SELECT * FROM channel_skus WHERE linked=1').fetchall() if left is not None else []
        for r in rows:
            want, note = max(left, 0), None
            if r['qty'] == want:
                with self.store.connect() as db:
                    db.execute('UPDATE channel_skus SET pushed=?, pushed_at=? WHERE sku_id=?', (want, time.time(), r['sku_id']))
            elif r['status'] not in STOCK_OK:
                note = 'Sản phẩm đang tắt, bị khóa hoặc đã xóa trên TikTok nên chưa đổi được tồn kho.'
            elif not r['warehouse']:
                note = 'Sản phẩm này cần đúng một kho trên TikTok thì mới tự đổi tồn kho được.'
            elif r['pushed'] == want and time.time() - (r['pushed_at'] or 0) < REPEAT_SECONDS:
                continue
            else:
                try:
                    self.tiktok.set_stock(r['product_id'], r['sku_id'], r['warehouse'], want)
                except TikTokError as exc:
                    note = str(exc)
                else:
                    with self.store.connect() as db:
                        db.execute('UPDATE channel_skus SET qty=?, pushed=?, pushed_at=? WHERE sku_id=?', (want, want, time.time(), r['sku_id']))
                        self.store.event(db, None, 'tiktok_stock', {'sku': r['sku_id'], 'from': r['qty'], 'to': want})
            with self.store.connect() as db:
                db.execute('UPDATE channel_skus SET note=? WHERE sku_id=?', (note, r['sku_id']))

    def channel_sync(self):
        """Orders first: the number is never sent before every known order has been taken off it."""
        with self.channel_lock:
            error = ''
            try:
                self._pull_orders()
                self._pull_products()
                self._push()
            except TikTokError as exc:
                error = str(exc)
            except TikTokUnknown as exc:
                log.warning('tiktok sync: %s', exc)
                error = 'TikTok chưa trả lời, sẽ tự thử lại sau ít phút.'
            except (KeyError, TypeError, ValueError, AttributeError):
                log.exception('tiktok sync: unexpected answer')
                error = 'TikTok trả lời khác với tài liệu, cần xem lại kết nối.'
            with self.store.connect() as db:
                self._keep(db, 'tiktok_sync', {'at': now_iso(), 'error': error})
            return error

    def _push_due(self):
        with self.store.connect() as db:
            left = self.stock_left(db)
            return left is not None and db.execute(
                'SELECT 1 FROM channel_skus WHERE linked=1 AND note IS NULL AND pushed IS NOT ?', (max(left, 0),)).fetchone() is not None

    def start_channels(self):
        def loop():
            tried, failed = 0, False
            while True:
                self.channels_wake.wait(CHECK_SECONDS)
                self.channels_wake.clear()
                try:
                    waited = time.time() - tried
                    if self.tiktok.ready and (waited >= SYNC_SECONDS or not failed and waited >= CHECK_SECONDS and self._push_due()):
                        tried = time.time()
                        failed = bool(self.channel_sync())
                except Exception:
                    log.exception('channel worker failed')
        threading.Thread(target=loop, daemon=True).start()

    # ------------------------------------------------------------ actions
    def tiktok_connect(self):
        """Address of TikTok's consent page, or None."""
        if not self.tiktok.app_ready:
            return None
        state = secrets.token_urlsafe(24)
        with self.store.connect() as db:
            self._keep(db, 'tiktok_state', {'state': state, 'until': time.time() + STATE_SECONDS})
        return self.tiktok.authorize_url(state)

    def tiktok_callback(self, query):
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            kept = self._setting(db, 'tiktok_state')
            db.execute("DELETE FROM settings WHERE key='tiktok_state'")          # good for one use
        if not kept or kept['until'] < time.time() or not secrets.compare_digest(kept['state'].encode(), query.get('state', '').encode()):
            return 'Lượt nối này đã hết hạn. Bấm Nối TikTok Shop để làm lại.'
        code = query.get('code', '')
        if query.get('error') or not code or code == 'null':
            return 'Chưa nối, vì bạn chưa đồng ý trên TikTok.'
        try:
            with self.channel_lock:
                before = self.tiktok.tokens.get('shop_id')
                name = self.tiktok.connect(code)
                if before != self.tiktok.tokens['shop_id']:
                    self._forget_shop()
        except TikTokError as exc:
            return f'Chưa nối được. {exc}'
        except TikTokUnknown:
            return 'Chưa nối được vì TikTok chưa trả lời. Bấm Nối TikTok Shop để làm lại.'
        error = self.channel_sync()
        return f'Đã nối cửa hàng {name}.' + (f' {error}' if error else '')

    def _forget_shop(self):
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            count, left = self._setting(db, 'stock'), self.stock_left(db)
            db.execute('DELETE FROM stock_holds WHERE sku_id<>?', (HAND,))
            db.execute('DELETE FROM channel_skus')
            db.execute("DELETE FROM tiktok_ship WHERE state='ask'")
            if count is not None:                       # TikTok sales so far stay off the shared number
                count['n'] += left - self.stock_left(db)
                self._keep(db, 'stock', count)
            db.execute("DELETE FROM settings WHERE key IN ('tiktok_orders','tiktok_sync')")

    def admin_channels_action(self, action, form):
        """Returns the message to show."""
        if action == 'stock':
            n = whole(form.get('n'), 0, MAX_STOCK)
            if n is None:
                return f'Nhập số bộ từ 0 đến {MAX_STOCK}.'
            self.stock_set(n)
            return f'Đã lưu, còn bán được {n} bộ.'
        if action == 'stock-off':
            with self.store.connect() as db:
                db.execute("DELETE FROM settings WHERE key='stock'")
                db.execute('UPDATE channel_skus SET linked=0, note=NULL')
                self.store.event(db, None, 'stock_off')
            return 'Đã tắt tồn kho chung. Website nhận đơn không giới hạn số bộ.'
        if not self.tiktok.ready:
            return 'Chưa nối TikTok Shop.'
        if action == 'sync':
            return self.channel_sync() or 'Đã cập nhật từ TikTok.'
        if action == 'disconnect':
            with self.channel_lock:
                self.tiktok.forget()
                self._forget_shop()
            return 'Đã ngắt TikTok Shop khỏi trang này. Cửa hàng trên TikTok vẫn bán bình thường.'
        with self.channel_lock:
            message = self._sku_action(action, form)
        if message is None:
            return 'Thao tác không hợp lệ.'
        done, text = message
        error = self.channel_sync() if done else ''
        return f'{text} {error}'.strip()

    def _sku_action(self, action, form):
        """(changed, message), or None for an unknown action."""
        with self.store.connect() as db:
            r = db.execute('SELECT * FROM channel_skus WHERE sku_id=?', (form.get('sku', ''),)).fetchone()
            left = self.stock_left(db)
        if r is None:
            return False, 'Không tìm thấy sản phẩm này, bấm Cập nhật ngay.'
        on = form.get('on') == '1'
        if action == 'link':
            if on and left is None:
                return False, 'Nhập số bộ còn bán được trước.'
            with self.store.connect() as db:
                # Orders from before the link are already out of the number the owner sees.
                db.execute('UPDATE stock_holds SET base=qty WHERE sku_id=?', (r['sku_id'],))
                if not on and left is not None:
                    count = self._setting(db, 'stock')
                    db.execute('UPDATE channel_skus SET linked=0, note=NULL WHERE sku_id=?', (r['sku_id'],))
                    count['n'] += left - self.stock_left(db)
                    self._keep(db, 'stock', count)
                db.execute('UPDATE channel_skus SET linked=?, note=NULL, pushed=NULL WHERE sku_id=?', (int(on), r['sku_id']))
                self.store.event(db, None, 'tiktok_link', {'sku': r['sku_id'], 'on': on})
            return True, 'Đã bật dùng tồn kho chung.' if on else 'Đã tắt dùng tồn kho chung.'
        try:
            if action == 'price':
                price = whole(form.get('price'), MIN_PRICE, MAX_PRICE)
                if price is None:
                    return False, f'Nhập giá từ {money(MIN_PRICE)} đến {money(MAX_PRICE)}.'
                self.tiktok.set_price(r['product_id'], r['sku_id'], price)
                kind, detail, text = 'tiktok_price', {'from': r['price'], 'to': price}, f'Đã gửi giá {money(price)} lên TikTok.'
            elif action == 'qty':
                n = whole(form.get('qty'), 0, MAX_STOCK)
                if n is None or r['linked'] or not r['warehouse']:
                    return False, 'Chưa đổi được tồn kho của sản phẩm này.'
                self.tiktok.set_stock(r['product_id'], r['sku_id'], r['warehouse'], n)
                kind, detail, text = 'tiktok_stock', {'from': r['qty'], 'to': n}, f'Đã đặt tồn kho TikTok là {n} bộ.'
            elif action == 'sell':
                self.tiktok.set_selling(r['product_id'], on)
                kind, detail = 'tiktok_selling', {'on': on}
                text = 'Đã gửi yêu cầu bán lại, TikTok sẽ duyệt trước khi hiện.' if on else 'Đã tắt bán trên TikTok.'
            else:
                return None
        except TikTokError as exc:
            return False, f'TikTok chưa nhận. {exc}'
        except TikTokUnknown:
            return False, UNKNOWN
        with self.store.connect() as db:
            self.store.event(db, None, kind, {'sku': r['sku_id'], **detail})
        return True, text

    # ------------------------------------------------------------ page
    def admin_channels_page(self, msg=''):
        e = html.escape
        with self.store.connect() as db:
            count, left = self._setting(db, 'stock'), self.stock_left(db)
            taken = self._taken(db, count) if count else {}
            sync = self._setting(db, 'tiktok_sync') or {}
            rows = db.execute('SELECT * FROM channel_skus ORDER BY title, sku_id').fetchall() if self.tiktok.ready else []
            waiting = db.execute("SELECT COALESCE(SUM(qty),0) FROM orders WHERE status IN ('paid','cod') AND fulfilment='new'").fetchone()[0]
        out = ['<header><div><h1>Sàn bán hàng</h1><p>Một số tồn kho dùng chung cho website và các sàn.</p></div></header>']
        if msg:
            out.append(f'<div class="msg" role="status">{e(msg)}</div>')
        if left is not None and left < 0:
            out.append(f'<div class="msg note" role="alert">Đã nhận đơn nhiều hơn số hàng có {-left} bộ. Nhập thêm hàng hoặc báo khách.</div>')
        out.append('<div class="chan">' + self._tiktok_card(sync, rows, left) + '<div>' + self._stock_card(count, left, taken, waiting) + self._shopee_card(left) + '</div></div>')
        return self._shell('Sàn bán hàng', ''.join(out), 'channels')

    @staticmethod
    def _form(action, button, inner='', cls='soft', confirm=''):
        ask = f' data-confirm="{html.escape(confirm)}"' if confirm else ''
        return f'<form method="post" action="{CHANNELS}/{action}"{ask}>{inner}<button class="{cls}">{button}</button></form>'

    def _stock_card(self, count, left, taken, waiting):
        field = ('<label for="n">Số bộ còn bán được</label><div class="set"><input id="n" name="n" inputmode="numeric" autocomplete="off" required'
                 f' placeholder="Ví dụ 50"></div><small>Đếm hàng trong kho rồi trừ các đơn đã nhận mà chưa gửi. Riêng đơn web và đơn nhập tay đang có {waiting} bộ chưa gửi.</small>')
        if count is None:
            return ('<section class="navy"><h2>Tồn kho chung</h2><p>Chưa đếm tồn kho, website đang nhận đơn không giới hạn số bộ.</p>'
                    + self._form('stock', 'Bắt đầu đếm', field, 'main') + '</section>')
        since = when(datetime.fromtimestamp(count['at'], VN).isoformat())
        return ('<section class="navy"><small>Tồn kho chung, còn bán được</small>'
                f'<p class="huge">{max(left, 0)} bộ</p>'
                f'<dl><dt>Đã đếm {html.escape(since)}</dt><dd>{count["n"]} bộ</dd><dt>Đơn web và đơn nhập tay</dt><dd>{-taken["web"]:+d}</dd>'
                f'<dt>Đơn TikTok</dt><dd>{-taken["tiktok"]:+d}</dd><dt>Đơn Shopee</dt><dd>{-taken["shopee"]:+d}</dd></dl>'
                + ('' if left > 0 else '<p class="bad">Website đang ngừng nhận đơn vì hết hàng.</p>')
                + '<small>Đơn hủy tự cộng lại. Đơn khách trả hàng không tự cộng, vì hàng có thể lỗi.</small>'
                '<div class="folds"><details><summary>Đếm lại</summary>' + self._form('stock', 'Lưu số mới', field) + '</details>'
                '<details><summary>Tắt tồn kho chung</summary>'
                + self._form('stock-off', 'Tắt', '<small>Website sẽ nhận đơn không giới hạn số bộ, TikTok giữ số đang có.</small>',
                             confirm='Tắt tồn kho chung?') + '</details></div></section>').replace('+0<', '0<')

    def _tiktok_card(self, sync, rows, left):
        e, head = html.escape, '<section class="card"><h2>TikTok Shop</h2>'
        add = f'<p>Trong lúc chưa nối, nhập từng đơn TikTok bằng tay để trừ tồn kho.</p><a class="btn soft" href="{ADMIN}/new/tiktok">Nhập đơn TikTok</a>'
        if not self.tiktok.app_ready:
            return (head + '<p>Chưa nối. Cần tài khoản nhà phát triển TikTok Shop, đăng ký được sau khi TikTok duyệt hồ sơ doanh nghiệp.</p>'
                    '<p>Khi đã có khóa ứng dụng, chạy <code>sudo python3 /opt/pgah-shop/nhap-tiktok.py</code> trên máy chủ. Khóa chỉ lưu trên máy chủ.</p>' + add + '</section>')
        if not self.tiktok.ready:
            return (head + '<p>Đã có khóa ứng dụng. Bấm nút dưới, đăng nhập tài khoản người bán rồi đồng ý trên trang TikTok.</p>'
                    + self._form('connect', 'Nối TikTok Shop', cls='main') + add + '</section>')
        out = ['<section class="card rows"><div class="bar"><div><h2>TikTok Shop</h2><small>' + e(self.tiktok.shop_name) + '. '
               + (f'Cập nhật {e(when(sync["at"]))}, tự cập nhật mỗi {SYNC_SECONDS // 60} phút' if sync else 'Chưa cập nhật lần nào') + '</small></div>'
               + self._form('sync', 'Cập nhật ngay') + '</div>']
        if sync.get('error'):
            out.append(f'<div class="msg note" role="alert">{e(sync["error"])}</div>')
        out += [self._sku(r, left) for r in rows] or ['<p class="empty">Chưa có sản phẩm nào trên TikTok Shop.</p>']
        out.append('<div class="folds"><details><summary>Nối lại hoặc ngắt kết nối</summary><div class="acts">' + self._form('connect', 'Nối lại')
                   + self._form('disconnect', 'Ngắt kết nối', cls='soft bad', confirm='Ngắt TikTok Shop khỏi trang này?') + '</div></details></div></section>')
        return ''.join(out)

    def _sku(self, r, left):
        e = html.escape
        tone, text = STATUS.get(r['status'], ('', r['status']))
        hidden = f'<input type="hidden" name="sku" value="{e(r["sku_id"])}">'
        uid = e(re.sub(r'\W', '', r['sku_id']))
        price = money(r['price']) if r['price'] is not None else 'chưa rõ'
        qty = f'{r["qty"]} bộ' if r['qty'] is not None else 'chưa rõ'
        image = f'<img src="{e(r["image"])}" width="64" height="64" alt="" loading="lazy" referrerpolicy="no-referrer">' if r['image'] else f'<span class="noimg">{icon("orders", 26)}</span>'
        out = [f'<article class="sku"><div class="line">{image}<div><h3>{e(r["title"])}</h3><small>{price}{", mã " + e(r["seller_sku"]) if r["seller_sku"] else ""}</small></div>'
               f'<div><small>Trên TikTok còn</small><b>{qty}</b>' + (f'<small>{r["held"]} bộ trong đơn chưa xong</small>' if r['held'] else '')
               + f'</div><span class="tag {tone}">{e(text)}</span></div>']
        if r['reason']:
            out.append(f'<div class="msg note">TikTok ghi: {e(r["reason"])}</div>')
        if r['note']:
            out.append(f'<div class="msg note">{e(r["note"])}</div>')
        if r['linked']:
            out.append('<p class="follow">Tồn kho đi theo số chung. Sửa số ở mục Tồn kho chung, đừng sửa trên TikTok.</p>')
        elif left is None:
            out.append('<small>Nhập tồn kho chung trước, rồi bật cho sản phẩm này để hai bên cùng một số.</small>')
        else:
            out.append(self._form('link', 'Dùng tồn kho chung', hidden + '<input type="hidden" name="on" value="1">'
                                  '<small>Chỉ bật khi đây cũng là bộ đang bán trên website.</small>', 'main',
                                  f'TikTok sẽ đổi tồn kho từ {qty} thành {max(left, 0)} bộ. Tiếp tục?'))
        out.append('<details><summary>Đổi giá, tồn kho, tắt bán</summary><div class="folds">')
        if r['status'] == 'ACTIVATE':
            out.append('<details><summary>Đổi giá</summary>' + self._form('price', 'Gửi giá lên TikTok', hidden + (
                f'<label for="p{uid}">Giá mới (đồng)</label><input id="p{uid}" name="price" inputmode="numeric" autocomplete="off" required value="{r["price"] or ""}">'
                '<small>Chỉ đổi giá trên TikTok, giá website giữ nguyên. TikTok không cho đổi khi sản phẩm đang có khuyến mãi.</small>'),
                confirm='Đổi giá thật trên TikTok Shop?') + '</details>')
        if not r['linked'] and r['warehouse'] and r['status'] in STOCK_OK:
            out.append('<details><summary>Đổi tồn kho riêng</summary>' + self._form('qty', 'Lưu lên TikTok', hidden + (
                f'<label for="q{uid}">Số bộ bán trên TikTok</label><input id="q{uid}" name="qty" inputmode="numeric" autocomplete="off" required value="{r["qty"] if r["qty"] is not None else ""}">')) + '</details>')
        if r['linked']:
            out.append('<details><summary>Thôi dùng tồn kho chung</summary>' + self._form('link', 'Tắt cho sản phẩm này', hidden + (
                '<input type="hidden" name="on" value="0"><small>TikTok giữ số đang có, đơn TikTok không trừ vào số chung nữa.</small>')) + '</details>')
        if r['status'] in ('ACTIVATE', 'SELLER_DEACTIVATED', 'PLATFORM_DEACTIVATED'):
            on = r['status'] != 'ACTIVATE'
            out.append(f'<details><summary>{"Bán lại" if on else "Tắt bán"}</summary>' + self._form('sell', 'Gửi TikTok duyệt để bán lại' if on else 'Tắt bán trên TikTok', hidden + (
                f'<input type="hidden" name="on" value="{int(on)}"><small>'
                + ('TikTok duyệt lại rồi mới hiện cho khách.' if on else 'Khách không thấy sản phẩm nữa. Khi bật lại, TikTok phải duyệt lại.') + '</small>'),
                confirm='' if on else 'Tắt bán sản phẩm này trên TikTok?') + '</details>')
        out.append('</div></details></article>')
        return ''.join(out)

    @staticmethod
    def _shopee_card(left):
        if left is None:
            count = '<p>Bắt đầu đếm tồn kho chung để đơn Shopee tự trừ vào.</p>'
        else:
            count = (f'<p>Tồn kho nên đặt trên Shopee: <b>{max(left, 0)} bộ</b></p>'
                     '<p>Số trên Shopee không tự đổi. Sửa lại ở đó khi website hoặc TikTok có đơn mới.</p>')
        return ('<section class="card"><h2>Shopee</h2>' + count
                + f'<div class="acts"><a class="btn" href="{ADMIN}/new/shopee">Nhập đơn Shopee</a>'
                '<a class="btn soft" target="_blank" rel="noopener" href="https://banhang.shopee.vn/portal/product/list/all">Sửa tồn kho trên Shopee</a></div>'
                '<small>Shopee chỉ cho Shop Yêu Thích và Shopee Mall nối tự động.</small></section>')
