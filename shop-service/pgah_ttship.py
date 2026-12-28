"""New TikTok Shop orders: approved by the owner in Telegram or in the admin, then booked by themselves.

The channel sync reports every order it reads to tiktok_seen(). An order TikTok ships itself and that
nobody has arranged yet gets a row in tiktok_ship and one message with a "Duyệt" button. After the
approval the worker asks TikTok's courier to come (Ship Package), records the order in the admin,
keeps the label and hands it to the label printer (pgah_print.py). Later states come from the sync.

Nothing is booked without an approval, and TikTok is asked for the order's state right before every
booking, so a repeated try after a lost answer cannot book twice.
Messages carry no buyer name, phone or address, only the province.
"""
import html
import logging
import os
import re
import threading
import time
from datetime import datetime

from pgah_admin import ADMIN, VN, money, now_iso
from pgah_review import PROVINCE, bare_province
from pgah_telegram import RETRY_SECONDS, TelegramError, call
from pgah_tiktok import TikTokError, TikTokUnknown
from pgah_ttorder import ORDER_URL

log = logging.getLogger('pgah-shop.ttship')
ACTION = ADMIN + '/tiktok'
TICK_SECONDS = 20
LABEL_DAYS = 60
ARRANGED = ('AWAITING_COLLECTION', 'PARTIALLY_SHIPPING', 'IN_TRANSIT', 'DELIVERED', 'COMPLETED')
SHIPPED_ALREADY = {11006021, 21008099, 21011020, 21011040, 21023046}
BUSY = {36009003, 11001027, 11001031, 21001003, 21001011, 21001028, 11034023, 11034025, 11034037, 11006010,
        21008109, 21023022, 21023034, 21023035, 21042104}
PICKED_UP = 21042102                # labels cannot be printed any more, and need not be

SCHEMA = """
CREATE TABLE IF NOT EXISTS tiktok_ship (
  ref TEXT PRIMARY KEY,             -- TikTok's order number
  state TEXT NOT NULL,              -- ask | approved | booked | ready | gone
  by_hand INTEGER NOT NULL DEFAULT 0,  -- arranged on TikTok itself: its label is not printed unasked
  qty INTEGER NOT NULL,
  amount INTEGER NOT NULL,
  cod INTEGER NOT NULL,
  title TEXT,
  province TEXT,
  due INTEGER,                      -- unix time TikTok wants it arranged by
  error TEXT,
  tries INTEGER NOT NULL DEFAULT 0,
  next_at REAL NOT NULL DEFAULT 0,
  say TEXT,                         -- message still to send: ask | ready | cancel | print
  say_tries INTEGER NOT NULL DEFAULT 0,
  say_at REAL NOT NULL DEFAULT 0,
  print TEXT,                       -- wait | sent | done | fail
  print_at REAL,
  print_note TEXT,
  print_warned INTEGER NOT NULL DEFAULT 0,
  at TEXT NOT NULL
);
"""


def amount_of(o):
    try:
        return int(float((o.get('payment') or {}).get('total_amount') or 0))
    except (TypeError, ValueError, OverflowError):
        return 0


def units_of(o):
    return [i for i in o.get('line_items') or () if i.get('display_status') != 'CANCELLED']


def province_of(o):
    """Today's name of the province, or what TikTok wrote."""
    levels = (o.get('recipient_address') or {}).get('district_info') or ()
    name = next((str(d.get('address_name') or '') for d in levels if d.get('address_level') == 'L1'), '')
    return PROVINCE.get(bare_province(name), name[:60])


def packages_of(o):
    ids = [p.get('id') for p in o.get('packages') or ()] or [i.get('package_id') for i in units_of(o)]
    return list(dict.fromkeys(str(i) for i in ids if i))


def clock(at):
    return f'{datetime.fromtimestamp(at, VN):%H:%M ngày %d/%m}'


