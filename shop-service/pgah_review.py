"""Hold orders with an unusual address until the owner approves them, in Telegram or in the admin.

An approval belongs to the exact phone, address, ward and province it was given for: any edit
asks again. Approving only unlocks the "create shipment" button; it never creates a shipment.
Telegram messages carry the delivery address but no buyer name or phone (owner's decision, 23/12/2026).
"""
import hashlib
import html
import logging
import os
import re
import threading
import time
import unicodedata
from datetime import datetime

import pgah_ghtk
from pgah_admin import ADMIN, MARKETS, MARKET_SQL, PAYABLE, now_iso
from pgah_ghtk import GhtkError, GhtkUnknown
from pgah_telegram import MAX_AGE, RETRY_SECONDS, TelegramError, call
from pgah_wards import WARDS

log = logging.getLogger('pgah-shop.review')
PAUSE_FILE = '/run/pgah-telegram-pause'   # nhap-telegram.py is reading the bot's messages
PARTS = ('phone', 'address', 'ward', 'province')

SCHEMA = """
CREATE TABLE IF NOT EXISTS address_review (
  code TEXT PRIMARY KEY,
  ok_mark TEXT,                     -- fingerprint of the address the owner approved
  ok_at TEXT,
  refused_mark TEXT,                -- fingerprint of the address GHTK refused, and why
  refused TEXT,
  seen TEXT,                        -- what the worker last checked or reported
  tries INTEGER NOT NULL DEFAULT 0,
  next_at REAL NOT NULL DEFAULT 0
);
"""

# Province names before July 2025 -> today's province.
OLD = {'Kiên Giang': 'An Giang', 'Bắc Giang': 'Bắc Ninh', 'Bạc Liêu': 'Cà Mau', 'Sóc Trăng': 'Cần Thơ', 'Hậu Giang': 'Cần Thơ',
       'Quảng Nam': 'Đà Nẵng', 'Phú Yên': 'Đắk Lắk', 'Bình Phước': 'Đồng Nai', 'Tiền Giang': 'Đồng Tháp', 'Bình Định': 'Gia Lai',
       'Hải Dương': 'Hải Phòng', 'Thừa Thiên Huế': 'Huế', 'Thái Bình': 'Hưng Yên', 'Ninh Thuận': 'Khánh Hòa', 'Yên Bái': 'Lào Cai',
       'Đắk Nông': 'Lâm Đồng', 'Bình Thuận': 'Lâm Đồng', 'Hà Nam': 'Ninh Bình', 'Nam Định': 'Ninh Bình', 'Vĩnh Phúc': 'Phú Thọ',
       'Hòa Bình': 'Phú Thọ', 'Kon Tum': 'Quảng Ngãi', 'Quảng Bình': 'Quảng Trị', 'Long An': 'Tây Ninh', 'Bắc Kạn': 'Thái Nguyên',
       'Bình Dương': 'Hồ Chí Minh', 'Bà Rịa - Vũng Tàu': 'Hồ Chí Minh', 'Vũng Tàu': 'Hồ Chí Minh', 'Sài Gòn': 'Hồ Chí Minh',
       'HCM': 'Hồ Chí Minh', 'Hà Giang': 'Tuyên Quang', 'Bến Tre': 'Vĩnh Long', 'Trà Vinh': 'Vĩnh Long'}


def plain(text):
    """Lower case without accents or punctuation, for comparing what people type."""
    text = unicodedata.normalize('NFD', str(text or '').casefold().replace('đ', 'd'))
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', ''.join(ch for ch in text if not unicodedata.combining(ch))).split())


def bare_province(text):
    return re.sub(r'^(tinh|thanh pho|tp) ', '', plain(text))


PROVINCE = {plain(name): name for name in WARDS} | {plain(old): new for old, new in OLD.items()}
PLACE_RE = re.compile(r'\b(so nha|duong|pho|ngo|ngach|hem|kiet|ap|thon|xom|to dan pho|khu|kdt|kcn|kdc|ccn|lo|toa nha|chung cu|quoc lo|dai lo|cho'
                      r'|cang|truong|benh vien|cong ty|ubnd|uy ban|buu dien|cua hang|tiem|garage|gara|ban|buon|lang|to)\b')


