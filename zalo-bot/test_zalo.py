"""Run with the bot's venv: python test_zalo.py. Zalo, Telegram and Gemini are fakes."""
import contextlib
import hashlib
import http.client
import json
import os
import sqlite3
import tempfile
import threading
import time
import unittest
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pgah_zalo as z
import zalo_admin
import zalo_ai
import zalo_car
import zalo_gemini
import zalo_web

U = '246845883529197922'


class Fake(BaseHTTPRequestHandler):
    """All outside services in one server. Class attributes are the state."""
    def log_message(self, *a): pass

    @classmethod
    def reset(cls):
        cls.sent, cls.tg, cls.ai_requests, cls.ai_script, cls.refreshes = [], [], [], [], []
        cls.token, cls.refresh, cls.zalo_error, cls.on_ai = 'A0', 'R0', None, None
        cls.keys, cls.bad_keys = [], {}                 # keys used, and {key: (status, code, message)}
        cls.shop = 404                                  # no login page yet

    def do_GET(self):
        """The shop's admin session check."""
        status = Fake.shop or (204 if self.headers['Cookie'] == '__Secure-pgah_admin=ok' else 401)
        self.send_response(status)
        if status != 204:
            self.send_header('Content-Length', '0')
        self.end_headers()

    def do_POST(self):
        raw = self.rfile.read(int(self.headers['Content-Length']))
        path, status = self.path.split('?')[0], 200
        if path == '/v4/oa/access_token':
            form = dict(urllib.parse.parse_qsl(raw.decode()))
            Fake.refreshes.append(form['refresh_token'])
            if form['refresh_token'] != Fake.refresh or self.headers['secret_key'] != 'app-secret':
                out = {'error': -14014, 'error_name': 'Invalid refresh token'}
            else:
                n = len(Fake.refreshes)
                Fake.token, Fake.refresh = f'A{n}', f'R{n}'
                out = {'access_token': Fake.token, 'refresh_token': Fake.refresh, 'expires_in': '90000'}
        elif path == '/v3.0/oa/message/cs':
            if self.headers['access_token'] != Fake.token:
                out = {'error': -216, 'message': 'Access token is invalid'}
            elif Fake.zalo_error:
                out = {'error': Fake.zalo_error, 'message': 'no'}
            else:
                Fake.sent.append(json.loads(raw))
                out = {'error': 0, 'message': 'Success', 'data': {'message_id': f'm{len(Fake.sent)}'}}
        elif path.endswith('/sendMessage'):
            Fake.tg.append(json.loads(raw)['text'])
            out = {'ok': True, 'result': {}}
        else:
            Fake.ai_requests.append(json.loads(raw))
            if Fake.on_ai:
                Fake.on_ai()
            key = self.headers['x-goog-api-key']
            Fake.keys.append(key)
            step = Fake.bad_keys.get(key) or Fake.ai_script.pop(0)
            if isinstance(step[0], int):
                status, out = step[0], step[1] if len(step) == 2 else {'error': {'code': step[1], 'message': step[2]}}
            else:
                out = {'id': '', 'status': step[0], 'steps': step[1],
                       'usage': {'total_input_tokens': 1000, 'total_cached_tokens': 400, 'total_output_tokens': 60,
                                 'total_thought_tokens': 40, 'total_tool_use_tokens': 0}}
        body = json.dumps(out).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


THOUGHT = {'type': 'thought', 'signature': 's'}
BUSY = 503, 'service_unavailable', 'busy'


def say(text):
    return 'completed', [THOUGHT, {'type': 'model_output', 'content': [{'type': 'text', 'text': text}]}]


def call(name, **args):
    return 'requires_action', [THOUGHT, {'type': 'function_call', 'id': 't1', 'name': name, 'arguments': args}]


