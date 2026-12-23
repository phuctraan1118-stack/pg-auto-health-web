"""Unusual addresses wait for the owner's approval, by Telegram button or in the admin."""
import time, unittest
from unittest.mock import patch
import fake_telegram, pgah_admin, pgah_ghtk
import pgah_review as rv
import test_ghtk

GOOD = dict(phone='0912345678', address='12 Đường Lê Lợi', ward='Phường Phú Mỹ', province='TP. Hồ Chí Minh')


class ProblemTests(unittest.TestCase):
    def find(self, **kw): return rv.address_problems(pgah_ghtk.clean_order({**GOOD, **kw}))
    def test_normal_addresses_pass(self):
        for kw in ({}, dict(ward='P. Phú Mỹ'), dict(ward='x. Bến Lức', province='Tây Ninh'), dict(ward='phường 5'), dict(phone='+84 912 345 678'),
                   dict(phone='02723888999'), dict(address='12 Đường Hà Nội'), dict(address='45 Điện Biên Phủ'), dict(address='Ấp Bình Hòa'),
                   dict(address='7 Lê Lợi, Bình Dương'), dict(address='Số 3, TP Hồ Chí Minh'), dict(province='Thừa Thiên Huế'), dict(province='Tỉnh Đắk Lắk'),
                   dict(address='Hải quan cảng, KCN Phú Mỹ 1, đường Trần Hưng Đạo,, Phú Mỹ'), dict(province='Thành phố Đà Nẵng')):
            self.assertEqual(self.find(**kw), [], kw)
    def test_unusual_addresses(self):
        for kw, word in ((dict(ward='Phú Mỹ'), 'thiếu chữ'), (dict(ward=''), 'Chưa có'), (dict(ward='Phường'), 'thiếu chữ'), (dict(address='A 1'), 'quá ngắn'),
                         (dict(address='gần nhà thờ lớn'), 'không có số nhà'), (dict(address='12 Lê Lợi, Hà Nội'), 'nhắc tới Hà Nội'),
                         (dict(address='12 Lê Lợi, tỉnh Long An'), 'nhắc tới Tây Ninh'), (dict(address='12 Lê Lợi tp Đà Nẵng'), 'nhắc tới Đà Nẵng'),
                         (dict(province='Paris'), 'Không nhận ra'), (dict(phone='12345'), 'Số điện thoại'), (dict(phone='0112345678'), 'Số điện thoại')):
            out = self.find(**kw); self.assertEqual(len(out), 1, (kw, out)); self.assertIn(word, out[0])
    def test_ward_names(self):
        self.assertEqual(rv.full_ward('Phú Mỹ', 'TP. Hồ Chí Minh'), 'Phường Phú Mỹ'); self.assertEqual(rv.full_ward('ben luc', 'Tây Ninh'), 'Xã Bến Lức')
        self.assertEqual(rv.full_ward('Bến Lức', 'Long An'), 'Xã Bến Lức'); self.assertIsNone(rv.full_ward('Không Có', 'Tây Ninh')); self.assertIsNone(rv.full_ward('Phú Mỹ', 'Paris'))