def full_ward(ward, province):
    """The official name of a ward typed without its type, or None when it is not certain."""
    names = WARDS.get(PROVINCE.get(bare_province(province)), [])
    bare = lambda name: re.sub(r'^(Phường|Xã|Đặc khu) ', '', name)
    same = lambda name: unicodedata.normalize('NFC', name).casefold()
    found = [n for n in names if same(bare(n)) == same(ward)] or [n for n in names if plain(bare(n)) == plain(ward)]
    return found[0] if len(found) == 1 else None


def address_problems(o):
    """Reasons an address (already through clean_order) needs the owner's eye."""
    out = []
    ward, address = plain(o['ward']), plain(o['address'])
    if not ward:
        out.append('Chưa có phường/xã.')
    elif not re.match(r'(phuong|xa|dac khu) \w', ward):
        out.append(f'"{o["ward"]}" thiếu chữ Phường, Xã hoặc Đặc khu.')
    if len(address) < 6:
        out.append('Địa chỉ quá ngắn.')
    elif not re.search(r'\d', address) and not PLACE_RE.search(address):
        out.append('Địa chỉ không có số nhà, tên đường hay khu nào.')
    chosen = PROVINCE.get(bare_province(o['province']))
    if not chosen:
        out.append(f'Không nhận ra tỉnh/thành phố "{o["province"]}".')
    else:
        # Only a whole comma-separated part or "tỉnh X" counts: many streets are named after provinces.
        named = [bare_province(part) for part in o['address'].split(',')]
        named += [m for key in PROVINCE for m in re.findall(rf'\b(?:tinh|thanh pho|tp) ({re.escape(key)})\b', address)]
        other = [PROVINCE[n] for n in named if n in PROVINCE and PROVINCE[n] != chosen]
        if other:
            out.append(f'Địa chỉ nhắc tới {other[0]}, nhưng khách chọn {o["province"]}.')
    if not re.fullmatch(r'0[35789]\d{8}|02\d{9}', o['phone']):
        out.append('Số điện thoại không đúng dạng Việt Nam.')
    return out


def mark(o):
    return hashlib.sha256('\n'.join(str(o[k] or '') for k in PARTS).encode()).hexdigest()[:16]