class Base(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), Fake)
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.url = f'http://127.0.0.1:{cls.server.server_port}'

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        Fake.reset()
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        orders = os.path.join(tmp.name, 'orders.db')
        db = sqlite3.connect(orders)
        db.execute('PRAGMA journal_mode=WAL')
        db.execute('CREATE TABLE orders(code TEXT, created_at TEXT, status TEXT, fulfilment TEXT, qty INT, amount INT, ship_label TEXT, phone TEXT, name TEXT, address TEXT)')
        db.execute("INSERT INTO orders VALUES('PG12345678','2026-12-22T09:00:00+07:00','paid','shipped',1,349000,'S1.A2','0901234567','Tên Khách','Địa chỉ khách')")
        db.commit()
        db.close()
        cfg = z.Config()
        cfg.data_dir, cfg.orders_db = os.path.join(tmp.name, 'z'), orders
        cfg.app_id, cfg.app_secret, cfg.oa_secret, cfg.admin_password = '360', 'app-secret', 'oa-secret', 'mk'
        cfg.api_base = cfg.oauth_base = cfg.tg_base = cfg.shop_base = cfg.ai_base = self.url
        cfg.ai_keys = ['key-one-1111', 'key-two-2222']
        cfg.tg_token, cfg.tg_chat = 'T', '1'
        os.makedirs(cfg.data_dir)
        with open(os.path.join(cfg.data_dir, 'refresh-moi'), 'w') as f:
            f.write('R0\n')
        self.cfg, self.n = cfg, 0
        self.app = z.App(cfg, quiet=0)
        self.addCleanup(self.app.pool.shutdown)
        self.app.put(mode='on')

    def event(self, name='user_send_text', text='alo', good=True, **over):
        self.n += 1
        ev = {'app_id': '360', 'sender': {'id': U}, 'recipient': {'id': '388'}, 'event_name': name,
              'message': {'text': text, 'msg_id': f'e{self.n}'}, 'timestamp': '1766460000000', **over}
        raw = json.dumps(ev, ensure_ascii=False, indent=1).encode()
        mac = hashlib.sha256(b'360' + raw + b'1766460000000' + (b'oa-secret' if good else b'x')).hexdigest()
        return raw, 'mac=' + mac

    def customer(self, text, **kw):
        self.assertTrue(self.app.handle_event(*self.event(text=text, **kw)))

    def work(self):
        for job in self.app.work_once():
            job.result()

    def texts(self):
        return [s['message']['text'] for s in Fake.sent]

    def user(self):
        with self.app.db() as db:
            return db.execute('SELECT * FROM users WHERE id=?', (U,)).fetchone()


