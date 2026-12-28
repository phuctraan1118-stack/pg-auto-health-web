"""Order emails with a memory: payment receipt, shop notice, tracking code and delivery.

Every mail is a row in mail_log, so one that fails is tried again, also after a restart, and the
order page shows what became of it. "Sent" means the mail provider accepted it.
"""
import html
import logging
import threading
import time
from datetime import datetime, timedelta

import pgah_email
from pgah_admin import EMAIL_RE, MARKETS, PAYABLE, VN, now_iso, when

log = logging.getLogger('pgah-shop.mail')
# Long enough to outlast a daily sending limit; after these the owner has to press the button.
RETRY_SECONDS = (60, 300, 1800, 7200, 21600, 43200, 43200)
DELIVERED_WAIT = 1800                # GHTK sometimes takes "delivered" back; only a delivery that stands is mailed
DELIVERED_MAX_AGE = timedelta(days=3)      # an old shipment attached late is not news
BUILD = {'paid': pgah_email.buyer_email, 'shipped': pgah_email.shipped_email, 'delivered': pgah_email.delivered_email}
KINDS = {'paid': 'Xác nhận đơn', 'shipped': 'Mã vận đơn', 'delivered': 'Đã giao hàng'}    # the mails a buyer gets; 'shop' goes to the owner

SCHEMA = """
CREATE TABLE IF NOT EXISTS mail_log (
  code TEXT NOT NULL,
  kind TEXT NOT NULL,               -- paid, shipped, delivered, shop
  tries INTEGER NOT NULL DEFAULT 0,
  next_at REAL,                     -- unix time of the next try, NULL when done or given up
  sent_at TEXT,
  error TEXT,
  PRIMARY KEY (code, kind)
);
"""


