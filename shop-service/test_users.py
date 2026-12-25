"""App accounts page against a fake app API, over HTTP and pinned HTTPS."""
import json, re, shutil, ssl, subprocess, tempfile, threading, unittest, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import pgah_users as pu
import test_login

KEY = 'k' * 64
T = 1800000000000


def user(uid='u1', **more):
    return {'uid': uid, 'name': 'Khách <b>1</b>', 'email': 'a@example.com', 'phone': '0900 000 001', 'city': 'Huế', 'createdAt': T, 'lastSeen': T,
            'state': 'trial', 'plan': 'trial', 'lockedAt': 0, 'expiresAt': T, 'trialEndsAt': T, 'provider': None, 'product': None, 'revoked': False,
            'renews': False, 'platforms': ['Android'], 'devices': 1, **more}


def detail(**more):
    return user(**{'devices': [{'model': 'Xe', 'os': 'Android 13', 'app': '1.10.18', 'lastSeen': T, 'signedOut': False}], 'backup': {'at': T, 'size': 1258291},
                   'proLimit': 3, 'proDevices': [{'id': 'd' * 64, 'model': 'Màn hình', 'platform': 'android', 'lastSeen': T}],
                   'payments': [{'id': 'P', 'plan': 'yearly', 'amount': 449000, 'status': 'needs_review', 'at': T}], 'actions': [{'action': 'gift', 'detail': '30', 'at': T}], **more})


class Api(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, code, body):
        raw = json.dumps(body).encode(); self.send_response(code); self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        s = self.server; s.seen.append((self.path, None))
        if self.headers['Authorization'] != 'Bearer ' + KEY: return self.out(401, {'error': {'message': 'ADMIN_KEY_INVALID'}})
        if self.path.startswith('/v1/admin/users?'):
            return self.out(200, {'counts': {'all': 120, 'trial': 1, 'pro': 0, 'expired': 0, 'locked': 0}, 'newIn7Days': 1, 'seenIn30Days': 1, 'found': 120, 'pageSize': 50, 'users': [user(f'u{i}') for i in range(1, 51)]})
        self.out(200, s.detail)
    def do_POST(self):
        s = self.server; s.seen.append((self.path, json.loads(self.rfile.read(int(self.headers['Content-Length'])))))
        self.out(*((409, {'error': {'message': s.error}}) if s.error else (200, s.detail)))


def serve(case, cert=None):
    s = ThreadingHTTPServer(('127.0.0.1', 0), Api); s.seen, s.detail, s.error = [], detail(), ''
    if cert:
        c = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER); c.load_cert_chain(cert); s.socket = c.wrap_socket(s.socket, server_side=True)
    threading.Thread(target=s.serve_forever, daemon=True).start(); case.addCleanup(s.server_close); case.addCleanup(s.shutdown); return s