class Chat(Base):
    def test_answer_with_intro_once(self):
        Fake.ai_script = [say('Giá **349.000đ** ạ.'), say('Dạ có ạ.')]
        self.customer('Giá bao nhiêu?')
        self.work()
        self.customer('Có ship không?')
        self.work()
        self.assertEqual(self.texts(), [z.INTRO + '\n\nGiá 349.000đ ạ.', 'Dạ có ạ.'])
        self.assertEqual(Fake.sent[0]['recipient'], {'user_id': U})
        req = Fake.ai_requests[1]
        self.assertEqual([m['type'] for m in req['input']], ['user_input', 'model_output', 'user_input'])
        self.assertEqual((req['model'], req['store'], req['generation_config']['thinking_level']), ('gemini-helium', False, 'medium'))
        first = Fake.ai_requests[0]['system_instruction']
        self.assertEqual(first.split('Bây giờ là')[0], req['system_instruction'].split('Bây giờ là')[0])     # same start, so it can be cached
        self.assertRegex(first, r'giờ làm việc của nhân viên\.$')
        usd, replies = self.app.spent()
        self.assertAlmostEqual(usd, 2 * (600 * 1.5 + 400 * 0.075 + 100 * 7.5) / 1e6)
        self.assertEqual(replies, 2)

    def test_old_model_setting_falls_back(self):
        self.app.put(model='claude-opus-5-6')
        self.assertEqual(self.app.model, 'gemini-helium')

    def test_several_messages_one_answer_and_resend_ignored(self):
        Fake.ai_script = [say('ok')]
        ev = self.event(text='một')
        self.app.handle_event(*ev)
        self.app.handle_event(*ev)
        self.customer('hai')
        self.work()
        self.work()
        self.assertEqual(len(Fake.sent), 1)
        self.assertEqual(Fake.ai_requests[0]['input'][0]['content'][0]['text'], 'một\nhai')

    def test_waits_until_customer_stops_typing(self):
        self.app.quiet = 60
        self.customer('a')
        self.assertEqual(self.app.work_once(), [])

    def test_personal_data_masked_everywhere(self):
        Fake.ai_script = [say('ok')]
        self.customer('Tôi 0901 234 567, +84901234567, a.b@gmail.com, đơn PG12345678')
        self.work()
        sent = json.dumps(Fake.ai_requests, ensure_ascii=False)
        self.assertIn('[SĐT ***4567], [SĐT ***4567], [email], đơn PG12345678', sent)
        for name in ('zalo.db', 'zalo.db-wal'):
            path = os.path.join(self.cfg.data_dir, name)
            if os.path.exists(path):
                with open(path, 'rb') as f:
                    self.assertNotIn(b'901234567', f.read())

    def test_order_lookup(self):
        Fake.ai_script = [call('tra_don', ma_don='pg12345678', bon_so_cuoi='4567'), say('Đang giao ạ.')]
        self.customer('Đơn PG12345678 số 0901234567')
        self.work()
        last = Fake.ai_requests[1]['input']
        self.assertEqual([m['type'] for m in last], ['user_input', 'thought', 'function_call', 'function_result'])
        self.assertEqual((last[1], last[3]['call_id']), (THOUGHT, 't1'))      # thinking goes back unchanged
        self.assertEqual(len(set(Fake.keys)), 1)                              # one reply stays on one key
        result = json.loads(last[3]['result'][0]['text'])
        self.assertEqual((result['thanh_toan'], result['giao_hang'], result['ma_van_don_GHTK']), ('Đã thanh toán', 'Đang giao', 'S1.A2'))
        self.assertNotRegex(json.dumps(result, ensure_ascii=False), 'Tên Khách|Địa chỉ|0901')

    def test_order_guessing_stops(self):
        wrong = self.app.find_order(U, 'PG12345678', '0000')
        self.assertEqual(wrong, self.app.find_order(U, 'PG99999999', '0000'))  # does not tell which part is wrong
        for _ in range(3):
            self.app.find_order(U, 'PG12345678', '0000')
        self.assertIn('nhiều lần', self.app.find_order(U, 'PG12345678', '4567')['loi'])

    def test_order_guessing_from_many_accounts(self):
        for i in range(5):
            self.app.find_order(f'other{i}', 'PG12345678', '0000')
        self.assertIn('nhiều lần', self.app.find_order(U, 'PG12345678', '4567').get('loi', ''))

    def test_handoff_tells_owner_once(self):
        Fake.ai_script = [call('chuyen_nhan_vien', ly_do='khieu_nai', tom_tat='Hàng móp, gọi 0901234567'), say('Shop sẽ trả lời ạ.'),
                          call('chuyen_nhan_vien', ly_do='khieu_nai', tom_tat='Hỏi lại'), say('Dạ.')]
        for text in ('Hàng móp', 'Sao lâu vậy'):
            self.customer(text)
            self.work()
        self.assertEqual(len(Fake.tg), 1)
        self.assertIn('Khiếu nại: Hàng móp, gọi [SĐT ***4567]', Fake.tg[0])
        self.assertTrue(self.user()['waiting'])

    def test_bot_quiet_after_person_answers(self):
        self.customer('alo')
        self.customer('Shop đây', name='oa_send_text', sender={'id': '388', 'admin_id': '42'}, recipient={'id': U})
        self.customer('Cảm ơn')
        self.work()
        self.assertEqual((Fake.ai_requests, Fake.sent), ([], []))

    def test_own_api_messages_do_not_pause(self):
        Fake.ai_script = [say('ok')]
        self.customer('ok', name='oa_send_text', sender={'id': '388'}, recipient={'id': U})
        self.customer('alo')
        self.work()
        self.assertEqual(len(Fake.sent), 1)

    def test_person_answers_while_ai_is_thinking(self):
        Fake.ai_script = [say('muộn')]
        Fake.on_ai = lambda: self.customer('Shop đây', name='oa_send_text', sender={'id': '388', 'admin_id': '42'}, recipient={'id': U})
        self.customer('alo')
        self.work()
        self.assertEqual(Fake.sent, [])

    def test_modes(self):
        self.app.put(mode='test')
        self.customer('alo')
        self.work()
        self.assertEqual(Fake.ai_requests, [])
        Fake.ai_script = [say('ok')]
        z.zalo_admin.action(self.app, 'tester', {'u': U})
        self.customer('alo 2')
        self.work()
        self.assertEqual(len(Fake.sent), 1)
        self.app.put(mode='off')
        self.customer('alo 3')
        self.work()
        self.assertEqual(len(Fake.sent), 1)

    def test_picture_and_ai_failure_and_cap(self):
        self.customer('', name='user_send_sticker')
        self.work()
        self.assertEqual((Fake.sent, Fake.tg), ([], []))
        self.customer('', name='user_send_image')
        self.work()
        self.assertEqual(self.texts(), [z.ONLY_TEXT])
        Fake.ai_script = [(400, 'invalid_request', 'bad')]
        self.customer('hỏi')
        self.work()
        self.assertEqual(self.texts()[1:], [z.SORRY])
        self.app.put(cap_usd='0')
        self.customer('hỏi nữa')
        self.work()
        self.assertEqual(len(self.texts()), 2)       # the same apology is not repeated
        self.assertIn('hạn mức AI', Fake.tg[-1])

    def test_refusal_goes_to_person(self):
        Fake.ai_script = [('failed', [])]
        self.customer('hỏi')
        self.work()
        self.assertEqual(self.texts(), [z.SORRY])

    def test_withdraw_deletes(self):
        self.customer('alo')
        self.customer('', name='user_withdraw', user_id=U)
        self.assertIsNone(self.user())


