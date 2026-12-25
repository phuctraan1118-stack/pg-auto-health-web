"""Admin sign-in: password, then a six-digit code sent by the shop's Telegram bot.

The browser keeps a random token; the database keeps only sha256(token + password), so changing
ADMIN_PASSWORD signs every device out and a copy of the database opens nothing. The Zalo bot's
admin shares the sign-in by asking GET /api/shop/admin/session with the visitor's cookie.

When neither Telegram nor mail can deliver a code, the owner puts ADMIN_LOGIN_CODE=0 in the service's
environment file and restarts it: the password alone then signs in.
"""
import hashlib
import hmac
import html
import logging
import re
import secrets
import time
from urllib.parse import quote

from pgah_admin import ADMIN
from pgah_ui import FONT_CSS

log = logging.getLogger('pgah-shop.login')
LOGIN = ADMIN + '/login'
COOKIE, CODE_COOKIE = '__Secure-pgah_admin', '__Secure-pgah_code'
KEEP_SECONDS, SHORT_SECONDS, CODE_SECONDS = 30 * 86400, 12 * 3600, 300
MAX_FAILS, LOCK_SECONDS = 5, 900
MAX_CODES = 5                              # codes sent to one address within LOCK_SECONDS

SCHEMA = """
CREATE TABLE IF NOT EXISTS admin_sessions (
  mark TEXT PRIMARY KEY,
  created_at REAL NOT NULL,
  expires_at REAL NOT NULL
);
"""

CSS = FONT_CSS + """*{box-sizing:border-box}body{margin:0;min-height:100vh;background:#0b1c33;color:#0d1f33;font:16px/1.5 "Be Vietnam Pro",system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;display:grid;place-items:center;padding:24px 16px}
main{width:100%;max-width:400px;display:grid;gap:22px}img{display:block;width:210px;height:auto;margin:0 auto}
.box{background:#fff;border-radius:18px;padding:30px 28px;display:grid;gap:18px}form{display:grid;gap:8px}h1{margin:0 0 6px;font-size:24px;line-height:1.25;letter-spacing:-.02em}p{margin:0;color:#51606f;font-size:15px}
label{font-weight:600;font-size:14px}.pw{position:relative}.pw input,.code{width:100%;height:50px;border:1px solid #8a9aa4;border-radius:12px;padding:0 14px;font:inherit;background:#fff;color:inherit}.pw input{padding-right:74px}
.code{font-size:24px;letter-spacing:.35em;text-align:center;font-variant-numeric:tabular-nums}.pw button{position:absolute;right:4px;top:4px;height:42px;border:0;border-radius:9px;background:none;color:#00776f;font:600 14px "Be Vietnam Pro",system-ui,sans-serif;padding:0 12px;cursor:pointer}
input:focus-visible,button:focus-visible,a:focus-visible{outline:3px solid #4fe3c8;outline-offset:2px}.keep{display:flex;gap:10px;align-items:center;font-weight:400;font-size:15px;min-height:44px}.keep input{width:20px;height:20px;margin:0;flex:none;accent-color:#00776f}
.go{height:50px;margin-top:6px;border:0;border-radius:12px;background:#00776f;color:#fff;font:600 16px "Be Vietnam Pro",system-ui,sans-serif;cursor:pointer}.go:hover{background:#005f59}.err{background:#fdeae2;color:#8a2c06;border-radius:12px;padding:10px 14px;font-weight:500}
.again{color:#00776f}.foot{text-align:center}.foot a{color:#dbe6ec;font-size:14px}"""

JS = """const b=document.querySelector('.pw button'),i=document.querySelector('.pw input');
if(b){b.hidden=false;b.onclick=()=>{const s=i.type==='password';i.type=s?'text':'password';b.textContent=s?'Ẩn':'Hiện';b.setAttribute('aria-pressed',s);i.focus()}}
const c=document.querySelector('.code');if(c)c.oninput=()=>{c.value=c.value.replace(/\\D/g,'').slice(0,6);if(c.value.length===6&&!c.dataset.sent){c.dataset.sent=1;c.form.requestSubmit()}}"""


def cookies(header):
    return dict(part.strip().split('=', 1) for part in (header or '').split(';') if '=' in part)


def cookie(name, value, seconds=None):
    age = '' if seconds is None else f'; Max-Age={seconds}'
    return f'{name}={value}; Path=/api/{age}; HttpOnly; Secure; SameSite=Lax'


def safe_next(value):
    """Only pages of the two admins, never another site."""
    return value if re.fullmatch(r'/api/(?:shop|zalo)/admin(?:[/?][\w/?&=.%+\-]*)?', value or '', re.A) \
        and not value.startswith((LOGIN, ADMIN + '/logout')) else ADMIN


