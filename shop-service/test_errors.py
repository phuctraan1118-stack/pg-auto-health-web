"""Error reports page and Telegram notices against a fake app API."""
import threading, unittest, urllib.parse, json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import pgah_errors as pe
import pgah_telegram
import test_login

KEY, T = 'k' * 64, 1800000000000


def report(n=1, **more):
    return {'seq': n, 'code': f'K7M-42{"23456789ABCDEFGHJKMNPQRSTUVWXYZ"[n - 1]}', 'uid': 'u1', 'at': T, 'seenAt': T, 'platform': 'android', 'app': '1.11.5 (87)', 'phone': 'Xiaomi', 'os': 'Android 14', 'vehicle': 'Toyota <b>Altis</b>',
            'adapter': 'ELM327 v1.5', 'link': 'BLE', 'error': 'Xe không trả lời\n• Bật khóa', 'note': 'Đèn "đỏ"', 'state': 'new', 'name': 'Khách Ẩn', 'email': 'a@example.com', 'phoneNumber': '0900 000 001', **more}


class Api(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, code, body):
        raw = json.dumps(body).encode(); self.send_response(code); self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        s = self.server; s.seen.append((self.path, None)); u = urllib.parse.urlsplit(self.path); q = dict(urllib.parse.parse_qsl(u.query))
        if s.error: return self.out(404, {'error': {'message': s.error}})
        if u.path != '/v1/admin/error-reports': return self.out(200, {**report(), 'log': '13:10  ATZ → <ELM327>\n'})
        counts = {'all': len(s.rows), 'new': len(s.rows), 'working': 0, 'done': 0}
        if 'after' in q: return self.out(200, {'counts': counts, 'last': max((r['seq'] for r in s.rows), default=0), 'reports': [r for r in s.rows if r['seq'] > int(q['after'])][:20]})
        self.out(200, {'counts': counts, 'found': 30, 'page': int(q['page']), 'pageSize': 25, 'reports': s.rows})
    def do_POST(self):
        s = self.server; s.seen.append((self.path, json.loads(self.rfile.read(int(self.headers['Content-Length']))))); self.out(200, {**report(), 'log': 'x'})


class ErrorsTests(test_login.LoginTests):
    def setUp(self):
        super().setUp(); s = self.api = ThreadingHTTPServer(('127.0.0.1', 0), Api); s.seen, s.rows, s.error = [], [report()], ''
        threading.Thread(target=s.serve_forever, daemon=True).start(); self.addCleanup(s.server_close); self.addCleanup(s.shutdown)
        c = self.app.cfg; c.app_api_url, c.app_api_key = f'http://127.0.0.1:{s.server_port}', KEY
        self.sent = []; self.app.telegram_send = lambda text, path='': self.sent.append((text, path))
    def test_needs_a_session(self):
        for p in ('/admin/errors', '/admin/errors/file?code=K7M-422'): self.assertEqual(self.call(p)[0], 303)
        self.assertEqual(self.call('/admin/errors/mark', {'code': 'K7M-422', 'state': 'done'})[2], '/api/shop/admin/login'); self.assertEqual(self.api.seen, [])
    def test_list_and_report(self):
        self.sign_in(); st, body, _ = self.call('/admin/errors?tab=new&page=2'); self.assertEqual(st, 200)
        for t in ('K7M-422', 'Toyota &lt;b&gt;Altis', '26 đến 30 trong 30 báo lỗi', 'Xe không trả lời'): self.assertIn(t, body)
        self.assertIn('page=1', self.api.seen[-1][0]); self.assertIn('26 đến 30', self.app.admin_errors_page({'page': '99'}))
        body = self.call('/admin/errors?open=K7M-422&tab=new')[1]
        for t in ('&lt;ELM327&gt;', 'tel:0900000001', 'Đèn &quot;đỏ&quot;', 'name="back_tab" value="new"', 'data-copy="Mã báo lỗi: K7M-422'): self.assertIn(t, body)
        self.assertNotIn('<ELM327>', body); self.assertNotIn(KEY, body)
        st, text, _ = self.call('/admin/errors/file?code=K7M-422'); self.assertEqual(st, 200); self.assertIn('<ELM327>', text); self.assertEqual(self.call('/admin/errors/file?code=../x')[0], 404)
    def test_mark(self):
        self.sign_in(); st, _, to = self.call('/admin/errors/mark', {'code': 'K7M-422', 'state': 'done', 'back_tab': 'new'})
        self.assertEqual(st, 303); self.assertIn('tab=new&open=K7M-422&msg=', to); self.assertIn(('/v1/admin/error-reports/K7M-422', {'state': 'done'}), self.api.seen)
        n = len(self.api.seen)
        for f in ({'code': '../users', 'state': 'done'}, {'code': 'K7M-422', 'state': 'x'}): self.assertIn('không hợp lệ', self.app.admin_errors_action(f))
        self.assertEqual(len(self.api.seen), n)
    def test_told_once_without_the_sender(self):
        self.app.cfg.tg_token, self.app.cfg.tg_chat = 't', '1'; self.assertTrue(self.app.cfg.tg_ready)
        self.app.errors_once(); self.app.errors_once(); self.assertEqual(len(self.sent), 1); text, path = self.sent[0]
        self.assertIn('K7M-422', text); self.assertEqual(path, '/errors?open=K7M-422'); self.assertEqual(self.app.errors_new(), 1)
        for private in ('Khách Ẩn', '0900', 'example', 'Đèn', 'Bật khóa'): self.assertNotIn(private, text)
        self.assertIn('Báo lỗi từ app<b>1</b>', self.app.admin_errors_page({}))
        self.api.rows = [report(n) for n in range(1, 11)]; self.app.errors_once(); self.assertEqual(len(self.sent), 1 + 5 + 1); self.app.errors_once(); self.assertEqual(len(self.sent), 7)
    def test_failed_message_is_sent_later(self):
        self.app.cfg.tg_token, self.app.cfg.tg_chat = 't', '1'; keep = self.app.telegram_send
        def fail(*a): raise pgah_telegram.TelegramError('x')
        self.app.telegram_send = fail
        with self.assertRaises(pgah_telegram.TelegramError): self.app.errors_once()
        self.app.telegram_send = keep; self.app.errors_once(); self.assertEqual(len(self.sent), 1)
    def test_older_app_server(self):
        self.api.error = 'NOT_FOUND'; self.assertIn('chưa cài phần nhận báo lỗi', self.app.admin_errors_page({})); self.app.cfg.app_api_url = ''; self.assertIn('Chưa nối', self.app.admin_errors_page({}))


for name in [n for n in dir(test_login.LoginTests) if n.startswith('test_') and n not in vars(ErrorsTests)]:
    setattr(ErrorsTests, name, None)

if __name__ == '__main__':
    unittest.main()