class Keys(Base):
    ONE, TWO = 'key-one-1111', 'key-two-2222'

    def ask(self, text='hỏi'):
        self.customer(text)
        self.work()

    def test_keys_take_turns(self):
        Fake.ai_script = [say('ok')] * 4
        for _ in range(4):
            self.ask()
        self.assertEqual(Fake.keys, [self.ONE, self.TWO] * 2)

    def test_key_out_of_quota_rests(self):
        Fake.bad_keys = {self.ONE: (429, 'quota_exceeded', 'daily')}
        Fake.ai_script = [say('ok')] * 3
        for _ in range(3):
            self.ask()
        self.assertEqual(Fake.keys, [self.ONE] + [self.TWO] * 3)
        self.assertEqual(len(Fake.sent), 3)
        self.assertEqual(Fake.tg, [])
        page = z.zalo_admin.page(self.app, {})
        self.assertIn('Khóa Google …1111</dt><dd class="bad">Đã hết lượt trong ngày', page)
        self.assertIn('Khóa Google …2222</dt><dd class="ok">Sẵn sàng', page)
        self.assertNotIn(self.ONE, page)

    def test_refused_key_told_once_without_the_key(self):
        for error in ((401, 'authentication', 'no'), (403, 'permission_denied', 'no'), (400, [{'error': {'code': 400, 'message': 'API key not valid. Please pass a valid API key.', 'status': 'INVALID_ARGUMENT'}}])):
            Fake.keys, Fake.tg = [], []
            gemini = zalo_gemini.Gemini([self.ONE, self.TWO], self.url, self.app.telegram)
            self.app.ai.client = gemini
            Fake.bad_keys, Fake.ai_script = {self.ONE: error}, [say('ok')] * 2
            self.ask()
            gemini.keys[0].rest_until = 0                # an hour later it is still refused
            self.ask()
            self.assertEqual(len(Fake.tg), 1)
            self.assertIn('…1111', Fake.tg[0])
            self.assertNotIn(self.ONE, Fake.tg[0])

    def test_all_keys_down_goes_to_person(self):
        Fake.bad_keys = {k: (429, 'quota_exceeded', 'daily') for k in (self.ONE, self.TWO)}
        self.ask()
        self.assertEqual(Fake.keys, [self.ONE, self.TWO])
        self.assertIn('Không còn khóa Google nào dùng được', Fake.tg[0])
        self.assertIn(z.SORRY, self.texts()[0])

    def test_short_limits_are_waited_out(self):
        zalo_gemini.RATE_REST, zalo_gemini.BUSY_REST, old = 0.05, 0.05, (zalo_gemini.RATE_REST, zalo_gemini.BUSY_REST)
        self.addCleanup(lambda: vars(zalo_gemini).update(RATE_REST=old[0], BUSY_REST=old[1]))
        Fake.ai_script = [(429, 'rate_limit_exceeded', 'slow'), BUSY, say('ok')]
        self.ask()
        self.assertEqual((len(Fake.keys), len(Fake.sent)), (3, 1))

    def test_key_fails_in_the_middle(self):
        Fake.ai_script = [call('chuyen_nhan_vien', ly_do='khac', tom_tat='x'), (429, 'quota_exceeded', 'daily'),
                          call('chuyen_nhan_vien', ly_do='khac', tom_tat='x'), say('Dạ')]
        self.ask()
        self.assertEqual(Fake.keys, [self.ONE] * 2 + [self.TWO] * 2)
        self.assertEqual([len(r['input']) for r in Fake.ai_requests], [1, 4, 1, 4])
        self.assertEqual((len(Fake.tg), len(Fake.sent)), (1, 1))

    def test_daily_quota_in_the_older_error_shape(self):
        detail = {'violations': [{'quotaId': 'GenerateRequestsPerDayPerProjectPerModel-FreeTier'}]}
        Fake.ai_script = [(429, [{'error': {'code': 429, 'message': 'You exceeded your current quota', 'details': [detail]}}]), say('ok')]
        self.ask()
        self.assertIn('hết lượt trong ngày', self.app.gemini.status()[0][2])

    def test_no_keys(self):
        self.cfg.ai_keys = []
        app = z.App(self.cfg, quiet=0)
        self.assertFalse(app.health()['ai'])
        self.assertIn('Chưa có khóa', z.zalo_admin.page(app, {}))


