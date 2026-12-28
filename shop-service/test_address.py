"""Present and former ward names: the search, what a typed name can mean, and what GHTK gets."""
import json, threading, time, unittest, urllib.request
import pgah_address as pa
import pgah_shop, pgah_wards
import test_ghtk
from test_mail import ORDER

HCM, DN = 'TP. Hồ Chí Minh', 'Đà Nẵng'


class NameTests(unittest.TestCase):
    def top(self, text): h = pa.search(text)[0]; return h.ward, h.province
    def names(self, *a, **kw): return [h.ward for h in pa.resolve(*a, **kw)]
    def test_data(self):
        self.assertEqual((len(pgah_wards.PLACES), sum(map(len, pgah_wards.WARDS.values()))), (34, 3321))
        for ward in ('Phường Long Thành', 'Xã Bến Lức', 'Đặc khu Phú Quốc'): self.assertTrue(any(ward in w for w in pgah_wards.WARDS.values()), ward)
    def test_search(self):
        for text, want in (('tam xuan 2', ('Xã Tam Xuân', DN)), ('Tam Xuân II', ('Xã Tam Xuân', DN)), ('q3 p5', ('Phường Bàn Cờ', 'Hồ Chí Minh')), ('p5 q3', ('Phường Bàn Cờ', 'Hồ Chí Minh')),
                           ('q1 ben nghe', ('Phường Sài Gòn', 'Hồ Chí Minh')), ('tân thạnh đông củ chi', ('Xã Phú Hòa Đông', 'Hồ Chí Minh')), ('hai chau', ('Phường Hải Châu', DN)), ('ben luc tay ninh', ('Xã Bến Lức', 'Tây Ninh'))):
            self.assertEqual(self.top(text), want, text)
        self.assertIn('Tam Xuân II', pa.search('tam xuan 2')[0].was)
        for junk in ('', ' ', 'x', 'zzkhongco', '%', "' OR 1=1", '<b>', '🙂', 'phường', 'q'): self.assertLessEqual(len(pa.search(junk)), 8, junk)
        t = time.time(); [pa.search('xã ' * 40), pa.search('a b c ' * 20), pa.search('phường 1 ' * 13)]; self.assertLess(time.time() - t, 2)
    def test_one_new_name_changes_by_itself(self):
        self.assertEqual(self.names('xã Tam Xuân II', DN), ['Xã Tam Xuân']); self.assertEqual(self.names('Tam Xuân 2', 'Quảng Nam'), ['Xã Tam Xuân']); self.assertEqual(self.names('Hải Châu', DN), ['Phường Hải Châu'])
        self.assertEqual(self.names('Phường 5', HCM, 'Quận 3'), ['Phường Bàn Cờ']); self.assertEqual(self.names('ben luc', 'Long An'), ['Xã Bến Lức'])
    def test_several_or_none_are_asked(self):
        self.assertEqual(self.names('Phường Bùi Hữu Nghĩa', 'Cần Thơ'), ['Phường Bình Thủy', 'Phường Cái Khế']); self.assertEqual(len(self.names('Phú Mỹ', HCM)), 4); self.assertGreater(len(self.names('Phường 5', HCM)), 5)
        self.assertEqual(self.names('Phường Phú Mỹ', HCM, picked=True), ['Phường Phú Mỹ'])
        for a in (('Không Có', DN), ('Hải Châu', 'Paris'), ('', DN), ('Xã Hải Châu X', DN)): self.assertEqual(self.names(*a), [], a)
    def test_type_changed_in_2026(self):
        self.assertEqual(pa.earlier_type('Phường Long Thành', 'Đồng Nai'), 'Xã Long Thành'); self.assertFalse(pa.earlier_type('Phường Hải Châu', DN))