class MailMixin:
    """Needs cfg, store, mail_ready, mail_lock, telegram_wake, _post and deliver_message from App."""

    def mail_queue(self, db, code, kind, wait=0):
        db.execute('INSERT OR REPLACE INTO mail_log(code,kind,next_at) VALUES(?,?,?)', (code, kind, time.time() + wait))

    def notify_paid(self, code):
        """Queue the receipt and the shop notice once, then send. Runs in its own thread."""
        self.telegram_wake.set()
        if not self.mail_ready:
            return
        with self.store.connect() as db:
            if not db.execute("UPDATE orders SET notified=1 WHERE code=? AND status='paid' AND notified=0", (code,)).rowcount:
                return
            r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if r['email']:
                self.mail_queue(db, code, 'paid')
            if self.cfg.notify_email:
                self.mail_queue(db, code, 'shop')
        self.mail_once(code)

    def _mail_shipped(self, code):
        """Tell the buyer the tracking code, once per shipment."""
        if not self.mail_ready:
            return
        with self.store.connect() as db:
            if not db.execute("UPDATE orders SET ship_mailed=ship_label WHERE code=? AND ship_label IS NOT NULL"
                              " AND COALESCE(email,'')<>'' AND COALESCE(ship_mailed,'')<>ship_label", (code,)).rowcount:
                return
            if db.execute("SELECT 1 FROM mail_log WHERE code=? AND kind='paid' AND tries=0 AND sent_at IS NULL AND next_at IS NOT NULL", (code,)).fetchone():
                return                      # the order mail has not left yet and will hold the tracking code
            self.mail_queue(db, code, 'shipped')
        threading.Thread(target=self.mail_once, args=(code,), daemon=True).start()

    def mail_delivered(self, db, r, at):
        """GHTK has just reported the delivery. Each order is told once, whatever GHTK reports later."""
        if self.mail_ready and r['email'] and datetime.now(VN) - datetime.fromisoformat(at) < DELIVERED_MAX_AGE \
                and not db.execute("SELECT 1 FROM mail_log WHERE code=? AND kind='delivered'", (r['code'],)).fetchone():
            self.mail_queue(db, r['code'], 'delivered', DELIVERED_WAIT)

    def mail_once(self, code=None):
        """Send everything that is due, of one order or of all. One caller at a time, so nothing goes out twice."""
        with self.mail_lock:
            with self.store.connect() as db:
                rows = db.execute("SELECT m.kind, m.tries, o.* FROM mail_log m JOIN orders o ON o.code=m.code"
                                  " WHERE m.next_at<=? AND (? IS NULL OR m.code=?) ORDER BY m.next_at, m.kind",
                                  (time.time(), code, code)).fetchall()
            for r in rows:
                self._mail_send(r)

    def _mail_send(self, r):
        code, kind, tries, sent, error, again = r['code'], r['kind'], r['tries'] + 1, None, None, None
        if kind == 'delivered' and r['fulfilment'] != 'done':     # taken back: forget it, the next delivery is mailed
            with self.store.connect() as db:
                db.execute('DELETE FROM mail_log WHERE code=? AND kind=?', (code, kind))
            return
        if kind == 'shipped' and not r['ship_label']:       # the shipment was cancelled meanwhile
            error, tries = 'Vận đơn đã hủy trước khi gửi.', r['tries']
        else:
            try:
                if kind == 'shop':
                    self.deliver_message(*pgah_email.shop_email(r, self.cfg), to=self.cfg.notify_email, reply_to=r['email'])
                else:
                    self.deliver_message(*BUILD[kind](r, self.cfg), to=r['email'])
                sent = now_iso()
            except Exception as exc:
                error = f'Máy chủ mail báo lỗi ({type(exc).__name__}).'
                again = time.time() + RETRY_SECONDS[tries - 1] if tries <= len(RETRY_SECONDS) else None
                log.warning('email %s of %s failed (try %s): %s', kind, code, tries, exc)
        with self.store.connect() as db:
            db.execute('UPDATE mail_log SET tries=?, next_at=?, sent_at=?, error=? WHERE code=? AND kind=?',
                       (tries, again, sent, error, code, kind))
            self.store.event(db, code, 'mail_sent' if sent else 'mail_failed', kind)

    def mail_again(self, code, kind, email):
        """The owner presses "send again", possibly with a corrected address."""
        email = (email or '').strip()[:254]
        if not self.mail_ready:
            return False, 'Shop chưa cài gửi mail.'
        if kind not in KINDS or not EMAIL_RE.match(email):
            return False, 'Email chưa đúng.'
        with self.store.connect() as db:
            r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if r is None or r['method'] in MARKETS or r['status'] not in PAYABLE or not self._mail_applies(r, kind):
                return False, 'Đơn này chưa có mail để gửi.'
            if email != (r['email'] or ''):
                db.execute('UPDATE orders SET email=?, updated_at=? WHERE code=?', (email, now_iso(), code))
                self.store.event(db, code, 'email_edited', {'email': r['email']})
            if kind == 'shipped':
                db.execute('UPDATE orders SET ship_mailed=ship_label WHERE code=?', (code,))
            self.mail_queue(db, code, kind)
        self.mail_once(code)
        with self.store.connect() as db:
            m = db.execute('SELECT * FROM mail_log WHERE code=? AND kind=?', (code, kind)).fetchone()
        return bool(m['sent_at']), f'{code}: đã gửi mail {KINDS[kind].lower()} tới {email}.' if m['sent_at'] else \
            f'{code}: chưa gửi được mail. {m["error"] or ""} Hệ thống sẽ tự gửi lại.'

    @staticmethod
    def _mail_applies(r, kind):
        return {'paid': True, 'shipped': bool(r['ship_label']), 'delivered': r['fulfilment'] == 'done'}[kind]

    def mail_box(self, r):
        """State of the buyer's mails, for the order panel."""
        if r['status'] not in PAYABLE:
            return ''
        e = html.escape
        with self.store.connect() as db:
            rows = {m['kind']: m for m in db.execute('SELECT * FROM mail_log WHERE code=?', (r['code'],))}
        items = []
        for kind, title in KINDS.items():
            if not self._mail_applies(r, kind):
                continue
            m = rows.get(kind)
            before = {'paid': r['notified'] == 1, 'shipped': r['ship_mailed'] == r['ship_label'], 'delivered': False}[kind]
            if m and m['sent_at']:
                text, ok = f'Đã gửi {when(m["sent_at"])}', True
            elif m and m['next_at'] and not m['tries'] and m['next_at'] > time.time() + 60:
                text, ok = f'Sẽ tự gửi lúc {datetime.fromtimestamp(m["next_at"], VN):%H:%M}.', True
            elif m and m['next_at']:
                text, ok = ((m['error'] + ' ') if m['error'] else '') + 'Đang chờ gửi lại.' if m['tries'] else 'Đang gửi.', False
            elif m:
                text, ok = f'{m["error"] or ""} Đã thôi gửi lại.', False
            elif not r['email']:
                text, ok = 'Khách không để lại email.', False
            elif before:
                text, ok = 'Đã gửi.', True                  # from before mails were logged
            else:
                text, ok = 'Chưa gửi.', False
            sent = bool(m['sent_at']) if m else bool(before)
            form = self._post('mail', r['code'], 'Gửi lại' if sent else 'Gửi', inner=(
                f'<input type="hidden" name="kind" value="{kind}"><label for="m-{kind}">Gửi tới</label>'
                f'<input id="m-{kind}" name="email" type="email" required value="{e(r["email"] or "")}">'),
                confirm='Khách đã được gửi mail này. Gửi thêm lần nữa?' if sent else '')
            items.append(f'<dt>{title}</dt><dd><span class="{"ok" if ok else "bad"}">{e(text)}</span>'
                         f'<details><summary>{"Gửi lại" if sent else "Gửi ngay"}</summary>{form}</details></dd>')
        return f'<h3>Mail cho khách</h3><dl>{"".join(items)}</dl>'

    def start_mail(self):
        if not self.mail_ready:
            return
        with self.store.connect() as db:       # older orders are only mailed when the owner asks
            db.execute('INSERT OR IGNORE INTO settings(key,value,at) VALUES(?,?,?)', ('mail_since', now_iso(), now_iso()))

        def loop():
            while True:
                try:
                    with self.store.connect() as db:       # paid just before the service stopped
                        missed = [x['code'] for x in db.execute(
                            "SELECT code FROM orders WHERE status='paid' AND notified=0 AND paid_at>="
                            "(SELECT value FROM settings WHERE key='mail_since')")]
                    for code in missed:
                        self.notify_paid(code)
                    self.mail_once()
                except Exception:
                    log.exception('mail worker failed')
                time.sleep(30)
        threading.Thread(target=loop, daemon=True).start()