class Zalo(Base):
    def test_signature(self):
        self.assertFalse(self.app.handle_event(*self.event(good=False)))
        raw, mac = self.event()
        self.assertFalse(self.app.handle_event(raw, None))
        self.assertFalse(self.app.handle_event(raw + b' ', mac))
        self.assertTrue(self.app.handle_event(raw, mac.replace('mac=', '')))

    def test_token_used_once_and_kept(self):
        self.assertFalse(os.path.exists(os.path.join(self.cfg.data_dir, 'refresh-moi')))
        threads = [threading.Thread(target=self.app.access_token) for _ in range(5)]
        [t.start() for t in threads]
        [t.join() for t in threads]
        self.assertEqual(Fake.refreshes, ['R0'])
        Fake.token = 'elsewhere'                     # Zalo no longer accepts our token
        self.app.send_zalo(U, 'x')
        self.assertEqual(Fake.refreshes, ['R0', 'R1'])
        self.assertEqual(self.app.get('refresh_token'), 'R2')

    def test_dead_refresh_token_reported_once(self):
        Fake.refresh = 'other'
        for _ in range(2):
            with self.assertRaises(z.ZaloError):
                self.app.access_token()
        self.assertEqual(len(Fake.tg), 1)
        self.assertFalse(self.app.health()['zalo'])

    def test_zalo_refuses_message(self):
        Fake.zalo_error, Fake.ai_script = -230, [say('ok')]
        self.customer('alo')
        self.work()
        self.work()
        self.assertEqual(len(Fake.ai_requests), 1)
        self.assertIn('-230', Fake.tg[0])

    def test_long_text_split(self):
        parts = z.split_text('Câu này dài. ' * 300)
        self.assertTrue(all(len(p) <= z.ZALO_LIMIT for p in parts))
        self.assertEqual(''.join(parts).replace(' ', ''), ('Câu này dài. ' * 300).replace(' ', ''))