class LoginMixin:
    """Needs cfg, store, lock, telegram_text, deliver_message and mail_ready; login_fails, login_sent and login_codes are dicts."""

    def _session_mark(self, token):
        return hashlib.sha256(f'{token}\n{self.cfg.admin_password}'.encode()).hexdigest()

    def admin_ok(self, cookie_header):
        token = cookies(cookie_header).get(COOKIE, '')
        if not self.cfg.admin_password or not 20 <= len(token) <= 100:
            return False
        with self.store.connect() as db:
            return db.execute('SELECT 1 FROM admin_sessions WHERE mark=? AND expires_at>?',
                              (self._session_mark(token), time.time())).fetchone() is not None

    def _recent(self, book, ip):
        """Times in `book` for this address that still count. Call with the lock held."""
        cutoff = time.time() - LOCK_SECONDS
        for key in [k for k, v in book.items() if v[-1] < cutoff]:
            del book[key]
        return [t for t in book.get(ip, []) if t >= cutoff]

    def _login_locked(self, ip):
        with self.lock:
            return len(self._recent(self.login_fails, ip)) >= MAX_FAILS

    def _login_failed(self, ip, what):
        """Count a wrong password or code; returns the message to show."""
        with self.lock:
            times = self._recent(self.login_fails, ip) + [time.time()]
            self.login_fails[ip] = times
        log.warning('admin login failed (%s) from %s', what, ip)
        left = MAX_FAILS - len(times)
        return f'{what} chưa đúng. Còn {left} lần thử.' if left > 0 else self._locked_text()

    @staticmethod
    def _locked_text():
        return f'Sai quá nhiều lần. Thử lại sau {LOCK_SECONDS // 60} phút.'

    def login_password(self, form, ip):
        """Step 1. Returns (page or None, Location or None, cookies to set)."""
        target = safe_next(form.get('next'))
        if self._login_locked(ip):
            return self.login_page(target, self._locked_text()), None, []
        if not self.cfg.admin_password or not hmac.compare_digest(
                form.get('password', '').encode(), self.cfg.admin_password.encode()):
            return self.login_page(target, self._login_failed(ip, 'Mật khẩu')), None, []
        keep = form.get('keep') == '1'
        by_mail = self.mail_ready and self.cfg.notify_email
        if not self.cfg.admin_code or not (self.cfg.tg_ready or by_mail):      # off, or nowhere to send a code to
            return None, target, [self._open_session(keep, ip)]
        with self.lock:
            sent = self._recent(self.login_sent, ip)
            if len(sent) < MAX_CODES:
                self.login_sent[ip] = sent + [time.time()]
        if len(sent) >= MAX_CODES:
            return self.login_page(target, f'Đã gửi quá nhiều mã. Thử lại sau {LOCK_SECONDS // 60} phút.'), None, []
        code = f'{secrets.randbelow(10**6):06d}'
        where = self._send_code(code, ip, by_mail)
        if not where:
            return self.login_page(target, 'Chưa gửi được mã đăng nhập. Chờ một chút rồi thử lại.'), None, []
        ticket = secrets.token_urlsafe(24)
        with self.lock:
            now = time.time()
            for key in [k for k, v in self.login_codes.items() if v['until'] < now]:
                del self.login_codes[key]
            self.login_codes[ticket] = {'code': code, 'until': now + CODE_SECONDS, 'keep': keep, 'next': target, 'where': where, 'tries': 0}
        return None, LOGIN + '?step=code', [cookie(CODE_COOKIE, ticket, CODE_SECONDS)]

    def _send_code(self, code, ip, by_mail):
        text = (f'Mã đăng nhập quản trị shop: {code}\nHết hạn sau {CODE_SECONDS // 60} phút. Đăng nhập từ địa chỉ mạng {ip}.\n'
                'Nếu không phải anh/chị đang đăng nhập, hãy đổi mật khẩu quản trị ngay.')
        if self.cfg.tg_ready:
            try:
                self.telegram_text(text)
                return 'Telegram'
            except Exception as exc:                 # TelegramError never holds the token
                log.warning('login code by telegram failed: %s', exc)
        if by_mail:
            try:
                self.deliver_message('Mã đăng nhập quản trị shop', text, '<p>' + html.escape(text).replace('\n', '<br>') + '</p>',
                                     to=self.cfg.notify_email)
                return 'email của shop'
            except Exception as exc:
                log.warning('login code by email failed: %s', type(exc).__name__)
        return ''

    def _ticket(self, cookie_header):
        """(ticket, its data) while the code is still good. Call with the lock held."""
        ticket = cookies(cookie_header).get(CODE_COOKIE, '')
        t = self.login_codes.get(ticket)
        return (ticket, t) if t and t['until'] > time.time() else (ticket, None)

    def login_code(self, form, cookie_header, ip):
        """Step 2. Same return value as login_password."""
        if self._login_locked(ip):
            return self.login_page(ADMIN, self._locked_text()), None, []
        given = re.sub(r'\D', '', form.get('code', ''))
        with self.lock:
            ticket, t = self._ticket(cookie_header)
            good = t is not None and hmac.compare_digest(given, t['code'])
            if t is not None:
                t['tries'] += 1
                if good or t['tries'] >= MAX_FAILS:      # opens one session, or wrong too often from any address
                    del self.login_codes[ticket]
        if t is None:
            return self.login_page(ADMIN, 'Mã đã hết hạn. Nhập lại mật khẩu để nhận mã mới.'), None, []
        if not good:
            message = self._login_failed(ip, 'Mã')
            if t['tries'] >= MAX_FAILS or self._login_locked(ip):
                return self.login_page(t['next'], message), None, []
            return self.code_page(t['where'], message), None, []
        with self.lock:
            self.login_fails.pop(ip, None)
        return None, t['next'], [self._open_session(t['keep'], ip), cookie(CODE_COOKIE, '', 0)]

    def _open_session(self, keep, ip):
        token, now = secrets.token_urlsafe(32), time.time()
        with self.store.connect() as db:
            db.execute('DELETE FROM admin_sessions WHERE expires_at<?', (now,))
            db.execute('INSERT INTO admin_sessions VALUES(?,?,?)',
                       (self._session_mark(token), now, now + (KEEP_SECONDS if keep else SHORT_SECONDS)))
            self.store.event(db, None, 'admin_login', {'ip': ip})
        return cookie(COOKIE, token, KEEP_SECONDS if keep else None)

    def logout(self, cookie_header):
        token = cookies(cookie_header).get(COOKIE, '')
        with self.store.connect() as db:
            db.execute('DELETE FROM admin_sessions WHERE mark=?', (self._session_mark(token),))
        return [cookie(COOKIE, '', 0)]

    # ------------------------------------------------------------ pages
    def login_view(self, query, cookie_header):
        if query.get('step') == 'code':
            with self.lock:
                _, t = self._ticket(cookie_header)
            if t:
                return self.code_page(t['where'])
        return self.login_page(safe_next(query.get('next')))

    def _login_shell(self, title, inner, error):
        base = html.escape(self.cfg.public_base)
        alert = f'<div class="err" role="alert">{html.escape(error)}</div>' if error else ''
        return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{title} – PG Auto Health</title><style>{CSS}</style></head>'
                f'<body><main><img src="{base}/assets/img/email/wordmark-360.png" width="210" height="70" alt="PG Auto Health"><div class="box">'
                f'{inner.replace("<!--alert-->", alert)}</div><p class="foot"><a href="{base}/vi/">Về trang web</a></p></main><script>{JS}</script></body></html>')

    def login_page(self, target, error=''):
        return self._login_shell('Đăng nhập quản trị', (
            '<div><h1>Quản trị shop</h1><p>Đăng nhập để xem đơn hàng, giao hàng và doanh thu.</p></div><!--alert-->'
            f'<form method="post" action="{LOGIN}"><input type="hidden" name="next" value="{html.escape(target)}">'
            '<input type="text" name="username" value="admin" autocomplete="username" hidden>'
            '<label for="p">Mật khẩu</label><div class="pw"><input id="p" name="password" type="password" autocomplete="current-password" required autofocus>'
            '<button type="button" aria-pressed="false" hidden>Hiện</button></div>'
            '<label class="keep"><input type="checkbox" name="keep" value="1" checked> Giữ đăng nhập 30 ngày trên máy này</label>'
            '<button class="go">Tiếp tục</button></form>'), error)

    def code_page(self, where, error=''):
        return self._login_shell('Nhập mã đăng nhập', (
            f'<div><h1>Nhập mã đăng nhập</h1><p>Mã 6 số vừa được gửi qua {html.escape(where)}. Mã hết hạn sau {CODE_SECONDS // 60} phút.</p></div><!--alert-->'
            f'<form method="post" action="{LOGIN}/code"><label for="c">Mã 6 số</label>'
            '<input class="code" id="c" name="code" inputmode="numeric" autocomplete="one-time-code" pattern="[0-9 ]{6,7}" required autofocus>'
            f'<button class="go">Đăng nhập</button></form><p>Chưa nhận được mã? <a class="again" href="{LOGIN}">Nhập lại mật khẩu</a> để gửi mã mới.</p>'), error)


def login_url(path_and_query):
    return LOGIN + '?next=' + quote(path_and_query, safe='')
