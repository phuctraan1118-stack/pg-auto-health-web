"""Tell the owner about paid orders through a Telegram bot.

Paid-order messages carry no buyer name, phone or address (owner's decision, 23/12/2026); the
button opens the order in the admin. Unusual addresses are sent for approval by pgah_review.py. One worker thread reads paid orders from the database, so
every way of getting paid is covered and a message that failed is sent again, also after a
restart. The bot token and chat id live in the environment only (nhap-telegram.py).
"""
import html
import json
import logging
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta

from pgah_admin import ADMIN, MARKET_SQL, money, now_iso, when

log = logging.getLogger('pgah-shop.telegram')
RETRY_SECONDS = (60, 120, 300, 900, 1800, 3600)   # after these the order is left to the email
MAX_AGE = timedelta(hours=24)                     # never report old orders after a long pause

SCHEMA = """
CREATE TABLE IF NOT EXISTS telegram_log (
  code TEXT PRIMARY KEY,
  tries INTEGER NOT NULL DEFAULT 0,
  next_at REAL NOT NULL DEFAULT 0,  -- unix time of the next try
  sent_at TEXT,
  error TEXT
);
"""


class TelegramError(Exception):
    """Safe to show and log: never contains the token."""


def call(endpoint, token, method, payload, timeout=15):
    req = urllib.request.Request(f'{endpoint}/bot{token}/{method}', data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'pgah-shop/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            data = json.loads(res.read())
        if data.get('ok'):
            return data['result']
        code, text = data.get('error_code'), data.get('description')
    except urllib.error.HTTPError as exc:
        code = exc.code
        try:
            text = json.loads(exc.read()).get('description')
        except Exception:
            text = None
    except Exception as exc:
        raise TelegramError(f'Không gọi được Telegram ({type(exc).__name__}).') from None
    if code in (401, 404):
        raise TelegramError('Telegram không nhận mã bot này.')
    if code == 403:
        raise TelegramError('Bot đang bị chặn hoặc chưa được bấm Start.')
    raise TelegramError(f'Telegram báo lỗi {code}: {str(text or "")[:150]}')


def order_text(row):
    how = {'momo': 'MoMo', 'cod': 'tiền thu hộ'}.get(row['method'], 'chuyển khoản')
    title = 'Đơn COD đã giao, đã thu tiền' if row['method'] == 'cod' else 'Đơn mới đã thanh toán'
    lines = [f'{title}: {row["code"]}', f'{row["qty"]} bộ, {money(row["amount"])}, {how}',
             f'Giao đến: {row["province"]}']
    if row['kol_code']:
        lines.append(f'Mã KOL: {row["kol_code"]}')
    return '\n'.join(lines)


class TelegramMixin:
    """Needs cfg, store and _shell from App."""

    def telegram_text(self, text):
        c = self.cfg
        call(c.tg_endpoint, c.tg_token, 'sendMessage', {'chat_id': c.tg_chat, 'text': text})

    def telegram_send(self, text, path=''):
        c = self.cfg
        call(c.tg_endpoint, c.tg_token, 'sendMessage', {
            'chat_id': c.tg_chat, 'text': text,
            'reply_markup': {'inline_keyboard': [[{'text': 'Mở trang quản trị', 'url': c.public_base + ADMIN + path}]]}})

    def start_telegram(self):
        if not self.cfg.tg_ready:
            return
        with self.store.connect() as db:   # orders paid before the bot was connected are not reported
            db.execute('INSERT OR IGNORE INTO settings(key,value,at) VALUES(?,?,?)', ('telegram_since', now_iso(), now_iso()))

        def loop():
            while True:
                self.telegram_wake.clear()
                for job in (self.telegram_once, self.review_once):
                    try:
                        job()
                    except Exception:
                        log.exception('telegram worker failed')
                self.telegram_wake.wait(30)
        threading.Thread(target=loop, daemon=True).start()

    def telegram_once(self):
        """Send every order that is due. Only the worker thread calls this."""
        oldest = (datetime.fromisoformat(now_iso()) - MAX_AGE).isoformat(timespec='seconds')
        with self.store.connect() as db:
            since = db.execute("SELECT value FROM settings WHERE key='telegram_since'").fetchone()
            rows = db.execute("SELECT o.*, COALESCE(t.tries,0) AS tries FROM orders o LEFT JOIN telegram_log t ON t.code=o.code"
                              f" WHERE o.status='paid' AND o.method NOT IN {MARKET_SQL} AND o.paid_at>=? AND t.sent_at IS NULL AND COALESCE(t.next_at,0)<=?"
                              ' ORDER BY o.paid_at', (max(oldest, since['value'] if since else ''), time.time())).fetchall()
        for row in rows:
            tries, sent, error, again = row['tries'] + 1, None, None, 0
            try:
                self.telegram_send(order_text(row), '?open=' + row['code'])
                sent = now_iso()
            except TelegramError as exc:
                error = str(exc)
                again = time.time() + RETRY_SECONDS[tries - 1] if tries <= len(RETRY_SECONDS) else 1e12
                log.warning('telegram for %s failed (try %s): %s', row['code'], tries, error)
            with self.store.connect() as db:
                db.execute('INSERT OR REPLACE INTO telegram_log(code,tries,next_at,sent_at,error) VALUES(?,?,?,?,?)',
                           (row['code'], tries, again, sent, error))

    def telegram_test(self):
        if not self.cfg.tg_ready:
            return 'Chưa nối Telegram.'
        try:
            self.telegram_send('Tin thử từ shop PG Auto Health. Đơn đã thanh toán sẽ báo về đây.')
        except TelegramError as exc:
            return f'Chưa gửi được. {exc}'
        return 'Đã gửi tin thử, xem trong Telegram.'

    def admin_telegram_page(self, msg=''):
        e = html.escape
        out = ['<header><div><h1>Thông báo Telegram</h1><p>Bot nhắn cho shop ngay khi khách trả tiền xong. Địa chỉ bất thường '
               'được gửi kèm nút Duyệt. Không tin nào có tên và số điện thoại của khách.</p></div></header>']
        if msg:
            out.append(f'<div class="msg" role="status">{e(msg)}</div>')
        command = '<code>sudo python3 /opt/pgah-shop/nhap-telegram.py</code>'
        if self.cfg.tg_ready:
            out.append('<section class="card"><h2>Đã nối bot</h2><p>Bấm nút dưới để chắc chắn tin tới đúng chỗ.</p>'
                       f'<form method="post" action="{ADMIN}/telegram/test"><button class="main">Gửi tin thử</button></form>'
                       f'<p>Đổi bot hoặc người nhận: chạy {command} trên máy chủ.</p></section>')
        else:
            out.append('<div class="msg note">Chưa nối bot Telegram.</div><section class="card"><h2>Cách nối</h2>'
                       f'<p>Chạy {command} trên máy chủ rồi làm theo hướng dẫn. Mã bot chỉ lưu trên máy chủ.</p></section>')
        with self.store.connect() as db:
            rows = db.execute('SELECT t.*, o.paid_at FROM telegram_log t JOIN orders o ON o.code=t.code'
                              ' ORDER BY o.paid_at DESC LIMIT 10').fetchall()
        if rows:
            items = ''.join(
                f'<li><a href="{ADMIN}?open={e(r["code"])}">{e(r["code"])}</a><small>'
                + (f'Đã báo {e(when(r["sent_at"]))}' if r['sent_at'] else
                   e(r['error'] or '') + (' Sẽ gửi lại.' if r['next_at'] < 1e12 else ' Đã thôi gửi lại.')) + '</small></li>'
                for r in rows)
            out.append(f'<section class="card"><h2>Tin gần đây</h2><ul class="log">{items}</ul></section>')
        return self._shell('Thông báo Telegram', '<div class="narrow">' + ''.join(out) + '</div>', 'links')