class Web(Base):
    def setUp(self):
        super().setUp()
        self.web = ThreadingHTTPServer(('127.0.0.1', 0), z.make_handler(self.app))
        threading.Thread(target=self.web.serve_forever, daemon=True).start()
        self.addCleanup(self.web.server_close)
        self.addCleanup(self.web.shutdown)

    def req(self, path, data=None, **headers):
        class Stay(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a): return None
        r = urllib.request.Request(f'http://127.0.0.1:{self.web.server_port}/api/zalo{path}', data=data,
                                   headers={k.replace('_', '-'): v for k, v in headers.items()})
        try:
            with urllib.request.build_opener(Stay).open(r) as res:
                return res.status, res.read().decode()
        except urllib.error.HTTPError as exc:
            return exc.code, exc.read().decode()

    def test_pages_and_guards(self):
        auth = {'Authorization': 'Basic YWRtaW46bWs='}
        self.assertEqual(self.req('/admin')[0], 401)
        self.assertEqual(self.req('/admin/mode', b'mode=off', **auth)[0], 403)
        self.assertEqual(self.req('/admin/mode', b'mode=off', Origin=self.cfg.public_base)[0], 401)
        self.assertEqual(self.req('/admin/mode', b'mode=off', Origin=self.cfg.public_base, **auth)[0], 303)
        self.assertEqual(self.app.mode, 'off')
        self.assertEqual(self.req('/webhook', b'{"bad"')[0], 200)
        raw, mac = self.event(text='<script>alert(1)</script>')
        self.assertEqual(self.req('/webhook', raw, X_ZEvent_Signature=mac)[0], 200)
        page = self.req(f'/admin?u={U}', **auth)[1]
        self.assertIn('&lt;script&gt;alert(1)', page)
        self.assertNotIn('<script>alert', page)
        for secret in ('app-secret', 'oa-secret', 'R0', 'A1'):
            self.assertNotIn(f'>{secret}<', page)
        self.assertEqual(json.loads(self.req('/health')[1])['mode'], 'off')

    def test_shop_login(self):
        basic, cookie = {'Authorization': 'Basic YWRtaW46bWs='}, {'Cookie': '__Secure-pgah_admin=ok'}
        origin = {'Origin': self.cfg.public_base}
        Fake.shop = None
        self.assertEqual(self.req('/admin', **cookie)[0], 200)
        self.assertEqual(self.req('/admin/mode', b'mode=off', **cookie)[0], 403)
        self.assertEqual(self.req('/admin', **basic)[0], 303)               # the password alone is no longer enough
        self.assertEqual(self.req('/admin', Cookie='__Secure-pgah_admin=no')[0], 303)
        self.assertEqual(self.req('/admin/mode', b'mode=off', **origin, **basic)[0], 303)
        self.assertEqual(self.app.mode, 'on')
        self.assertEqual(self.req('/admin/mode', b'mode=off', **origin, **cookie)[0], 303)
        self.assertEqual(self.app.mode, 'off')
        self.assertEqual(self.location('/admin/thu?msg=x'), '/api/shop/admin/login?next=%2Fapi%2Fzalo%2Fadmin%2Fthu')
        for down in (500, 502):
            Fake.shop = down
            self.assertEqual(self.req('/admin', **basic)[0], 503)
        self.cfg.shop_base = 'http://127.0.0.1:1'
        self.assertEqual(self.req('/admin', **basic, **cookie)[0], 503)

    def location(self, path):
        con = http.client.HTTPConnection('127.0.0.1', self.web.server_port)
        con.request('GET', '/api/zalo' + path)
        with contextlib.closing(con):
            return con.getresponse().headers['Location']

    def test_trial_chat_stays_inside(self):
        Fake.ai_script = [call('chuyen_nhan_vien', ly_do='khac', tom_tat='x'), say('Dạ'), call('kiem_tra_xe', hang='Toyota', mau='Vios',
                          nam=2023, nhien_lieu='xang_dau', loai_xe='khong_ro', da_thay_cong_16_chan=False), say('Được ạ')]
        page, back = z.zalo_admin.action(self.app, 'ask', {'text': 'gọi 0901234567'})
        self.assertEqual(page, '/thu')
        self.assertIn('Khác, x', back['msg'])
        self.assertIn('Toyota Vios 2023, Sử dụng được', z.zalo_admin.action(self.app, 'ask', {'text': 'vios'})[1]['msg'])
        self.assertEqual((Fake.sent, Fake.tg), ([], []))
        auth = {'Authorization': 'Basic YWRtaW46bWs='}
        self.assertEqual(self.req('/admin/thu')[0], 401)
        self.assertIn('[SĐT ***4567]', self.req('/admin/thu', **auth)[1])
        self.assertIn('Chưa có tin nào', self.req('/admin', **auth)[1])
        z.zalo_admin.action(self.app, 'trial-clear', {})
        self.assertEqual(self.app.history('thu'), [])

    def test_samples_run_on_both_models(self):
        with open(z.zalo_trial.SAMPLES, encoding='utf-8') as f:
            samples = json.load(f)
        Fake.ai_script = [say('349.000đ')] * 2 * sum(len(s['khach']) for s in samples)
        self.assertTrue(z.zalo_trial.run_samples(self.app))
        self.assertFalse(z.zalo_trial.run_samples(self.app))
        with z.zalo_trial.running:
            pass
        result = json.loads(self.app.get('mau'))
        self.assertTrue(result['xong'])
        first = result['cau'][0]['kq']
        self.assertEqual([first[m]['sai'] for m in zalo_ai.MODELS], [[], []])
        self.assertIn('chưa dùng công cụ tra_don', next(c for c in result['cau'] if c.get('cong_cu') == 'tra_don')['kq']['gemini-helium']['sai'][0])
        self.assertIn('Đã chạy xong', self.req('/admin/thu', Authorization='Basic YWRtaW46bWs=')[1])

    def test_shop_answers_reach_the_ai(self):
        z.zalo_admin.action(self.app, 'answer', {'q': 'Có bán sỉ không?', 'a': 'Có, từ 50 bộ.'})
        Fake.ai_script = [say('ok')]
        self.customer('sỉ?')
        self.work()
        self.assertIn('Khách hỏi: Có bán sỉ không?\nTrả lời: Có, từ 50 bộ.', Fake.ai_requests[0]['system_instruction'])