class ReviewTests(test_ghtk.GhtkTests):
    def setUp(self):
        super().setUp(); self.srv, self.tg = fake_telegram.start(); c = self.app.cfg
        c.tg_endpoint, c.tg_token, c.tg_chat = f'http://127.0.0.1:{self.srv.server_port}', fake_telegram.TOKEN, '42'
    def tearDown(self): self.srv.shutdown(); self.srv.server_close(); super().tearDown()
    def bad(self, **kw): return self.order(**{**GOOD, 'ward': 'Phú Mỹ', 'paid_at': pgah_admin.now_iso(), 'name': 'Khách Bí Mật', **kw})
    def tap(self, data, chat=42, who=42, id=1):
        self.tg['updates'] = [{'update_id': id, 'callback_query': {'id': 'q', 'from': {'id': who}, 'data': data, 'message': {'message_id': 9, 'chat': {'id': chat}}}}]
        return self.app.review_poll(0, 0)
    def button(self, i=0, m=0): return self.tg['sent'][m]['reply_markup']['inline_keyboard'][i][0]

    def test_message_then_tap_unlocks_but_does_not_ship(self):
        c = self.bad(address='12 Lê Lợi, gọi 0912 345 678 gặp khách bí mật'); page = self.app.admin_orders_page({'open': c})
        self.assertNotIn('Xác nhận tạo vận đơn', page); self.assertIn('Duyệt, ghi là Phường Phú Mỹ', page); self.assertIn('Địa chỉ cần duyệt trước', page)
        self.assertIn('cần duyệt trước', self.app.admin_ship_review([c])); self.assertIn('cần duyệt', self.app.ship_create(c)[1]); self.assertEqual(self.fake.posts, [])
        self.app.review_once(); self.app.review_once(); self.assertEqual(len(self.tg['sent']), 1); text = self.tg['sent'][0]['text']
        for want in (c, '12 Lê Lợi', 'Phú Mỹ, TP. Hồ Chí Minh', 'thiếu chữ', '[ẩn số]', '[ẩn tên]'): self.assertIn(want, text)
        for secret in ('0912', 'Bí Mật', 'bí mật', 'k@x.vn'): self.assertNotIn(secret, str(self.tg['sent']))
        self.assertLessEqual(len(self.button()['callback_data'].encode()), 64); self.assertIn('?open=' + c, self.button(2)['url'])
        self.assertEqual(self.tap(self.button()['callback_data']), 2); self.assertEqual(self.tg['calls'][-2:], ['answerCallbackQuery', 'editMessageText'])
        self.assertEqual(self.fake.posts, []); self.assertEqual(self.row(c)['ward'], 'Phường Phú Mỹ')
        self.assertIn('Xác nhận tạo vận đơn', self.app.admin_orders_page({'open': c})); self.tap(self.button()['callback_data'])
        self.app.review_once(); self.assertEqual(self.tg['calls'].count('sendMessage'), 1)
        self.assertTrue(self.app.ship_create(c)[0]); self.assertEqual(self.fake.posts[0]['order']['ward'], 'Phường Phú Mỹ')
        self.tap(self.button()['callback_data']); self.assertIn('không còn chờ', self.tg['sent'][-1]['text'])
    def test_only_the_linked_account(self):
        c = self.bad(); self.app.review_once(); d = self.button()['callback_data']
        for kw in (dict(chat=43, who=43), dict(who=43), dict(chat=43)):
            self.tap(d, **kw); self.assertIn('Không có quyền', self.tg['sent'][-1]['text']); self.assertTrue(self.app.address_review(self.row(c))['locked'])
        for bad in ('', 'x', d[:-1] + '9', d.replace(c, 'PG99999999')): self.tap(bad); self.assertTrue(self.app.address_review(self.row(c))['locked'])
    def test_edit_cancels_approval_and_old_button(self):
        c = self.bad(); self.app.review_once(); old = self.button()['callback_data']
        form = dict(name='Khách', phone='0912345678', address='99 Lê Lợi', ward='Phú Mỹ', province='TP. Hồ Chí Minh'); self.assertTrue(self.app.edit_address(c, form)[0])
        self.tap(old); self.assertIn('đã được sửa', self.tg['sent'][-1]['text']); self.assertTrue(self.app.address_review(self.row(c))['locked'])
        self.app.review_once(); self.assertEqual(self.tg['calls'].count('sendMessage'), 2); self.tap(self.button(1, -1)['callback_data']); self.assertFalse(self.app.address_review(self.row(c))['locked'])
        self.assertEqual(self.row(c)['ward'], 'Phú Mỹ'); self.app.edit_address(c, {**form, 'address': '100 Lê Lợi'}); self.assertTrue(self.app.address_review(self.row(c))['locked'])
        self.app.edit_address(c, {**form, 'ward': 'Phường Phú Mỹ'}); self.assertTrue(self.app.ship_create(c)[0])
    def test_admin_button(self):
        c = self.bad(ward='Không Có'); v = self.app.address_review(self.row(c)); self.assertEqual(len(v['choices']), 1)
        self.assertIn('không hợp lệ', self.app.admin_ship_action('approve', {'code': c, 'mark': v['mark'], 'choice': '5'}, {})[0])
        self.assertIn('Giờ tạo', self.app.admin_ship_action('approve', {'code': c, 'mark': v['mark'], 'choice': '0'}, {})[0]); self.assertTrue(self.app.ship_create(c)[0])
    def test_refusal_and_missing_fee_are_reported(self):
        c = self.bad(ward='Phường Phú Mỹ'); self.app.review_once(); self.assertEqual(self.tg['sent'], []); self.fake.mode = 'refuse'
        for n in (1, 2):
            self.app.ship_create(c); self.app.review_once(); self.assertEqual(self.tg['calls'].count('sendMessage'), n)
            self.assertIn('GHTK từ chối: Sai địa chỉ', self.tg['sent'][-1]['text']); self.tap(self.button(0, -1)['callback_data'])
        self.fake.fee_error = 'Sai tỉnh'; d = self.bad(ward='Phường Phú Mỹ', address='13 Lê Lợi'); n = len(self.tg['sent']); self.app.review_once(); self.app.review_once()
        new = [s for s in self.tg['sent'][n:] if d in s['text']]; self.assertEqual(len(new), 1); self.assertIn('không báo được phí: Sai tỉnh', new[0]['text']); self.assertNotIn('callback_data', str(new))
    def test_unclear_shipment_can_still_be_checked(self):
        c = self.order(); self.fake.mode = 'lost'; self.app.ship_create(c); self.fake.mode = 'ok'
        with self.app.store.connect() as db: db.execute("UPDATE orders SET ward='B' WHERE code=?", (c,))
        self.assertTrue(self.app.ship_create(c)[0]); self.assertEqual(len(self.fake.orders), 1)
    def test_unpaid_old_and_failed_sending(self):
        self.bad(status='pending'); self.bad(paid_at='2026-12-01T10:00:00+07:00', updated_at='2026-12-01T10:00:00+07:00'); self.app.review_once(); self.assertEqual(self.tg['sent'], [])
        self.bad(); self.tg['fail'] = 500; now = time.time(); self.app.review_once(); self.tg['fail'] = 0; self.app.review_once(); self.assertEqual(self.tg['sent'], [])
        with patch.object(rv.time, 'time', return_value=now + 61): self.app.review_once()
        self.app.review_once(); self.assertEqual(len(self.tg['sent']), 1)
    def test_running_threads(self):
        c = self.bad(); polls = []; real = self.app.review_poll
        self.app.review_poll = lambda o: (time.sleep(.02), polls.append(o), real(o, 0))[2]
        self.app.start_telegram(); self.app.start_review(); end = time.time() + 5
        while 'sendMessage' not in self.tg['calls'] and time.time() < end: time.sleep(.02)
        d = next(s for s in self.tg['sent'] if 'cần duyệt' in s['text'])['reply_markup']['inline_keyboard'][0][0]['callback_data']
        self.tg['updates'] = [{'update_id': 7, 'callback_query': {'id': 'q', 'from': {'id': 42}, 'data': d, 'message': {'message_id': 9, 'chat': {'id': 42}}}}]
        while (self.app.address_review(self.row(c))['locked'] or 8 not in polls) and time.time() < end: time.sleep(.02)
        self.assertFalse(self.app.address_review(self.row(c))['locked']); self.assertIn(8, polls); self.app.review_poll = lambda o: time.sleep(9)


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_')]:      # those already run in test_ghtk.py
    setattr(ReviewTests, name, None)

if __name__ == '__main__':
    unittest.main()