class OrderTests(test_ghtk.GhtkTests):
    def test_old_name_reaches_ghtk_as_the_new_one(self):
        c = self.order(address='Thôn 2', ward='Xã Tam Xuân II', province=DN); self.assertIn('Khách ghi tên cũ Xã Tam Xuân II', self.app.admin_orders_page({'open': c}))
        self.assertTrue(self.app.ship_create(c)[0]); o = self.fake.posts[-1]['order']; self.assertEqual((o['ward'], o['province']), ('Xã Tam Xuân', DN)); self.assertEqual(self.row(c)['ward'], 'Xã Tam Xuân II')
    def test_earlier_type_is_tried_once(self):
        c = self.order(ward='Phường Long Thành', province='Đồng Nai'); self.fake.wards = {'Xã Long Thành'}
        self.assertTrue(self.app.ship_create(c)[0]); self.assertEqual([p['order']['ward'] for p in self.fake.posts], ['Phường Long Thành', 'Xã Long Thành']); self.assertEqual(len(self.fake.orders), 1)
        d = self.order(ward='Phường Hải Châu', province=DN); n = len(self.fake.posts); self.assertFalse(self.app.ship_create(d)[0]); self.assertEqual(len(self.fake.posts), n + 1)
    def test_split_name_is_chosen(self):
        c = self.order(address='61 Cách Mạng Tháng Tám', ward='Phường Bùi Hữu Nghĩa', province='Cần Thơ'); self.assertFalse(self.app.ship_create(c)[0]); self.assertEqual(self.fake.posts, [])
        v = self.app.address_review(self.row(c)); ok, msg = self.app.address_approve(c, v['mark'], '1'); self.assertTrue(ok); self.assertIn('đã chọn Phường Cái Khế', msg)
        self.assertTrue(self.app.ship_create(c)[0]); self.assertEqual(self.fake.posts[-1]['order']['ward'], 'Phường Cái Khế')
    def test_edit_from_the_picker(self):
        c = self.order(ward='Phú Mỹ', province=HCM); f = dict(name='Khách', phone='0912345678', address='1 Đường A', ward='Phường Phú Mỹ', province='Hồ Chí Minh', ward_picked='1')
        self.assertTrue(self.app.edit_address(c, f)[0])
        r = self.row(c); self.assertEqual((r['ward'], r['ward_picked']), ('Phường Phú Mỹ', 1)); self.assertFalse(self.app.address_review(r)['locked'])
        page = self.app.admin_orders_page({'open': self.order(ward='"><script>x', province='<i>')}); self.assertNotIn('<script>x', page); self.assertNotIn('<i>"', page)
    def test_public_search(self):
        srv = pgah_shop.ThreadingHTTPServer(('127.0.0.1', 0), pgah_shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start(); self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        r = urllib.request.urlopen(f'http://127.0.0.1:{srv.server_port}/api/shop/wards?q=tam%20xuan%202', timeout=10); self.assertIn('max-age', r.headers['Cache-Control'])
        self.assertEqual(json.load(r)[0]['ward'], 'Xã Tam Xuân')
        for q in ('', '?q=', '?q=' + 'a' * 5000, '?q=%00%ff'): self.assertIsInstance(json.load(urllib.request.urlopen(f'http://127.0.0.1:{srv.server_port}/api/shop/wards{q}', timeout=10)), list)
    def test_web_order_keeps_the_pick(self):
        for more, want in (({'ward_picked': '1'}, 1), ({}, 0), ({'ward_picked': 'x'}, 0)):
            st, res = self.app.create_order({**ORDER, 'email': 'k@x.vn', **more}, str(want)); self.assertEqual(st, 201); self.assertEqual(self.row(res['code'])['ward_picked'], want)
    def test_payment_ways(self):
        self.order(); self.order(method='momo'); self.order(status='pending'); page = self.app.admin_home_page()
        for want in ('Chuyển khoản</span><b>1 đơn', 'MoMo</span><b>1 đơn', 'COD</span><b>0 đơn', 'TikTok Shop</span><b>0 đơn', 'Shopee</span><b>0 đơn', '1 đơn chờ khách chuyển'): self.assertIn(want, page)
        only = self.app.admin_orders_page({'pay': 'momo'}); self.assertEqual(only.count('<td class="hs code">PG'), 1)


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_') and n not in vars(OrderTests)]: setattr(OrderTests, name, None)
if __name__ == '__main__': unittest.main()