class Rules(unittest.TestCase):
    brands = zalo_car.load()

    def level(self, brand, model, year, fuel='xang_dau', kind='khong_ro', port=False):
        return zalo_car.check(self.brands, brand, model, year, fuel, kind, port).get('ket_qua')

    def test_same_levels_as_website(self):
        yes, maybe, no = zalo_car.LABEL['yes'], zalo_car.LABEL['maybe'], zalo_car.LABEL['no']
        self.assertEqual(self.level('Toyota', 'vios', 2023), yes)
        self.assertEqual(self.level('toyota', 'Toyota Vios', 2015), maybe)
        self.assertEqual(self.level('Toyota', 'Vios', 2015, port=True), yes)
        self.assertEqual(self.level('Toyota', 'Vios', 2004), no)
        self.assertEqual(self.level('Toyota', 'Vios', 1995), no)
        self.assertEqual(self.level('Hãng lạ', 'X', 2020, kind='xe_tai_nang_hoac_xe_khach'), no)
        self.assertEqual(self.level('BYD', 'Atto 3', 2024, 'dien', port=True), maybe)
        self.assertIsNone(self.level('Toyota', 'Vios', 2020, 'khong_ro'))
        self.assertIsNone(self.level('Hãng lạ', 'X', 2020))

    def test_unlisted_model_suggests(self):
        r = zalo_car.check(self.brands, 'Mazda', 'CX', 2020, 'xang_dau', 'khong_ro', False)
        self.assertIn('can_hoi_them', r)

    def test_reply_cleaning(self):
        self.assertEqual(zalo_ai.clean_reply('## Mua\n- [đây](https://pgautohealth.com/vi/mua/)\n- http://xau.com/a'),
                         'Mua\n• đây: https://pgautohealth.com/vi/mua/\n•')

    def test_working_hours(self):
        self.assertIn('trong giờ', zalo_ai.moment(datetime(2026, 12, 23, 8, 0)))
        self.assertIn('ngoài giờ', zalo_ai.moment(datetime(2026, 12, 23, 17, 30)))
        self.assertIn('ngoài giờ', zalo_ai.moment(datetime(2026, 12, 27, 10, 0)))


