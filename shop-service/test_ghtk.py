"""GHTK shipping and the order admin, against a fake GHTK server."""
import base64, json, os, tempfile, threading, time, unittest
import urllib.error, urllib.parse, urllib.request
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import pgah_admin, pgah_email, pgah_ghtk
import pgah_shop as shop

SECRET = 's' * 32


class FakeGhtk(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def out(self, body, code=200, ctype='application/json'):
        raw = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(code); self.send_header('Content-Type', ctype)
        self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)
    def do_GET(self):
        s = self.server; path, _, query = self.path.partition('?')
        if self.headers.get('Token') != 'tok': return self.out(b'', 403)
        if path.endswith('/fee'):
            s.fees.append(urllib.parse.parse_qs(query))
            if s.fee_error: return self.out({'success': False, 'message': s.fee_error})
            return self.out({'success': True, 'fee': {'fee': 35000, 'delivery': False}})      # as the real one does for road
        if '/label/' in path: return self.out(b'%PDF-1.4 x', ctype='application/pdf')
        label = path.rsplit('/', 1)[1]
        if label in s.tracking: return self.out({'success': True, 'order': s.tracking[label]})
        return self.out({'success': False, 'message': 'Không tìm thấy đơn'})
    def do_POST(self):
        s = self.server; raw = self.rfile.read(int(self.headers.get('Content-Length') or 0))
        if self.headers.get('Token') != 'tok': return self.out(b'', 403)
        if '/cancel/' in self.path:
            s.cancelled.append(self.path.rsplit('/', 1)[1]); return self.out({'success': s.can_cancel, 'message': 'x'})
        data = json.loads(raw); s.posts.append(data); oid = data['order']['id']
        if s.wards is not None and data['order']['ward'] not in s.wards: return self.out({'success': False, 'message': 'Sai phường xã'})
        if s.mode == 'refuse': return self.out({'success': False, 'message': 'Sai địa chỉ'})
        if oid in s.orders:
            return self.out({'success': False, 'message': 'trùng', 'error': {'code': 'ORDER_ID_EXIST', 'partner_id': oid, 'ghtk_label': s.orders[oid], 'status': 2}})
        s.orders[oid] = f'S1.A1.{1000 + len(s.orders)}'
        if s.mode == 'lost': return self.out(b'<html>bad gateway</html>', 502)     # saved, but the answer is lost
        if s.mode == 'slow': time.sleep(.3)
        self.out({'success': True, 'order': {'partner_id': oid, 'label': s.orders[oid], 'fee': '36750', 'status_id': 2}})