class ReviewMixin:
    """Needs cfg, store, ghtk, telegram_wake and goods_value/parcel_weight/order_row from App."""

    def address_review(self, r, db=None):
        """What stands between this order and a shipment: locked, reasons, mark and the choices to approve."""
        if db is None:
            with self.store.connect() as db:
                return self.address_review(r, db)
        o = pgah_ghtk.clean_order(r)
        m = mark(o)
        row = db.execute('SELECT * FROM address_review WHERE code=?', (r['code'],)).fetchone()
        reasons = address_problems(o)
        if row and row['refused_mark'] == m:
            reasons.append(f'GHTK từ chối: {row["refused"]}')
        choices = []
        if reasons:
            full = full_ward(o['ward'], o['province']) if o['ward'] and not re.match(r'(phuong|xa|dac khu) \w', plain(o['ward'])) else None
            if full:
                choices.append((f'Duyệt, ghi là {full}', full))
            choices.append(('Duyệt, giữ nguyên' if full else 'Duyệt địa chỉ này', o['ward']))
        return {'locked': bool(reasons) and not (row and row['ok_mark'] == m), 'reasons': reasons, 'mark': m,
                'choices': choices, 'order': o}

    def address_approve(self, code, asked, choice):
        """The owner accepts the address as shown when `asked` was made, with one of its ward names."""
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if r is None or r['method'] in MARKETS or r['ship_label'] or r['ship_state'] or r['status'] not in PAYABLE or r['fulfilment'] != 'new':
                return False, f'{code} không còn chờ duyệt địa chỉ.'
            v = self.address_review(r, db)
            if v['mark'] != asked:
                return False, f'Địa chỉ của {code} đã được sửa sau tin này. Xem lại địa chỉ mới.'
            if not v['locked']:
                return True, f'{code}: địa chỉ đã được duyệt trước đó.'
            try:
                ward = v['choices'][int(choice)][1]
            except (ValueError, IndexError, TypeError):
                return False, 'Lựa chọn không hợp lệ.'
            if ward != v['order']['ward']:
                db.execute('UPDATE orders SET ward=?, updated_at=? WHERE code=?', (ward, now_iso(), code))
                self.store.event(db, code, 'address_edited', {'ward': r['ward']})
            m = mark({**v['order'], 'ward': ward})
            db.execute('INSERT INTO address_review(code,ok_mark,ok_at) VALUES(?,?,?) ON CONFLICT(code) DO UPDATE SET'
                       ' ok_mark=excluded.ok_mark, ok_at=excluded.ok_at, refused_mark=NULL, refused=NULL', (code, m, now_iso()))
            self.store.event(db, code, 'address_approved', {'mark': m})
        return True, f'{code}: đã duyệt địa chỉ' + (f', ghi là {ward}' if ward != (r['ward'] or '') else '') + '. Giờ tạo vận đơn được.'

    def address_refused(self, db, r, message):
        """GHTK refused to create the shipment: lock the order again until the owner decides."""
        db.execute('INSERT INTO address_review(code,refused_mark,refused) VALUES(?,?,?) ON CONFLICT(code) DO UPDATE SET'
                   ' refused_mark=excluded.refused_mark, refused=excluded.refused, ok_mark=NULL, ok_at=NULL, seen=NULL',
                   (r['code'], mark(pgah_ghtk.clean_order(r)), message[:200]))
        self.telegram_wake.set()

    def review_box(self, r, v):
        """The approval box of the order panel."""
        e = html.escape
        forms = ''.join(self._post('approve', r['code'], e(text), 'main' if i == 0 else 'soft',
                                   f'<input type="hidden" name="mark" value="{v["mark"]}"><input type="hidden" name="choice" value="{i}">')
                        for i, (text, _) in enumerate(v['choices']))
        return ('<div class="msg note"><b>Địa chỉ cần duyệt trước khi tạo vận đơn</b><ul>'
                + ''.join(f'<li>{e(x)}</li>' for x in v['reasons']) + f'</ul></div><div class="acts">{forms}</div>'
                '<small>Địa chỉ sai thì sửa ở mục Sửa người nhận bên dưới. Duyệt chỉ mở nút tạo, chưa đăng đơn.</small>')

    # ------------------------------------------------------------ Telegram
    def review_text(self, r, o, reasons):
        text = '\n'.join([f'Địa chỉ cần duyệt: {r["code"]}', '', ', '.join(x for x in (o['address'], o['ward'], o['province']) if x), '',
                          'Lý do:'] + [f'• {x}' for x in reasons])
        if len(r['name'] or '') > 3:             # buyers sometimes type their name or phone into the address
            text = re.sub(re.escape(r['name']), '[ẩn tên]', text, flags=re.I)
        return re.sub(r'(?<![\w])\+?\d(?:[ .\-]?\d){8,11}(?!\w)', '[ẩn số]', text)

    def review_once(self):
        """Report each unusual address once. Only the Telegram worker thread calls this."""
        oldest = (datetime.fromisoformat(now_iso()) - MAX_AGE).isoformat(timespec='seconds')
        with self.store.connect() as db:
            rows = db.execute("SELECT o.*, a.seen, COALESCE(a.tries,0) AS tries, COALESCE(a.next_at,0) AS next_at FROM orders o"
                              f" LEFT JOIN address_review a ON a.code=o.code WHERE o.status IN ('paid','cod') AND o.method NOT IN {MARKET_SQL} AND o.fulfilment='new'"
                              ' AND o.ship_label IS NULL AND o.ship_state IS NULL AND MAX(COALESCE(o.paid_at,\'\'),COALESCE(o.updated_at,\'\'))>=?'
                              ' ORDER BY o.paid_at', (oldest,)).fetchall()
            views = [(r, self.address_review(r, db)) for r in rows]
        for r, v in views:
            state = f'{v["mark"]}:{"lock" if v["locked"] else "open"}:{len(v["reasons"])}'
            if r['seen'] == state and (not r['next_at'] or r['next_at'] > time.time()):
                continue
            reasons, buttons, tries, again = v['reasons'], [], r['tries'] + 1 if r['seen'] == state else 1, 0
            if v['locked']:
                buttons = [[{'text': text, 'callback_data': f'a:{r["code"]}:{v["mark"]}:{i}'}] for i, (text, _) in enumerate(v['choices'])]
            else:
                reasons = []
                if self.cfg.ghtk_ready:
                    try:
                        self.ghtk.fee(v['order'], self.parcel_weight(r), self.goods_value(r))
                    except GhtkError as exc:
                        if exc.code != 'AUTH':
                            reasons = [f'GHTK không báo được phí: {exc}', 'Mở trang quản trị để sửa địa chỉ.']
                    except GhtkUnknown:
                        again = time.time() + RETRY_SECONDS[min(tries, len(RETRY_SECONDS)) - 1]
            if reasons:
                buttons.append([{'text': 'Mở để xem hoặc sửa', 'url': f'{self.cfg.public_base}{ADMIN}?open={r["code"]}'}])
                try:
                    call(self.cfg.tg_endpoint, self.cfg.tg_token, 'sendMessage', {
                        'chat_id': self.cfg.tg_chat, 'text': self.review_text(r, v['order'], reasons),
                        'reply_markup': {'inline_keyboard': buttons}})
                except TelegramError as exc:
                    log.warning('review message for %s failed (try %s): %s', r['code'], tries, exc)
                    again = time.time() + RETRY_SECONDS[tries - 1] if tries <= len(RETRY_SECONDS) else 0   # 0: give up
            with self.store.connect() as db:
                db.execute('INSERT INTO address_review(code,seen,tries,next_at) VALUES(?,?,?,?) ON CONFLICT(code) DO UPDATE SET'
                           ' seen=excluded.seen, tries=excluded.tries, next_at=excluded.next_at', (r['code'], state, tries, again))

    def review_answer(self, q):
        """One tap on an approval button."""
        c, message = self.cfg, q.get('message') or {}
        chat = str((message.get('chat') or {}).get('id', ''))
        reply = lambda method, payload: call(c.tg_endpoint, c.tg_token, method, payload)
        m = re.fullmatch(r'a:(PG[A-Z0-9]{6,16}):([0-9a-f]{16}):(\d)', str(q.get('data') or ''))
        tiktok = re.fullmatch(r'([tp]):(\d{15,22})', str(q.get('data') or ''), re.A)
        trial = re.fullmatch(r't:thu:([0-9a-f]{8})', str(q.get('data') or ''))
        who = str((q.get('from') or {}).get('id', ''))
        # In a private chat the chat id is the owner's own id; in a group its members may approve.
        if chat != str(c.tg_chat) or (not chat.startswith('-') and who != chat) or not (m or tiktok or trial):
            text, ok = 'Không có quyền duyệt.', False
            log.warning('telegram approval ignored')
        elif trial:
            ok, text, more = self.trial_tap(trial[1])
        elif tiktok:
            ok, text, more = self.tiktok_tap(tiktok[1], tiktok[2])
        else:
            ok, text = self.address_approve(m[1], m[2], m[3])
            more = {'text': 'Mở để tạo vận đơn', 'url': f'{c.public_base}{ADMIN}?open={m[1]}'}
        for method, payload in [('answerCallbackQuery', {'callback_query_id': q.get('id'), 'text': text[:190], 'show_alert': not ok})] + ([
                ('editMessageText', {'chat_id': c.tg_chat, 'message_id': message.get('message_id'), 'text': text,
                                     'reply_markup': {'inline_keyboard': [[more]]}})] if ok else []):
            try:
                reply(method, payload)
            except TelegramError as exc:
                log.warning('telegram %s failed: %s', method, exc)

    def review_poll(self, offset, wait=25):
        """Read button taps; returns the next offset."""
        # 'message' stays in the list because Telegram remembers it for nhap-telegram.py.
        updates = call(self.cfg.tg_endpoint, self.cfg.tg_token, 'getUpdates',
                       {'offset': offset, 'timeout': wait, 'allowed_updates': ['message', 'callback_query']}, timeout=wait + 10)
        for u in updates:
            offset = u['update_id'] + 1
            if u.get('callback_query'):
                try:
                    self.review_answer(u['callback_query'])
                except Exception:
                    log.exception('telegram approval failed')
        return offset

    def start_review(self):
        if not self.cfg.tg_ready:
            return

        def paused():
            try:
                return time.time() - os.stat(PAUSE_FILE).st_mtime < 600
            except OSError:
                return False

        def loop():
            offset, bad = 0, 0
            while True:
                if paused():
                    time.sleep(2)
                    continue
                try:
                    offset, bad = self.review_poll(offset), 0
                except Exception as exc:        # TelegramError never holds the token
                    bad = min(bad + 1, 6)
                    if bad in (1, 6):
                        log.warning('telegram getUpdates failed: %s', exc if isinstance(exc, TelegramError) else type(exc).__name__)
                    time.sleep(5 * bad)
        threading.Thread(target=loop, daemon=True).start()
