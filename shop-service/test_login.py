"""Admin sign-in over real HTTP: password, code, sessions, sign-out."""
import re, threading, time, unittest, urllib.error, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer
from unittest.mock import patch
import fake_telegram
import pgah_login as pl
import pgah_shop as shop
import test_ghtk

SITE = 'https://pgautohealth.com'


class Stay(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None


class LoginTests(test_ghtk.GhtkTests):
    def setUp(self):
        super().setUp(); self.tg, self.state = fake_telegram.start(); self.addCleanup(self.tg.server_close); self.addCleanup(self.tg.shutdown)
        c = self.app.cfg; c.tg_endpoint = f'http://127.0.0.1:{self.tg.server_port}'; c.tg_token = fake_telegram.TOKEN; c.tg_chat = '5'
        srv = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown); self.base = f'http://127.0.0.1:{srv.server_port}'; self.jar = {}
    def call(self, path, form=None, ip='1.1.1.1', origin=SITE, jar=None):
        jar = self.jar if jar is None else jar
        h = {'X-Real-IP': ip, 'Cookie': '; '.join(f'{k}={v}' for k, v in jar.items())}
        if form is not None and origin: h['Origin'] = origin
        data = None if form is None else urllib.parse.urlencode(form).encode()
        try: r = urllib.request.build_opener(Stay).open(urllib.request.Request(self.base + '/api/shop' + path, data=data, headers=h))
        except urllib.error.HTTPError as e: r = e
        self.set = r.headers.get_all('Set-Cookie') or []
        for item in self.set:
            k, v = item.split(';')[0].split('=', 1); jar[k] = v
            if not v: del jar[k]
        return r.status, r.read().decode(errors='replace'), r.headers.get('Location') or ''
    def password(self, pw='pw', **k): return self.call('/admin/login', {'password': pw, **k.pop('form', {})}, **k)
    def code(self): return re.search(r'shop: (\d{6})', self.state['sent'][-1]['text'])[1]
    def wrong(self): return f'{(int(self.code()) + 1) % 10**6:06d}'
    def sign_in(self, **form):
        self.assertEqual(self.password(form=form)[0], 303); return self.call('/admin/login/code', {'code': self.code()})

    def test_everything_needs_a_session(self):
        for p in ('/admin', '/admin/', '/admin/kol', '/admin/bank', '/admin/telegram', '/admin/sales', '/admin/sales.xlsx', '/admin/ship?code=PG1', '/admin/label/PG1'):
            st, body, to = self.call(p); self.assertEqual((st, body), (303, '')); self.assertEqual(to, '/api/shop/admin/login?next=' + urllib.parse.quote('/api/shop' + p, safe=''))
        for p in ('/admin/telegram/test', '/admin/bank/save', '/admin/ship/create', '/admin/kol/add', '/admin/orders/PG1'): self.assertEqual(self.call(p, {})[2], pl.LOGIN)
        self.assertEqual(self.state['sent'], []); self.assertEqual(self.call('/admin/session')[0], 401)
        r = urllib.request.Request(self.base + '/api/shop/admin', headers={'Authorization': 'Basic YWRtaW46cHc='})   # admin:pw no longer enters
        with self.assertRaises(urllib.error.HTTPError) as e: urllib.request.build_opener(Stay).open(r)
        self.assertEqual(e.exception.code, 303)
    def test_password_then_code(self):
        st, _, to = self.password(form={'next': '/api/shop/admin?tab=label', 'keep': '1'}); self.assertEqual((st, to), (303, pl.LOGIN + '?step=code')); self.assertEqual(self.call('/admin')[0], 303)
        self.assertIn('Telegram', self.call('/admin/login?step=code')[1]); code = self.code()
        st, _, to = self.call('/admin/login/code', {'code': code[:3] + ' ' + code[3:]}); self.assertEqual((st, to), (303, '/api/shop/admin?tab=label'))
        c = next(x for x in self.set if x.startswith(pl.COOKIE)); [self.assertIn(x, c) for x in ('Max-Age=2592000', 'HttpOnly', 'Secure', 'SameSite=Lax', 'Path=/api/')]
        self.assertIn('Đăng xuất', self.call('/admin')[1]); self.assertEqual(self.call('/admin/session')[:2], (204, '')); self.assertEqual(self.call('/admin/login')[2], '/api/shop/admin')
        self.assertEqual(self.call('/admin/login/code', {'code': code})[0], 200)     # used once
        with self.app.store.connect() as db: self.assertNotIn(self.jar[pl.COOKIE], str([tuple(r) for r in db.execute('SELECT * FROM admin_sessions')]))
    def test_session_ends(self):
        self.sign_in(); self.assertNotIn('Max-Age', next(x for x in self.set if x.startswith(pl.COOKIE)))
        with patch.object(pl.time, 'time', return_value=time.time() + 12 * 3600 + 5): self.assertEqual(self.call('/admin/session')[0], 401)
        old = dict(self.jar); self.assertEqual(self.call('/admin/logout', {}, origin='https://evil.example')[0], 403); self.assertEqual(self.call('/admin/logout')[0], 404); self.assertEqual(self.call('/admin/session')[0], 204)
        self.assertEqual(self.call('/admin/logout', {})[2], pl.LOGIN); self.assertNotIn(pl.COOKIE, self.jar); self.assertEqual(self.call('/admin/session', jar=old)[0], 401)
        self.sign_in(keep='1'); self.assertEqual(self.call('/admin/session')[0], 204); self.app.cfg.admin_password = 'moi'; self.assertEqual(self.call('/admin/session')[0], 401)
    def test_wrong_password_locks_the_address(self):
        for left in (4, 3, 2, 1): self.assertIn(f'Còn {left} lần thử', self.password('sai')[1])
        self.assertIn('Thử lại sau 15 phút', self.password('sai')[1]); self.assertIn('Thử lại sau 15 phút', self.password()[1]); self.assertEqual(self.state['sent'], [])
        self.assertEqual(self.password(ip='2.2.2.2')[0], 303)
        with patch.object(pl.time, 'time', return_value=time.time() + 901): self.assertEqual(self.password()[0], 303)
    def test_wrong_and_old_code(self):
        self.password(); self.assertIn('Mã chưa đúng. Còn 4 lần thử', self.call('/admin/login/code', {'code': self.wrong()})[1]); self.assertEqual(self.call('/admin/login/code', {'code': ''})[0], 200)
        with patch.object(pl.time, 'time', return_value=time.time() + 301): self.assertIn('hết hạn', self.call('/admin/login/code', {'code': self.code()})[1])
        self.assertEqual(self.call('/admin/login/code', {'code': self.code()}, jar={})[0], 200)      # code without this browser's ticket
        for i in range(3): self.call('/admin/login/code', {'code': self.wrong()}, ip=f'3.3.3.{i}')      # five wrong tries from any address end it
        self.assertIn('hết hạn', self.call('/admin/login/code', {'code': self.code()}, ip='4.4.4.4')[1]); self.assertEqual(self.call('/admin/session')[0], 401)
    def test_code_flood_is_limited(self):
        for _ in range(pl.MAX_CODES): self.assertEqual(self.password()[0], 303)
        self.assertIn('quá nhiều mã', self.password()[1]); self.assertEqual(len(self.state['sent']), pl.MAX_CODES)
    def test_other_ways_when_telegram_fails(self):
        self.state['fail'] = 500; mails = []
        self.app.deliver_message = lambda s, t, h, to, reply_to=None: mails.append((to, t))
        self.assertIn('Chưa gửi được mã', self.password()[1])                      # no mail set up either
        c = self.app.cfg; c.smtp_host = 'x'; c.smtp_from = 'a@b.vn'; c.notify_email = 'shop@b.vn'; self.assertTrue(self.app.mail_ready)
        self.assertEqual(self.password()[0], 303); self.assertEqual(mails[0][0], 'shop@b.vn'); self.assertIn('email của shop', self.call('/admin/login?step=code')[1])
        self.assertEqual(self.call('/admin/login/code', {'code': re.search(r': (\d{6})', mails[0][1])[1]})[0], 303); self.assertEqual(self.call('/admin/session')[0], 204)
        self.jar.clear(); c.admin_code = False; self.password(); self.assertEqual(self.call('/admin/session')[0], 204)
        self.jar.clear(); c.admin_code = True; c.tg_token = c.notify_email = ''; self.password(); self.assertEqual(self.call('/admin/session')[0], 204)
    def test_refused_requests(self):
        self.assertEqual(self.password(origin='https://evil.example')[0], 403); self.assertEqual(self.password(origin=None)[0], 403)
        self.app.cfg.admin_password = ''; self.assertEqual(self.password('')[0], 200); self.assertFalse(self.app.admin_ok(pl.COOKIE + '=' + 'a' * 43))
        for good in ('/api/shop/admin', '/api/shop/admin?tab=ship&open=PG1', '/api/zalo/admin/thu'): self.assertEqual(pl.safe_next(good), good)
        for bad in (None, '', 'https://evil.example', '//evil.example', '/api/shop/adminx', '/api/shop/admin\\@evil', '/api/shop/admin\r\nX: y', '/api/shop/admin\n', '/vi/', pl.LOGIN + '?next=x', '/api/shop/admin/logout'): self.assertEqual(pl.safe_next(bad), '/api/shop/admin')
        self.assertNotIn('<script>x', self.call('/admin/login?next=' + urllib.parse.quote('/api/shop/admin?"><script>x'))[1])


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_') and n not in vars(LoginTests)]: setattr(LoginTests, name, None)
if __name__ == '__main__': unittest.main()
