"""Order emails with a memory: payment receipt, shop notice and tracking code.

Every mail is a row in mail_log, so one that fails is tried again, also after a restart, and the
order page shows what became of it. "Sent" means the mail provider accepted it.
"""
import html
import logging
import threading
import time

import pgah_email
from pgah_admin import EMAIL_RE, now_iso, when

log = logging.getLogger('pgah-shop.mail')
# Long enough to outlast a daily sending limit; after these the owner has to press the button.
RETRY_SECONDS = (60, 300, 1800, 7200, 21600, 43200, 43200)
KINDS = {'paid': 'Xác nhận đơn', 'shipped': 'Mã vận đơn'}    # the mails a buyer gets; 'shop' goes to the owner

SCHEMA = """
CREATE TABLE IF NOT EXISTS mail_log (
  code TEXT NOT NULL,
  kind TEXT NOT NULL,               -- paid, shipped, shop
  tries INTEGER NOT NULL DEFAULT 0,
  next_at REAL,                     -- unix time of the next try, NULL when done or given up
  sent_at TEXT,
  error TEXT,
  PRIMARY KEY (code, kind)
);
"""


class MailMixin:
    """Needs cfg, store, mail_ready, mail_lock, telegram_wake, _post and deliver_message from App."""

    def mail_queue(self, db, code, kind):
        db.execute('INSERT OR REPLACE INTO mail_log(code,kind,next_at) VALUES(?,?,?)', (code, kind, time.time()))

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
            self.mail_queue(db, code, 'shipped')
        threading.Thread(target=self.mail_once, args=(code,), daemon=True).start()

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
        if kind == 'shipped' and not r['ship_label']:       # the shipment was cancelled meanwhile
            error, tries = 'Vận đơn đã hủy trước khi gửi.', r['tries']
        else:
            try:
                if kind == 'shop':
                    self.deliver_message(*pgah_email.shop_email(r, self.cfg), to=self.cfg.notify_email, reply_to=r['email'])
                else:
                    build = pgah_email.buyer_email if kind == 'paid' else pgah_email.shipped_email
                    self.deliver_message(*build(r, self.cfg), to=r['email'])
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
            if r is None or r['status'] != 'paid' or (kind == 'shipped' and not r['ship_label']):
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

    def mail_box(self, r):
        """State of the buyer's mails, for the order panel."""
        if r['status'] != 'paid':
            return ''
        e = html.escape
        with self.store.connect() as db:
            rows = {m['kind']: m for m in db.execute('SELECT * FROM mail_log WHERE code=?', (r['code'],))}
        items, stuck = [], False
        for kind, title in KINDS.items():
            if kind == 'shipped' and not r['ship_label']:
                continue
            m, before = rows.get(kind), r['notified'] if kind == 'paid' else r['ship_mailed'] == r['ship_label']
            if m and m['sent_at']:
                text, ok = f'Đã gửi {when(m["sent_at"])}', True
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
            stuck = stuck or not ok
            form = self._post('mail', r['code'], 'Gửi lại' if ok else 'Gửi', inner=(
                f'<input type="hidden" name="kind" value="{kind}"><label for="m-{kind}">Gửi tới</label>'
                f'<input id="m-{kind}" name="email" type="email" required value="{e(r["email"] or "")}">'),
                confirm=f'Khách đã được gửi mail này. Gửi thêm lần nữa?' if ok else '')
            items.append(f'<dt>{title}</dt><dd><span class="{"ok" if ok else "bad"}">{e(text)}</span>'
                         f'<details><summary>{"Gửi lại" if ok else "Gửi ngay"}</summary>{form}</details></dd>')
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