class Website(Base):
    def post(self, name, ip='1.1.1.1', same_site=True, **data):
        return self.app.web.handle(name, json.dumps(data).encode(), ip, same_site)

    def form(self, **over):
        return call('mo_don_hang', **{'so_bo': 2, 'ma_gioi_thieu': 'an 10', 'ho_ten': '', 'dia_chi': '', 'phuong_xa': '', 'tinh_thanh': '', **over})

    def test_chat_masks_and_keeps_history(self):
        Fake.ai_script = [say('Dạ có ạ'), say('349.000đ ạ')]
        status, a = self.post('chat', tin='Số em 0901234567, xe Vios dùng được không?')
        self.assertEqual((status, a['tra_loi']), (200, 'Dạ có ạ'))
        self.post('chat', tin='Giá?', phien=a['phien'])
        sent = Fake.ai_requests[1]
        self.assertNotIn('0901234567', json.dumps(Fake.ai_requests))
        self.assertEqual([s['type'] for s in sent['input']], ['user_input', 'model_output', 'user_input'])
        self.assertIn('website pgautohealth.com', sent['system_instruction'])
        self.assertIn('mo_don_hang', [t['name'] for t in sent['tools']])
        self.assertEqual(Fake.sent, [])                 # nothing goes to Zalo

    def test_zalo_does_not_get_the_order_tool(self):
        Fake.ai_script = [say('Dạ')]
        self.app.ai.reply('gemini-helium', [], [('khach', 'alo')], datetime.now(), {}, lambda usd: None)
        self.assertNotIn('mo_don_hang', json.dumps(Fake.ai_requests))

    def test_order_form_opens_without_an_order(self):
        Fake.ai_script = [self.form(tinh_thanh='Hà Nội'), say('Mời anh/chị điền phiếu')]
        _, a = self.post('chat', tin='Mua 2 bộ, mã an 10')
        self.assertEqual((a['phieu']['so_bo'], a['phieu']['ma'], a['phieu']['tinh']), (2, 'AN10', 'Hà Nội'))
        self.assertIn('chưa có đơn nào', json.dumps(Fake.ai_requests[1], ensure_ascii=False))
        Fake.ai_script = [self.form(so_bo=51), say('Tối đa 50 bộ')]
        self.assertNotIn('phieu', self.post('chat', tin='Mua 51 bộ')[1])

    def test_order_state_comes_from_the_shop(self):
        db = sqlite3.connect(self.cfg.orders_db)
        db.execute("INSERT INTO orders VALUES('PG00000001','2026-12-24T09:00:00+07:00','pending','new',1,349000,NULL,'0901234567','Tên Khách','Địa chỉ khách')")
        db.commit()
        db.close()
        for code, words in (('PG00000001', 'chưa được duyệt'), ('PG12345678', 'đơn đã được duyệt')):
            Fake.ai_script = [say('Dạ')]
            self.post('chat', tin='Tôi chuyển tiền rồi', don=code)
            system = Fake.ai_requests[-1]['system_instruction']
            self.assertIn(words, system.split('ĐƠN TRONG KHUNG CHAT:')[-1])
            self.assertIn('349.000đ', system.split('ĐƠN TRONG KHUNG CHAT:')[-1])
            self.assertNotIn('Tên Khách', system)
        Fake.ai_script = [say('Dạ')]
        self.post('chat', tin='alo', don="PG1' OR 1=1")
        self.assertNotIn('ĐƠN TRONG KHUNG CHAT: ', Fake.ai_requests[-1]['system_instruction'])

    def test_call_back(self):
        Fake.ai_script = [call('chuyen_nhan_vien', ly_do='khieu_nai', tom_tat='Hàng lỗi, gọi 0901234567'), say('Mời để lại số')]
        _, a = self.post('chat', tin='Hàng lỗi rồi')
        self.assertTrue(a['lien_he'])
        self.assertEqual(self.post('goi-lai', phien=a['phien'], sdt='123')[0], 422)
        self.assertEqual(Fake.tg, [])
        self.assertEqual(self.post('goi-lai', phien=a['phien'], sdt='0901 234 567')[0], 200)
        self.assertEqual(len(Fake.tg), 1)
        self.assertIn('Khiếu nại', Fake.tg[0])
        self.assertNotIn('0901234567', Fake.tg[0])
        page = zalo_admin.page(self.app, {'u': a['phien']})
        self.assertIn('0901234567', page)
        self.assertIn('Khách web', page)
        self.app.forget(a['phien'])
        self.assertNotIn('0901234567', zalo_admin.page(self.app, {'u': a['phien']}))
        self.assertEqual([self.post('goi-lai', sdt='0901234567')[0] for _ in range(3)], [200, 200, 429])

    def test_guards(self):
        self.assertEqual(self.post('chat', same_site=False, tin='a')[0], 403)
        self.assertEqual(self.post('khac', tin='a')[0], 404)
        self.assertEqual(self.post('chat', tin='a' * 1001)[0], 422)
        self.assertEqual(self.app.web.handle('chat', b'[]', '1', True)[0], 400)
        Fake.ai_script = [say('Dạ')]
        made_up = 'web-' + '0' * 32
        self.assertNotEqual(self.post('chat', tin='a', phien=made_up)[1]['phien'], made_up)
        zalo_admin.action(self.app, 'web', {'web': 'off'})
        self.assertEqual(self.post('chat', tin='a')[0], 503)

    def test_limits(self):
        Fake.ai_script = [say('Dạ')] * 60
        got = [self.post('chat', ip='9.9.9.9', tin='a')[0] for _ in range(41)]
        self.assertEqual((got.count(200), got[-1]), (40, 429))
        self.assertEqual(self.post('chat', ip='8.8.8.8', tin='a')[0], 200)
        asked = len(Fake.ai_requests)
        self.app.web.spend(1.0)                         # a tenth of the 10 USD month
        self.assertTrue(self.post('chat', ip='7.7.7.7', tin='a')[1]['lien_he'])
        self.assertEqual(len(Fake.ai_requests), asked)
        self.assertFalse(self.app.cap_reached())        # Zalo goes on

    def test_ai_down(self):
        Fake.bad_keys = {k: (400, 'invalid', 'bad request') for k in self.cfg.ai_keys}
        status, a = self.post('chat', tin='a')
        self.assertEqual((status, a['tra_loi'], a['lien_he']), (200, zalo_web.TROUBLE, True))
        self.assertFalse(self.app.web.busy)

    def test_over_http(self):
        server = ThreadingHTTPServer(('127.0.0.1', 0), z.make_handler(self.app))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        base = f'http://127.0.0.1:{server.server_port}/api/tu-van/'
        self.assertEqual(json.load(urllib.request.urlopen(base + 'trang-thai')), {'bat': True})
        Fake.ai_script = [say('Dạ')]
        req = urllib.request.Request(base + 'chat', json.dumps({'tin': 'alo'}).encode(), {'Origin': self.cfg.public_base, 'X-Real-IP': '1.2.3.4'})
        self.assertEqual(json.load(urllib.request.urlopen(req))['tra_loi'], 'Dạ')
        self.assertIn(('chat', '1.2.3.4'), self.app.web.hits)
        with self.assertRaises(urllib.error.HTTPError):
            urllib.request.urlopen(urllib.request.Request(base + 'chat', b'{"tin":"a"}', {'Origin': 'https://xau.com'}))


if __name__ == '__main__':
    unittest.main()