class UsersTests(test_login.LoginTests):
    def setUp(self):
        super().setUp(); self.api = serve(self); c = self.app.cfg
        c.app_api_url, c.app_api_key = f'http://127.0.0.1:{self.api.server_port}', KEY
    def test_needs_a_session_and_our_own_origin(self):
        self.assertEqual(self.call('/admin/users')[0], 303); self.assertEqual(self.call('/admin/users/lock', {'uid': 'u1'})[2], '/api/shop/admin/login')
        self.sign_in(); self.assertEqual(self.call('/admin/users/lock', {'uid': 'u1'}, origin='https://evil.example')[0], 403); self.assertEqual(self.api.seen, [])
    def test_page(self):
        self.sign_in(); st, body, _ = self.call('/admin/users?open=u1&page=1&q=kh%C3%A1ch')
        self.assertEqual(st, 200)
        for text in ('Người dùng có “khách”', 'Khách &lt;b&gt;1&lt;/b&gt;', 'Dùng thử', '1,2 MB', 'Cần kiểm tra', '449.000đ, gói 12 tháng', 'Tặng 30 ngày PRO', '1 trên 3', '1 đến 25 trong 120 người', 'tel:0900000001'): self.assertIn(text, body)
        self.assertNotIn('Khách <b>', body); self.assertNotIn(KEY, body); self.assertIn('q=kh%C3%A1ch', self.api.seen[0][0])
        self.call('/admin/users?open=' + urllib.parse.quote('../x?y', safe='')); self.assertEqual(self.api.seen[-1][0], '/v1/admin/users/..%2Fx%3Fy')
    def test_paging(self):
        for page, api, first, text in (('2', 0, 'u26', '26 đến 50'), ('3', 1, 'u1', '51 đến 75'), ('99', 2, 'u1', '101 đến 120')):
            body = self.app.admin_users_page({'page': page}); self.assertIn(text + ' trong 120 người', body); self.assertIn(f'page={api}', self.api.seen[-1][0]); self.assertEqual(re.search(r'open=(u\d+)', body)[1], first)
    def test_states(self):
        for more, texts, missing in (({'state': 'locked', 'lockedAt': T}, ['Đã khóa', 'Mở khóa tài khoản'], ['Tặng PRO', 'Đăng xuất mọi máy']),
                                     ({'state': 'pro', 'plan': 'pro', 'provider': 'apple', 'product': 'vn.phamgia.autohealth.pro_1m', 'renews': True}, ['PRO 1 tháng', 'App Store', 'tự gia hạn'], ['Tặng PRO']),
                                     ({'state': 'pro', 'plan': 'pro', 'provider': 'sepay', 'product': 'gift'}, ['Shop tặng', 'Tặng PRO'], []),
                                     ({'state': 'none', 'plan': 'none', 'expiresAt': 0, 'trialEndsAt': 0, 'backup': None, 'proDevices': [], 'phone': ''}, ['Chưa dùng PRO', 'Chưa có máy nào'], ['tel:'])):
            panel = self.app._user_panel(detail(**more), {}, lambda **k: '#')
            for t in texts: self.assertIn(t, panel)
            for t in missing: self.assertNotIn(t, panel)
    def test_actions(self):
        self.sign_in(); page = self.call('/admin/users?open=u1&tab=trial')[1]
        self.assertEqual(len(re.findall(r'name="request" value="([\w-]{24})"', page)), 4); self.assertIn('name="back_tab" value="trial"', page)
        st, _, to = self.call('/admin/users/gift', {'uid': 'u1', 'request': 'r' * 24, 'days': '30', 'back_tab': 'trial'})
        self.assertEqual(self.api.seen[-1], ('/v1/admin/users/u1', {'request': 'r' * 24, 'action': 'gift', 'days': 30})); self.assertEqual(st, 303); self.assertIn('tab=trial&open=u1&msg=', to)
        n = len(self.api.seen)
        for days in ('', '0', '367', '-1', '1.5', '٣'): self.assertIn('1 đến 366', self.app.admin_users_action('gift', {'uid': 'u1', 'days': days}))
        self.assertIn('không hợp lệ', self.app.admin_users_action('delete', {'uid': 'u1'})); self.assertEqual(len(self.api.seen), n)
        self.api.error = 'SUB_RENEWS'; self.assertIn('tự gia hạn', self.app.admin_users_action('gift', {'uid': 'u1', 'days': '1'}))
    def test_failures_are_told_and_the_rest_of_the_admin_works(self):
        self.sign_in(); c = self.app.cfg; c.app_api_key = 'x'; self.assertIn('chưa khớp', self.call('/admin/users')[1])
        c.app_api_url = 'http://127.0.0.1:9'; self.assertIn('chưa trả lời', self.call('/admin/users')[1]); c.app_api_url = 'http://10.0.0.1'; self.assertIn('phải là https', self.call('/admin/users')[1])
        c.app_api_url = ''; self.assertIn('Chưa nối', self.call('/admin/users')[1]); self.assertEqual(self.call('/admin')[0], 200)
    @unittest.skipUnless(shutil.which('openssl'), 'needs openssl')
    def test_certificate_is_pinned(self):
        with tempfile.TemporaryDirectory() as d:
            made = []
            for n in 'ab':
                key, crt, both = (str(Path(d) / (n + x)) for x in ('.key', '.crt', '.pem'))
                subprocess.run(['openssl', 'req', '-x509', '-newkey', 'rsa:2048', '-nodes', '-days', '2', '-subj', '/CN=pg-autohealth-origin', '-keyout', key, '-out', crt], check=True, capture_output=True)
                Path(both).write_text(Path(key).read_text() + Path(crt).read_text()); made.append((crt, both))
            api = serve(self, made[0][1]); c = self.app.cfg; c.app_api_url = f'https://127.0.0.1:{api.server_port}'
            c.app_api_cert = made[0][0]; self.assertEqual(pu.call(c, '/u1')['uid'], 'u1')
            c.app_api_cert = made[1][0]
            with self.assertRaises(pu.AppApiError): pu.call(c, '/u1')
            self.assertEqual(len(api.seen), 1)


# The sign-in tests run in their own module.
for name in [n for n in dir(test_login.LoginTests) if n.startswith('test_') and n not in vars(UsersTests)]:
    setattr(UsersTests, name, None)


if __name__ == '__main__':
    unittest.main()