class TikTokShipMixin:
    """Needs cfg, store, tiktok, ship_wake and the TikTok order, print and Telegram mixins from App."""

    # ------------------------------------------------------------ what the sync reads
    def tiktok_seen(self, orders):
        """Orders as TikTok has them now. No network."""
        moves = []
        with self.store.connect() as db:
            for o in orders:
                ref, status = str(o['id']), o.get('status')
                kept = db.execute('SELECT code, fulfilment FROM orders WHERE channel_ref=?', (ref,)).fetchone()
                row = db.execute('SELECT * FROM tiktok_ship WHERE ref=?', (ref,)).fetchone()
                if kept:
                    moves.append((ref, kept['code'], kept['fulfilment'], status))
                elif row is None:
                    if status == 'AWAITING_SHIPMENT' and o.get('shipping_type') == 'TIKTOK' and o.get('fulfillment_type') != 'FULFILLMENT_BY_TIKTOK' and units_of(o):
                        titles = dict.fromkeys(str(i.get('product_name') or '')[:80] for i in units_of(o))
                        db.execute("INSERT INTO tiktok_ship(ref,state,qty,amount,cod,title,province,due,say,at) VALUES(?,'ask',?,?,?,?,?,?,'ask',?)",
                                   (ref, len(units_of(o)), amount_of(o), int(bool(o.get('is_cod'))), ', '.join(t for t in titles if t), province_of(o),
                                    o.get('rts_sla_time'), now_iso()))
                elif row['state'] in ('ask', 'approved') and status == 'CANCELLED':
                    db.execute("UPDATE tiktok_ship SET state='gone', say=CASE WHEN say='ask' THEN NULL ELSE 'cancel' END, say_tries=0, say_at=0 WHERE ref=?", (ref,))
                elif row['state'] == 'ask' and status in ARRANGED:
                    db.execute("UPDATE tiktok_ship SET state='booked', by_hand=1, error=NULL, tries=0, next_at=0, say=NULL WHERE ref=?", (ref,))
        for ref, code, now, status in moves:
            new = {'IN_TRANSIT': 'shipped' if now == 'new' else None,
                   'DELIVERED': 'done' if now in ('new', 'shipped') else None, 'COMPLETED': 'done' if now in ('new', 'shipped') else None,
                   'CANCELLED': {'new': 'cancelled', 'shipped': 'returned'}.get(now)}.get(status)
            if new:
                self.set_fulfilment(code, new)
            if new == 'cancelled':                 # the parcel may be packed already
                with self.store.connect() as db:
                    db.execute("UPDATE tiktok_ship SET say='cancel', say_tries=0, say_at=0 WHERE ref=?", (ref,))
        self.ship_wake.set()

    # ------------------------------------------------------------ approval
    def ship_row(self, ref):
        with self.store.connect() as db:
            return db.execute('SELECT * FROM tiktok_ship WHERE ref=?', (ref,)).fetchone()

    def tiktok_approve(self, ref):
        """The owner's yes. Returns (ok, message)."""
        with self.store.connect() as db:
            done = db.execute("UPDATE tiktok_ship SET state='approved', error=NULL, tries=0, next_at=0, say=NULL WHERE ref=? AND state='ask'", (ref,)).rowcount
            if done:
                self.store.event(db, None, 'tiktok_approved', {'ref': ref})
        if done:
            self.ship_wake.set()
            return True, f'Đã duyệt đơn TikTok {ref}. Đang đặt hãng tới lấy.'
        r = self.ship_row(ref)
        return False, f'Đơn TikTok {ref} ' + ('không còn chờ duyệt.' if r is None or r['state'] == 'gone' else 'đã được duyệt trước đó.')

    # ------------------------------------------------------------ booking
    def _later(self, r, error=''):
        """Try the same step again later. False when there were enough tries."""
        n = r['tries']
        if n >= len(RETRY_SECONDS):
            return False
        with self.store.connect() as db:
            db.execute('UPDATE tiktok_ship SET tries=?, next_at=?, error=? WHERE ref=?', (n + 1, time.time() + RETRY_SECONDS[n], error or None, r['ref']))
        return True

    def _step(self, ref, state, say=None, **more):
        fields = {'state': state, 'say': say, 'say_tries': 0, 'say_at': 0, 'tries': 0, 'next_at': 0, 'error': None, **more}
        with self.store.connect() as db:
            db.execute(f'UPDATE tiktok_ship SET {",".join(k + "=?" for k in fields)} WHERE ref=?', [*fields.values(), ref])

    def _book(self, r):
        ref = r['ref']
        refuse = lambda why: self._step(ref, 'ask', 'ask', error=why)
        try:
            o = self.tiktok.order(ref)
            status = o.get('status')
            if status == 'CANCELLED':
                return self._step(ref, 'gone', 'cancel')
            if status in ARRANGED:
                return self._step(ref, 'booked')
            if status != 'AWAITING_SHIPMENT':
                return refuse('TikTok chưa cho xử lý đơn này.')
            if o.get('request_cancel_time'):
                return refuse('Khách đang xin hủy đơn. Trả lời khách trên TikTok trước.')
            parcels = packages_of(o)
            if len(parcels) != 1 or o.get('split_or_combine_tag') in ('COMBINED', 'SPLIT'):
                return refuse('Đơn này tách hoặc gộp kiện, cần xử lý trên TikTok.')
            self.tiktok.ship(parcels[0])
        except TikTokError as exc:
            if exc.code in SHIPPED_ALREADY | BUSY and self._later(r, str(exc)):
                return None
            return refuse(str(exc))
        except TikTokUnknown as exc:
            log.warning('tiktok booking of %s: %s', ref, exc)
            return None if self._later(r) else refuse('TikTok chưa trả lời. Xem đơn trên TikTok rồi duyệt lại.')
        with self.store.connect() as db:
            self.store.event(db, None, 'tiktok_booked', {'ref': ref})
        return self._step(ref, 'booked')

    def _finish(self, r):
        """Record the booked order, then keep its label."""
        ref, error = r['ref'], ''
        try:
            o = self.tiktok.order(ref)
            if o.get('status') == 'CANCELLED' and self.tiktok_code(ref) is None:
                return self._step(ref, 'gone', 'cancel')
            parcels = packages_of(o)
            url, track = '', ''
            try:
                if not parcels:
                    raise TikTokUnknown('no package')
                url, track = self.tiktok.label(parcels[0])
            except TikTokError as exc:
                if exc.code != PICKED_UP:
                    error = str(exc)
            except TikTokUnknown:
                error = 'TikTok chưa đưa nhãn.'
            track = track or next((str(i['tracking_number']) for i in [o, *units_of(o)] if i.get('tracking_number')), '')
            last = r['tries'] >= len(RETRY_SECONDS)
            if track or last:
                self.tiktok_record(o, track)
                self.tiktok_seen([o])
            if url:
                self._keep_label(ref, self.tiktok.download(url))
        except TikTokError as exc:
            error = str(exc)
        except TikTokUnknown as exc:
            log.warning('tiktok label of %s: %s', ref, exc)
            error = 'TikTok chưa trả lời.'
        code = self.tiktok_code(ref)
        if (error or code is None) and self._later(r, error):
            return None
        auto = not r['by_hand'] and self.has_label(ref) and self.printer() is not None
        return self._step(ref, 'ready', 'ready' if not r['by_hand'] or error else None, error=error or None,
                          print='wait' if auto else None, print_at=time.time(), print_warned=0)

    def tiktok_code(self, ref):
        with self.store.connect() as db:
            row = db.execute('SELECT code FROM orders WHERE channel_ref=?', (ref,)).fetchone()
        return row['code'] if row else None

    # ------------------------------------------------------------ labels
    def label_path(self, ref):
        return os.path.join(os.path.dirname(self.cfg.db_path), 'labels', re.sub(r'\D', '', ref) + '.pdf')

    def has_label(self, ref):
        return os.path.exists(self.label_path(ref))

    def _keep_label(self, ref, pdf):
        path = self.label_path(ref)
        folder = os.path.dirname(path)
        os.makedirs(folder, mode=0o700, exist_ok=True)
        with open(os.open(path + '.part', os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'wb') as f:
            f.write(pdf)
        os.replace(path + '.part', path)
        for name in os.listdir(folder):            # labels hold the buyer's address
            old = os.path.join(folder, name)
            if os.stat(old).st_mtime < time.time() - LABEL_DAYS * 86400:
                os.unlink(old)

    def tiktok_label(self, ref):
        """(pdf or None, message)"""
        try:
            with open(self.label_path(ref), 'rb') as f:
                return f.read(), ''
        except OSError:
            return None, 'Chưa có nhãn của đơn này. Mở đơn trên TikTok để in.'

    # ------------------------------------------------------------ worker
    def ship_once(self):
        """Everything that is due. Only the worker thread calls this."""
        now = time.time()
        with self.store.connect() as db:
            rows = db.execute("SELECT * FROM tiktok_ship WHERE state IN ('approved','booked') AND next_at<=? ORDER BY at", (now,)).fetchall() if self.tiktok.ready else []
        for r in rows:
            try:
                if r['state'] == 'approved':
                    self._book(r)
                    r = self.ship_row(r['ref'])
                if r['state'] == 'booked' and r['next_at'] <= time.time():
                    self._finish(r)
            except (KeyError, TypeError, ValueError, AttributeError, OSError):
                log.exception('tiktok order %s failed', r['ref'])
                if not self._later(r, 'Lỗi khi xử lý đơn.'):
                    self._step(r['ref'], *(('ask', 'ask') if r['state'] == 'approved' else ('ready', 'ready')), error='Hệ thống gặp lỗi, xử lý đơn này trên TikTok.')
        self.print_watch()
        self._say_all()

    def start_ship(self):
        def loop():
            while True:
                self.ship_wake.wait(TICK_SECONDS)
                self.ship_wake.clear()
                try:
                    self.ship_once()
                except Exception:
                    log.exception('tiktok order worker failed')
        threading.Thread(target=loop, daemon=True).start()

    # ------------------------------------------------------------ Telegram
    def _message(self, r):
        """(text, buttons) of the message in r['say']."""
        ref, code = r['ref'], self.tiktok_code(r['ref'])
        shop = {'text': 'Mở đơn trên TikTok', 'url': ORDER_URL + ref}
        mine = {'text': 'Mở trong trang quản trị', 'url': f'{self.cfg.public_base}{ADMIN}?open={code}'} if code else shop
        if r['say'] == 'ask':
            with self.store.connect() as db:
                left = self.stock_left(db)
            lines = [f'Chưa đặt được hãng: đơn TikTok {ref}' if r['error'] else f'Đơn TikTok mới: {ref}',
                     f'{r["qty"]} bộ, {money(r["amount"])}, {"TikTok thu hộ khi giao" if r["cod"] else "khách đã trả qua TikTok"}']
            lines += [r['title']] if r['title'] else []
            lines += [f'Giao đến: {r["province"]}'] if r['province'] else []
            lines += [f'Cần xử lý trước {clock(r["due"])}'] if r['due'] else []
            lines += [f'Hàng đang thiếu {-left} bộ.'] if left is not None and left < 0 else []
            lines += ['', f'Lý do: {r["error"]}'] if r['error'] else []
            return '\n'.join(lines), [[{'text': 'Duyệt lại' if r['error'] else 'Duyệt, đặt hãng tới lấy', 'callback_data': f't:{ref}'}], [shop]]
        if r['say'] == 'ready':
            o = self.order_row(code) if code else None
            lines = [f'Đã đặt {o["carrier"] if o else "hãng"} cho đơn TikTok {ref}']
            lines += [f'Mã vận đơn: {o["carrier_code"] or "TikTok chưa báo"}', f'Mã trong hệ thống: {code}'] if o else ['Chưa ghi được vào hệ thống, nhập tay ở mục Thêm đơn.']
            lines.append(f'Chưa lấy được nhãn: {r["error"]}' if r['error'] else 'Nhãn đang được gửi tới máy in.' if r['print'] else 'Mở trang quản trị để in nhãn.')
            return '\n'.join(lines), [[mine]]
        if r['say'] == 'print':
            return (f'Nhãn đơn TikTok {ref} chưa in được\n{r["print_note"] or ""}'.strip(),
                    ([[{'text': 'In lại', 'callback_data': f'p:{ref}'}]] if r['print'] == 'fail' else []) + [[mine]])
        return f'Đơn TikTok {ref} đã bị hủy\nĐừng gửi gói hàng này.', [[mine]]

    def _say_all(self):
        c = self.cfg
        with self.store.connect() as db:
            rows = db.execute('SELECT * FROM tiktok_ship WHERE say IS NOT NULL AND say_at<=? ORDER BY at', (time.time(),)).fetchall() if c.tg_ready else []
        for r in rows:
            text, buttons = self._message(r)
            tries, say = r['say_tries'] + 1, None
            again = 0
            try:
                call(c.tg_endpoint, c.tg_token, 'sendMessage', {'chat_id': c.tg_chat, 'text': text, 'reply_markup': {'inline_keyboard': buttons}})
            except TelegramError as exc:
                log.warning('tiktok message for %s failed (try %s): %s', r['ref'], tries, exc)
                if tries <= len(RETRY_SECONDS):
                    say, again = r['say'], time.time() + RETRY_SECONDS[tries - 1]
            with self.store.connect() as db:       # a newer message may have been asked for meanwhile
                db.execute('UPDATE tiktok_ship SET say=?, say_tries=?, say_at=? WHERE ref=? AND say=?', (say, tries, again, r['ref'], r['say']))

    def tiktok_tap(self, kind, ref):
        """A button in Telegram from the linked chat. Returns (ok, text, link)."""
        ok, text = self.tiktok_approve(ref) if kind == 't' else self.print_again(ref)
        return ok, text, {'text': 'Mở đơn trên TikTok', 'url': ORDER_URL + ref}

    # ------------------------------------------------------------ admin
    def tiktok_waiting(self, db):
        return db.execute("SELECT * FROM tiktok_ship WHERE state='ask' ORDER BY due, at").fetchall()

    def tiktok_form(self, action, ref, button, cls='', inner='', back=''):
        return (f'<form method="post" action="{ACTION}/{action}"><input type="hidden" name="ref" value="{html.escape(ref)}">'
                + (f'<input type="hidden" name="back" value="{back}">' if back else '') + f'{inner}<button class="{cls}">{button}</button></form>')

    def admin_tiktok_action(self, action, form):
        """Returns the message to show."""
        ref = form.get('ref', '')
        if action == 'approve':
            return self.tiktok_approve(ref)[1]
        code = self.tiktok_code(ref)
        if code is None:
            return 'Không tìm thấy đơn này.'
        if action == 'print':
            return self.print_again(ref)[1]
        if action == 'income':
            return self.tiktok_income(code, form.get('income'))
        if action == 'label':
            if not self.tiktok.ready:
                return 'Chưa nối TikTok Shop. Mở đơn trên TikTok để in nhãn.'
            r = self.order_row(code)
            with self.store.connect() as db:
                db.execute("INSERT INTO tiktok_ship(ref,state,by_hand,qty,amount,cod,at) VALUES(?,'booked',1,?,?,0,?) ON CONFLICT(ref) DO UPDATE SET"
                           " state='booked', by_hand=1, tries=0, next_at=0, error=NULL WHERE state='ready'", (ref, r['qty'], r['amount'], now_iso()))
            self.ship_wake.set()
            return 'Đang lấy nhãn từ TikTok, tải lại trang sau ít giây.'
        return 'Thao tác không hợp lệ.'
