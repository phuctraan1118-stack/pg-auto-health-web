"""Start page, search, connections, and the small JSON answers for the admin page."""
import json, unittest, urllib.error, urllib.parse, urllib.request
from http.server import ThreadingHTTPServer
import threading
import re
import pgah_ghtk
import pgah_shop as shop
import test_ghtk
from pgah_admin import now_iso

WHO = dict(name='Lê Thị Mẫu', address='12 Lê Lợi', ward='Phường Hải Châu', province='Đà Nẵng')


class Quiet(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a): return None


class HomeTests(test_ghtk.GhtkTests):
    def web(self):
        srv = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        cookie = self.app._open_session(True, 'x').split(';')[0]

        def call(path, form=None, origin='https://pgautohealth.com', signed=True):
            h = {'Cookie': cookie} if signed else {}
            if form is not None: h['Origin'] = origin
            r = urllib.request.Request(f'http://127.0.0.1:{srv.server_port}/api/shop/admin{path}', urllib.parse.urlencode(form).encode() if form is not None else None, h)
            try: r = urllib.request.build_opener(Quiet).open(r, timeout=20)
            except urllib.error.HTTPError as err: r = err
            return r.status, r.read(), r.headers
        return call

    def test_purchase_price_post(self):
        call = self.web(); form = {'cost': '180000', 'since': '2026-01-01', 'range': 'month'}
        self.assertEqual(call('/sales/cost', form, origin='https://evil.example')[0], 403); call('/sales/cost', form, signed=False); self.assertEqual(self.app.unit_costs(), [])
        st, _, h = call('/sales/cost', form); self.assertEqual(st, 303); self.assertIn('/admin/sales?range=month&msg=', h['Location']); self.assertEqual(self.app.unit_costs(), [['2026-01-01', 180000]])
        self.assertIn('Đã lưu giá nhập 180.000đ', call('/sales?' + h['Location'].split('?')[1])[1].decode())
    def test_empty(self):
        page = self.app.admin_home_page()
        self.assertIn('Đã xong việc hôm nay', page); self.assertIn('Không còn việc nào chờ', page); self.assertIn('Chưa đếm', page)

    def test_every_job_has_its_button(self):
        a, b = self.order(**WHO), self.order(**WHO)
        locked = self.order(name='Khách <i>', address='thôn 3', ward='Phú Mỹ', province='TP. Hồ Chí Minh')
        late = self.order(**WHO, fulfilment='shipped', ship_label='S1.9', ship_status=10, ship_status_at=now_iso(), ship_reason='Khách hẹn mai', ship_reason_code=sorted(pgah_ghtk.ACTION_REASONS)[0])
        with self.app.store.connect() as db:
            db.execute("INSERT INTO kols(created_at,name,phone,email,status,source,token) VALUES(?,'Kênh Xe','0987654321','b@example.com','pending','web','t1')", (now_iso(),))
        page = self.app.admin_home_page()
        self.assertIn('3 đơn chờ gửi hàng', page); self.assertIn(f'name="code" value="{a}"><input type="hidden" name="code" value="{b}">', page); self.assertIn('Gửi cả 2 đơn', page)
        self.assertIn('Có 4 nơi tên “Phú Mỹ”', page); self.assertIn('Tân Mỹ (Quận 7 cũ)', page); self.assertIn(locked, page); self.assertNotIn('Khách <i>', page)
        self.assertIn('KOL đăng ký mới', page); self.assertIn('href="tel:', page); self.assertIn('Đã xử lý', page)
        self.assertIn('Khách hẹn mai', page); self.assertIn('Chuyển khoản</span><b>4 đơn', page); self.assertIn('0 đơn chờ khách chuyển', page)
        call = self.web()
        st, _, h = call('/ship/seen', {'code': late, 'back': 'home'})
        self.assertEqual(st, 303); self.assertIn('/admin?msg=', h['Location'])
        self.assertNotIn('Khách hẹn mai', self.app.admin_home_page())
        with self.app.store.connect() as db:         # GHTK reports the delay again: back on the list
            db.execute('UPDATE orders SET ship_status_at=? WHERE code=?', ('2030-01-01T00:00:00+07:00', late))
        self.assertIn('Khách hẹn mai', self.app.admin_home_page())

    def test_approving_from_home_does_not_ship(self):
        c = self.order(name='A', address='thôn 3', ward='Phú Mỹ', province='TP. Hồ Chí Minh')
        r, v = self.app.work()['locked'][0]
        st, _, h = self.web()('/ship/approve', {'code': c, 'mark': v['mark'], 'choice': '0', 'back': 'home'})
        self.assertEqual(st, 303); self.assertIn('/admin?msg=', h['Location'])
        w = self.app.work(); self.assertEqual([len(w['locked']), len(w['ship'])], [0, 1]); self.assertFalse(self.app.order_row(c)['ship_label'])

    def test_sign_in_and_origin(self):
        call = self.web()
        for path in ('', '/search?q=a', '/settings', '/fees?code=PG1'): self.assertEqual(call(path, signed=False)[0], 303, path)
        for path in ('/parse', '/quote'):
            self.assertEqual(call(path, {'text': 'a'}, signed=False)[0], 303); self.assertEqual(call(path, {'text': 'a'}, origin='https://evil.example')[0], 403)
        for path in ('', '/search?q=a', '/settings', '/new', '?tab=todo'): self.assertEqual(call(path)[0], 200, path)

    def test_font(self):
        call = self.web(); st, body, h = call('/font/vi-400.woff2', signed=False)
        self.assertEqual((st, body[:4], h['Content-Type']), (200, b'wOF2', 'font/woff2')); self.assertIn('immutable', h['Cache-Control'])
        for bad in ('../pgah_shop.py', '%2e%2e/pgah_shop.py', 'OFL.txt', ''): self.assertNotEqual(call('/font/' + bad, signed=False)[0], 200, bad)
        self.assertEqual(call('')[2]['Cache-Control'], 'no-store')

    def test_search(self):
        a = self.order(**WHO, phone='0912345678'); self.order(**{**WHO, 'name': 'Trần <b>', 'phone': '0987000111'})
        for q in ('le thi mau', '0912345678', a.lower()):
            part = self.app.admin_search(q, True); self.assertIn(a, part); self.assertNotIn('Trần', part); self.assertNotIn('<html', part)
        self.assertNotIn('<b>', self.app.admin_search('tran', True).replace('<b>Trần', '')); self.assertIn('Không tìm thấy', self.app.admin_search('zzzz', True))
        self.assertNotIn('<script>x', self.app.admin_search('<script>x')); self.app.admin_search('')

    def test_fees_and_quote(self):
        a = self.order(**WHO); call = self.web()
        fees = json.loads(call(f'/fees?code={a}&code=PG00000000&code=x')[1]); self.assertGreater(fees[a], 0); self.assertEqual(fees['PG00000000'], 0); self.assertNotIn('x', fees)
        q = json.loads(call('/quote', {**WHO, 'phone': '0912345678', 'qty': '1', 'pay': 'cod'})[1]); self.assertGreater(q['fee'], 0)
        self.assertIn('why', json.loads(call('/quote', {'name': 'A'})[1]))
        d = json.loads(call('/parse', {'text': 'Lê Thị Mẫu 0912345678 12 Lê Lợi, phường Hải Châu, Đà Nẵng 2 bộ'})[1]); self.assertEqual((d['phone'], str(d['qty'])), ('0912345678', '2'))
        with self.app.store.connect() as db: self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0], 1)

    def test_save_and_send(self):
        call = self.web(); code = lambda: re.search(r'name="code" value="(PG\w+)"', call('/new')[1].decode())[1]
        f = {**WHO, 'phone': '0912345678', 'email': '', 'qty': '1', 'pay': 'cod', 'code': code(), 'mail': ''}
        st, body, h = call('/new', f); self.assertEqual(st, 303, body[:300]); self.assertEqual(len(self.app.work()['ship']), 1)
        st, body, h = call('/new', {**f, 'phone': '0912345679', 'code': code(), 'send': '1'}); self.assertEqual(st, 303)
        with self.app.store.connect() as db: labels = [r[0] for r in db.execute('SELECT ship_label FROM orders ORDER BY phone')]
        self.assertIsNone(labels[0]); self.assertTrue(labels[1])

    def test_links_page(self):
        page = self.app.admin_links_page()
        for text in ('SePay', 'Giao Hàng Tiết Kiệm', 'Telegram', 'TikTok Shop', '/api/zalo/admin'): self.assertIn(text, page)


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_') and n not in vars(HomeTests)]: setattr(HomeTests, name, None)
if __name__ == '__main__': unittest.main()