class GhtkTests(unittest.TestCase):
    def setUp(self):
        self.fake = ThreadingHTTPServer(('127.0.0.1', 0), FakeGhtk)
        self.fake.__dict__.update(fees=[], posts=[], orders={}, tracking={}, cancelled=[], mode='ok', fee_error='', wards=None, can_cancel=True)
        threading.Thread(target=self.fake.serve_forever, daemon=True).start()
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {
            'DB_PATH': str(Path(self.tmp.name) / 'o.db'), 'SHOP_OPEN': '1', 'SHIPPING_FEE_VND': '0', 'PRICE_INCLUDES_VAT': '1',
            'SEPAY_API_KEY': 'k', 'SEPAY_BANK': 'MB', 'SEPAY_ACCOUNT': '1', 'ADMIN_PASSWORD': 'pw', 'SMTP_HOST': 'smtp', 'SMTP_FROM': 'a@b.vn',
            'GHTK_ENDPOINT': f'http://127.0.0.1:{self.fake.server_port}', 'GHTK_TOKEN': 'tok', 'GHTK_PARTNER_CODE': 'S1',
            'GHTK_WEBHOOK_SECRET': SECRET, 'GHTK_PICK_NAME': 'Shop', 'GHTK_PICK_TEL': '0900000000', 'GHTK_PICK_ADDRESS': 'Số 14',
            'GHTK_PICK_WARD': 'Xã Bến Lức', 'GHTK_PICK_PROVINCE': 'Tây Ninh'})
        self.env.start(); self.app = shop.App(shop.Config()); self.mails = []
        self.app.deliver_message = lambda *a, to: self.mails.append((to, a))
        self.n = 0
    def tearDown(self):
        self.env.stop(); self.fake.shutdown(); self.fake.server_close(); time.sleep(.02); self.tmp.cleanup()
    def order(self, **kw):
        self.n += 1; code = 'PG%08d' % (10000000 + self.n)
        v = dict(code=code, created_at=shop.now_iso(), updated_at='x', status='paid', sku='S', qty=2, unit_price=349000, shipping_fee=0,
                 amount=698000, name='Khách <b>', phone='0912345678', email='k@x.vn', address='1 Đường A', ward='Xã B', province='Lâm Đồng', method='bank')
        v.update(kw)
        with self.app.store.connect() as db:
            db.execute(f"INSERT INTO orders({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
        return code
    def row(self, code): return self.app.order_row(code)
    def hook(self, label, status, at='2026-12-23T10:00:00+07:00', **kw):
        return self.app.handle_ghtk(SECRET, dict(label_id=label, partner_id='', status_id=status, action_time=at, **kw))

    def test_create_payload_mail_and_no_duplicate(self):
        c = self.order(); ok, _ = self.app.ship_create(c, '450'); self.assertTrue(ok)
        o, p = self.fake.posts[0]['order'], self.fake.posts[0]['products'][0]
        self.assertEqual((o['id'], o['pick_money'], o['is_freeship'], o['value'], o['total_weight'], o['tags']), (c, 0, 1, 698000, .45, [10, 13]))
        self.assertAlmostEqual(p['weight'] * p['quantity'], .45)
        r = self.row(c); self.assertEqual((r['ship_label'], r['ship_fee'], pgah_admin.bucket(r)), ('S1.A1.1000', 36750, 'label'))
        self.assertFalse(self.app.ship_create(c)[0]); self.assertEqual(len(self.fake.posts), 1)
        time.sleep(.05); self.assertEqual([m[0] for m in self.mails], ['k@x.vn']); self.assertIn('S1.A1.1000', self.mails[0][1][1])
    def test_parallel_clicks_create_once(self):
        c = self.order(); self.fake.mode = 'slow'
        ts = [threading.Thread(target=self.app.ship_create, args=(c,)) for _ in range(6)]
        [t.start() for t in ts]; [t.join() for t in ts]; self.assertEqual(len(self.fake.posts), 1)
    def test_lost_answer_is_recovered_not_repeated(self):
        c = self.order(); self.fake.mode = 'lost'; self.assertFalse(self.app.ship_create(c)[0])
        self.assertEqual(pgah_admin.bucket(self.row(c)), 'trouble')
        self.assertIn('Chưa rõ', self.app.admin_orders_page({'tab': 'trouble', 'open': c}))
        self.fake.mode = 'ok'; self.assertTrue(self.app.ship_create(c)[0])
        self.assertEqual(len(self.fake.orders), 1); self.assertEqual(self.row(c)['ship_label'], 'S1.A1.1000')
    def test_lost_answer_recovered_by_webhook(self):
        c = self.order(); self.fake.mode = 'lost'; self.app.ship_create(c)
        self.app.handle_ghtk(SECRET, dict(label_id='S1.A1.1000', partner_id=c, status_id='3', action_time='2026-12-23T10:00:00+07:00'))
        r = self.row(c); self.assertEqual((r['ship_label'], r['fulfilment']), ('S1.A1.1000', 'shipped'))
    def test_refusal_returns_to_queue(self):
        c = self.order(); self.fake.mode = 'refuse'; ok, msg = self.app.ship_create(c)
        self.assertFalse(ok); self.assertIn('Sai địa chỉ', msg); self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship')
        self.fake.mode = 'ok'; self.assertTrue(self.app.ship_create(c)[0])
    def test_bad_token_and_unpaid(self):
        c = self.order(); self.app.cfg.ghtk_token = 'bad'; self.assertIn('mã kết nối', self.app.ship_create(c)[1])
        self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship'); self.app.cfg.ghtk_token = 'tok'
        for kw in (dict(status='pending'), dict(fulfilment='cancelled'), dict(fulfilment='done')):
            self.assertFalse(self.app.ship_create(self.order(**kw))[0])
        self.assertEqual(self.fake.posts, [])
    def test_webhook_flow_order_and_secret(self):
        c = self.order(); self.app.ship_create(c); L = 'S1.A1.1000'
        self.assertEqual(self.app.handle_ghtk('wrong', {'label_id': L, 'status_id': 5})[0], 401)
        self.hook(L, 4, '2026-12-23T09:00:00+07:00'); self.assertEqual(self.row(c)['fulfilment'], 'shipped')
        self.hook(L, 45); self.assertEqual(self.row(c)['ship_status'], 4)          # courier hint only
        self.hook(L, 10, '2026-12-23T09:30:00+07:00', reason_code='121'); self.assertEqual(pgah_admin.bucket(self.row(c)), 'moving')
        self.hook(L, 10, '2026-12-23T09:40:00+07:00', reason_code='125', reason='Sai địa chỉ'); self.assertEqual(pgah_admin.bucket(self.row(c)), 'trouble')
        self.hook(L, '5', '2026-12-23T09:50:00+07:00'); r = self.row(c); self.assertEqual((r['fulfilment'], r['done_at'][:10]), ('done', '2026-12-23'))
        self.hook(L, 4, '2026-12-23T09:10:00+07:00'); self.assertEqual(self.row(c)['fulfilment'], 'done')   # late arrival
        first = r['done_at']; self.hook(L, 6, '2026-12-23T09:55:00+07:00'); self.assertEqual(self.row(c)['done_at'], first)
        self.hook(L, 20, '2026-12-23T09:58:00+07:00'); r = self.row(c); self.assertEqual((r['fulfilment'], r['done_at']), ('shipped', None))
        self.assertEqual(self.hook('NOPE', 5)[0], 200)
    def test_manual_state_wins(self):
        c = self.order(); self.app.ship_create(c); self.app.set_fulfilment(c, 'returned'); self.hook('S1.A1.1000', 5)
        self.assertEqual(self.row(c)['fulfilment'], 'returned')
    def test_cancel_then_new_id(self):
        c = self.order(); self.app.ship_create(c); self.assertIn('Hủy vận đơn trước', self.app.admin_set_fulfilment(c, 'cancelled')[0])
        self.fake.can_cancel = False; self.assertFalse(self.app.ship_cancel(c)[0]); self.fake.can_cancel = True
        self.assertTrue(self.app.ship_cancel(c)[0]); self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship')
        self.hook('S1.A1.1000', -1); self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship')               # late report on the old label
        self.app.ship_create(c); self.assertEqual(self.fake.posts[-1]['order']['id'], c + '-2')
        self.hook('S1.A1.1001', 3); self.assertFalse(self.app.ship_cancel(c)[0])
    def test_poll_link_and_again(self):
        c = self.order(); t = dict(label_id='S9.X.777', customer_tel='0999999999', status='4', modified='2026-12-23 08:00:00', ship_money='30000')
        self.fake.tracking['S9.X.777'] = t; self.assertIn('khác', self.app.ship_link(c, 'S9.X.777')[1])
        t['customer_tel'] = '84912345678'; self.assertTrue(self.app.ship_link(c, ' S9.X.777 ')[0])
        self.assertFalse(self.app.ship_link(self.order(), 'S9.X.777')[0]); self.assertEqual(pgah_admin.bucket(self.row(c)), 'moving')
        t.update(status='21', modified='2026-12-23 08:30:00')
        with patch.object(pgah_admin.time, 'sleep'): self.assertEqual(self.app.ship_poll_once(), 1)
        self.assertEqual(pgah_admin.bucket(self.row(c)), 'trouble'); self.assertTrue(self.app.ship_again(c)[0]); self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship')
    def test_fee_refusal_has_no_confirm_button(self):
        c = self.order(); self.fake.fee_error = 'Kiểm tra tên tỉnh'; page = self.app.admin_orders_page({'open': c})
        self.assertIn('Kiểm tra tên tỉnh', page); self.assertNotIn('Xác nhận tạo vận đơn', page)
    def test_ward_without_type_is_completed(self):
        self.fake.wards = {'Phường Phú Mỹ'}
        kw = dict(phone='+84912345678', address='Cảng A, đường B,', province='TP. Hồ Chí Minh')
        for ward in ('Phú Mỹ', 'P. Phú Mỹ', 'p Phú Mỹ', 'Phú Mỹ,'):
            c = self.order(ward=ward, **kw); page = self.app.admin_orders_page({'open': c})
            self.assertIn('0912345678, Cảng A, đường B, ', page); self.assertIn('Xác nhận tạo vận đơn', page); self.assertIn('35.000đ', page)
            self.assertIn('Gửi GHTK: 0912345678', self.app.admin_ship_review([c])); n = len(self.fake.orders)
            ok, msg = self.app.ship_create(c); self.assertTrue(ok); self.assertIn('Phường Phú Mỹ', msg); o = self.fake.posts[-1]['order']
            self.assertEqual((o['ward'], o['tel'], o['address'], len(self.fake.orders)), ('Phường Phú Mỹ', '0912345678', 'Cảng A, đường B', n + 1))
            self.assertEqual(self.row(c)['ward'], ward)                                 # what the buyer typed is kept
    def test_ward_retry_stops(self):
        self.fake.wards = set(); c = self.order(ward='Phú Mỹ'); ok, msg = self.app.ship_create(c)
        self.assertFalse(ok); self.assertIn('Sai phường xã', msg); self.assertEqual(len(self.fake.posts), 4); self.assertEqual(pgah_admin.bucket(self.row(c)), 'ship')
        self.app.ship_create(self.order(ward='Xã Khác')); self.assertEqual(len(self.fake.posts), 5)      # a full name is not second-guessed
        self.fake.wards = {'Xã Mẫu'}; self.fake.mode = 'lost'; c = self.order(ward='Mẫu'); self.app.ship_create(c)
        self.assertEqual((len(self.fake.posts), pgah_admin.bucket(self.row(c))), (8, 'trouble')); self.fake.mode = 'ok'     # unclear answer: no more tries
        self.assertTrue(self.app.ship_create(c)[0]); self.assertEqual(len(self.fake.orders), 1)
    def test_good_address_is_left_alone(self):
        c = self.order(); self.assertNotIn('Đã tự sửa', self.app.admin_orders_page({'open': c})); self.assertEqual(len(self.fake.fees), 1)
        for a, b in (('+84 912 345 678', '0912345678'), ('840912345678', '0912345678'), ('0845646648', '0845646648'), ('02723888999', '02723888999')):
            self.assertEqual(pgah_ghtk.clean_order(dict(phone=a, address='', ward=None, province=''))['phone'], b)
        self.assertEqual(pgah_ghtk.ward_guesses('Xuân Lộc')[0], 'Phường Xuân Lộc')
    def test_link_does_not_rely_on_ghtk_phone(self):
        t = dict(label_id='S9.X.8', partner_id='', status='3', modified='2026-12-23 08:00:00', ship_money='31500', customer_tel='0900000030', customer_fullname='Người Khác', address='2 Đường C')
        self.fake.tracking['15000888'] = t; c = self.order(name='Hồ Mẫu'); link = lambda c, **k: self.app.ship_link(c, '15000888', **k)
        ok, msg = link(c); self.assertFalse(ok); self.assertIn('Người Khác, 2 Đường C', msg); self.assertIsNone(self.row(c)['ship_label'])
        t['customer_fullname'] = ' hồ  MẪU'; t['partner_id'] = 'PG99999999'; self.assertFalse(link(c)[0])      # another order of the same buyer
        t['partner_id'] = ''; self.assertTrue(link(c)[0]); r = self.row(c); self.assertEqual((r['ship_label'], pgah_admin.bucket(r)), ('S9.X.8', 'moving'))
        d = self.order(name='Hồ Mẫu'); self.assertFalse(link(d, force=True)[0])                               # already used
        t.update(label_id='S9.X.9', customer_fullname='Ai Đó', partner_id=d); self.assertTrue(link(d)[0])
        f = self.order(); t.update(label_id='S9.X.10', partner_id=''); self.assertFalse(link(f)[0]); self.assertTrue(link(f, force=True)[0])
        g = self.order(); t.update(label_id='S9.X.11'); self.assertIn('name="force"', self.app.admin_orders_page({'open': g}))
        self.assertNotIn('đã gắn', self.app.admin_ship_action('link', {'code': g, 'label': '15000888'}, {})[0])
        self.assertIn('đã gắn', self.app.admin_ship_action('link', {'code': g, 'label': '15000888', 'force': '1'}, {})[0])
    def test_pages_without_token(self):
        c = self.order(); self.app.cfg.ghtk_token = ''; page = self.app.admin_orders_page({'open': c})
        self.assertIn('Chưa nối GHTK', page); self.assertNotIn('Xác nhận tạo', page); self.assertIn('Khách &lt;b&gt;', page)
        self.assertIsNone(self.app.admin_ship_review([c])); self.app.admin_set_fulfilment(c, 'done'); self.assertEqual(self.row(c)['fulfilment'], 'done')
    def test_old_unpaid_leaves_queue(self):
        old = (datetime.now(shop.VN) - timedelta(days=5)).isoformat(timespec='seconds')
        self.assertEqual(pgah_admin.bucket(self.row(self.order(status='pending', created_at=old))), 'dropped')
        self.assertEqual(pgah_admin.bucket(self.row(self.order(status='pending'))), 'unpaid')
    def test_http(self):
        srv = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown); base = f'http://127.0.0.1:{srv.server_port}/api/shop'
        auth = {'Authorization': 'Basic ' + base64.b64encode(b'admin:pw').decode()}
        class Stay(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a): return None
        op = urllib.request.build_opener(Stay)
        def call(path, data=None, **h):
            try: r = op.open(urllib.request.Request(base + path, data=data, headers=h))
            except urllib.error.HTTPError as e: r = e
            return r.status, r.read(), r.headers
        a, b = self.order(), self.order()
        for p in ('/admin', '/admin/ship?code=' + a, '/admin/label/' + a): self.assertEqual(call(p)[0], 401)
        body = f'code={a}&weight_{a}=400&code={b}&weight_{b}=400'.encode()
        self.assertEqual(call('/admin/ship/create', body)[0], 401); self.assertEqual(call('/admin/ship/create', body, **auth)[0], 403)
        self.assertEqual(call('/admin/ship/create', body, Origin='https://evil.example', **auth)[0], 403); self.assertEqual(self.fake.posts, [])
        page = call(f'/admin/ship?code={a}&code={b}', **auth)[1].decode(); self.assertIn('70.000đ', page); self.assertIn('Xác nhận tạo 2 vận đơn', page)
        st, _, h = call('/admin/ship/create', body, Origin='https://pgautohealth.com', **auth); self.assertEqual(st, 303); self.assertIn('tab=label', h['Location'])
        self.assertEqual(len(self.fake.orders), 2); self.assertEqual(call('/admin/label/' + a, **auth)[1][:5], b'%PDF-')
        L = self.row(a)['ship_label']; at = '2026-12-23T01:00:00%2B07:00'
        self.assertEqual(call('/ghtk/webhook', b'x')[0], 401)
        self.assertEqual(call('/ghtk/webhook?hash=' + SECRET, f'label_id={L}&status_id=3&action_time={at}'.encode())[0], 200); self.assertEqual(self.row(a)['ship_status'], 3)
        m = '--Z\r\nContent-Disposition: form-data; name="label_id"\r\n\r\n%s\r\n--Z\r\nContent-Disposition: form-data; name="status_id"\r\n\r\n5\r\n--Z--\r\n' % L
        call('/ghtk/webhook?hash=' + SECRET, m.encode(), **{'Content-Type': 'multipart/form-data; boundary=Z'}); self.assertEqual(self.row(a)['fulfilment'], 'done')
        with self.assertLogs('pgah-shop', 'INFO') as logs: call('/ghtk/webhook?hash=' + SECRET, b'{}', **{'Content-Type': 'application/json'})
        self.assertNotIn(SECRET, ''.join(logs.output))


if __name__ == '__main__':
    unittest.main()
