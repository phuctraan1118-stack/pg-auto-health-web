"""Orders typed in by the owner, and cash on delivery from entry to revenue."""
import time, unittest
import pgah_email, pgah_sales, pgah_telegram
import pgah_shop as shop
import test_ghtk

FORM = dict(code='PG55555555', name='Khách <b>COD', phone='0912 345 678', email='k@x.vn', address='12 Lê Lợi', ward='Phường Hải Châu',
            province='Đà Nẵng', qty='1', pay='cod', mail='1', label='', note='')
TRACK = dict(label_id='S1.A1.77', partner_id='', status='2', customer_fullname='khách <b>cod', customer_tel='0900000000', ship_money='31500', pick_money='349000')


class ManualTests(test_ghtk.GhtkTests):
    def save(self, **kw): return self.app.manual_order({**FORM, **kw})
    def page(self, code): return self.app.admin_orders_page({'open': code, 'q': code})
    def revenue(self): return sum(r['amount'] for r, _, _ in self.app._sales(shop.datetime.now(shop.VN).date() - shop.timedelta(days=60), shop.datetime.now(shop.VN).date()) if r['fulfilment'] not in pgah_sales.VOID)
    def mail(self, i=-1): time.sleep(.1); return self.mails[i][1]

    def test_cod_with_existing_shipment(self):
        self.fake.tracking['1390'+'000001'] = {**TRACK, 'label_id': '1390000001'}
        code, msg = self.save(label=' 1390000001 '); r = self.row(code); self.assertEqual(code, 'PG55555555')
        self.assertEqual((r['status'], r['method'], r['amount'], r['ship_label'], r['ship_fee'], r['ship_cod'], r['paid_at'], r['fulfilment']), ('cod', 'cod', 349000, '1390000001', 31500, 349000, None, 'new'))
        self.assertEqual((self.fake.posts, shop.pgah_admin.bucket(r)), ([], 'label')); self.assertIn('Đã gửi mail', msg)
        time.sleep(.1); self.assertEqual([m[0] for m in self.mails], ['k@x.vn'])                       # one mail, and it holds the code
        for part in self.mail()[1:]:
            for want in ('1390000001', '349.000đ', 'hanh toán khi nhận hàng'): self.assertIn(want, part)
            for bad in ('ĐÃ THANH TOÁN', 'đã nhận thanh toán', 'đã nhận đủ', 'Mã giao dịch', 'mã giao dịch'): self.assertNotIn(bad, part)
        self.assertNotIn('<b>COD', self.mail()[2]); page = self.page(code)
        for want in ('COD chưa thu', 'Đã thu tiền COD', 'Thu hộ', 'Đã gửi'): self.assertIn(want, page)
        self.assertEqual(self.revenue(), 0); self.assertIn('Chưa tính 1 đơn COD', self.app.admin_sales_page({}))
        self.app._mail_shipped(code); time.sleep(.1); self.assertEqual(len(self.mails), 1)
    def test_money_follows_the_delivery(self):
        now = shop.now_iso(); code, _ = self.save(); self.assertTrue(self.app.ship_create(code)[0]); L = self.row(code)['ship_label']
        o = self.fake.posts[0]['order']; self.assertEqual((o['pick_money'], o['is_freeship'], o['value']), (349000, 1, 349000))
        self.assertIn('Bạn trả 349.000đ khi nhận hàng', self.mail()[2]); self.assertIn('Bạn trả 349.000đ khi nhận hàng', self.mail()[1])
        self.hook(L, 4, now); self.assertEqual((self.row(code)['status'], self.revenue()), ('cod', 0))
        self.hook(L, 5, now); r = self.row(code); self.assertEqual((r['status'], r['paid_at'], self.revenue()), ('paid', now, 349000)); self.assertIn('COD đã thu', self.page(code))
        self.hook(L, 6, now); self.assertEqual(self.revenue(), 349000)
        self.hook(L, 9, now); r = self.row(code); self.assertEqual((r['status'], r['paid_at'], self.revenue()), ('cod', None, 0))          # taken back
        self.hook(L, 5, now); self.assertEqual(self.revenue(), 349000); self.app.notify_paid(code); self.app.mail_once(); time.sleep(.1)
        self.assertNotIn('ĐÃ THANH TOÁN', ''.join(m[1][2] for m in self.mails))
        self.assertIn('Đơn COD đã giao', pgah_telegram.order_text(self.row(code)))
    def test_returned_cod(self):
        code, _ = self.save(); self.app.ship_create(code); L = self.row(code)['ship_label']; self.hook(L, 21, shop.now_iso()); self.assertEqual(shop.pgah_admin.bucket(self.row(code)), 'trouble')
        self.app.set_fulfilment(code, 'returned'); self.assertEqual((self.row(code)['status'], self.revenue()), ('cod', 0)); self.assertIn('−36.750đ', self.app.admin_sales_page({}).replace('-', '−'))
        self.assertTrue(self.app.sales_xlsx({'range': 'month'})[1])
    def test_status_by_hand(self):
        code, _ = self.save(); self.app.set_fulfilment(code, 'done'); self.assertEqual(self.row(code)['status'], 'paid'); self.app.set_fulfilment(code, 'new'); self.assertEqual(self.row(code)['status'], 'cod')
        self.app.set_fulfilment(code, 'done'); self.app.set_fulfilment(code, 'returned'); self.assertEqual((self.row(code)['status'], self.revenue()), ('paid', 0))
        web = self.order(); self.app.set_fulfilment(web, 'done'); self.app.set_fulfilment(web, 'new'); self.assertEqual(self.row(web)['status'], 'paid')      # a prepaid order never loses its payment
    def test_transfer_before_delivery(self):
        code, _ = self.save(); self.app.ship_create(code); self.app.handle_sepay('Apikey k', dict(id=1, transferType='in', transferAmount=349000, content=code)); time.sleep(.2)
        r = self.row(code); self.assertEqual((r['status'], r['method']), ('paid', 'bank')); self.assertIn('không trả hai lần', self.page(code)); self.assertIn('ĐÃ THANH TOÁN', ''.join(m[1][2] for m in self.mails))
        self.hook(r['ship_label'], 9, shop.now_iso()); self.assertEqual(self.row(code)['status'], 'paid')
        self.app.ship_cancel(code); d, _ = self.save(code='PG66666666'); self.app.handle_sepay('Apikey k', dict(id=2, transferType='in', transferAmount=349000, content=d)); self.app.ship_create(d)
        self.assertEqual(self.fake.posts[-1]['order']['pick_money'], 0)
    def test_shipment_must_match(self):
        self.fake.tracking.update(a12345={**TRACK, 'label_id': 'a12345', 'customer_fullname': 'Người khác'}, b12345={**TRACK, 'label_id': 'b12345', 'pick_money': 0}, c12345={**TRACK, 'label_id': 'c12345', 'pick_money': None})
        for label, want in (('a12345', 'không khớp'), ('b12345', 'thu hộ 0đ'), ('zz9999', 'không thấy'), ('<', 'chưa đúng')):
            code, err = self.save(label=label); self.assertIsNone(code); self.assertIn(want, err['label'])
        self.assertIsNone(self.row('PG55555555')); self.assertEqual(self.mails, [])
        self.assertTrue(self.save(label='c12345')[0]); self.assertEqual(self.row('PG55555555')['ship_cod'], 349000)
        code, err = self.save(code='PG66666666', label='c12345'); self.assertIn('PG55555555', err['label'])
        self.assertTrue(self.save(code='PG77777777', label='a12345', force='1')[0])
    def test_saved_once(self):
        self.save(); code, msg = self.save(name='Khác'); self.assertIn('trước đó', msg); self.assertEqual(self.row(code)['name'], 'Khách <b>COD'); time.sleep(.1); self.assertEqual(len(self.mails), 1)
    def test_checks(self):
        for bad in (dict(name='x'), dict(phone='123'), dict(email='x@y'), dict(address='1'), dict(ward=''), dict(province=''), dict(qty='0'), dict(qty='51'), dict(qty='a'), dict(code='X')):
            code, err = self.save(**bad); self.assertIsNone(code); self.assertIn(next(iter(bad)), err)
        page = self.app.admin_manual_page({**FORM, 'phone': '1"><i>'}, {'phone': 'sai'}); self.assertIn('Khách &lt;b&gt;COD', page); self.assertNotIn('"><i>', page); self.assertIn('name="province" value="Đà Nẵng"', page)
        self.assertEqual(self.save(qty='7')[0], 'PG55555555'); self.assertEqual(self.row('PG55555555')['amount'], 2443000)
    def test_without_mail(self):
        a, _ = self.save(mail=''); b, _ = self.save(code='PG66666666', email='', mail='1'); c, _ = self.save(code='PG77777777', mail='', pay='bank'); self.app.start_mail(); time.sleep(.3); self.assertEqual(self.mails, [])
        self.assertIn('Chưa gửi', self.page(a)); self.assertIn('không để lại email', self.page(b)); self.assertEqual((self.row(c)['status'], self.revenue()), ('paid', 349000))
        self.assertIn('đã gửi', self.app.admin_ship_action('mail', {'code': a, 'kind': 'paid', 'email': 'k@x.vn'}, {})[0]); self.assertIn('KHI NHẬN HÀNG', self.mail()[2])
    def test_address_review_and_bulk(self):
        code, _ = self.save(ward='Bùi Hữu Nghĩa', province='Cần Thơ'); self.assertIn('cần xem lại', self.app.ship_create(code)[1]); v = self.app.address_review(self.row(code)); self.assertEqual(len(v['choices']), 2)
        self.assertTrue(self.app.address_approve(code, v['mark'], '0')[0]); self.assertIn('thu hộ 349.000đ', self.app.admin_ship_review([code])); self.assertTrue(self.app.ship_create(code)[0])
    def test_attach_later_and_cancel(self):
        self.fake.tracking['a12345'] = {**TRACK, 'label_id': 'a12345'}; code, _ = self.save(); self.assertTrue(self.app.ship_link(code, 'a12345')[0]); self.assertEqual(self.row(code)['ship_cod'], 349000)
        self.app.ship_cancel(code); self.assertIsNone(self.row(code)['ship_cod']); self.assertEqual(self.row(code)['status'], 'cod')
    def test_web_receipt_unchanged(self):
        r = self.row(self.order(momo_trans_id='FT1')); s, text, body = pgah_email.buyer_email(r, self.app.cfg)
        for want in ('ĐÃ THANH TOÁN', 'đơn hàng đã được xác nhận', 'FT1', 'Tổng thanh toán'): self.assertIn(want, body)
        self.assertNotIn('khi nhận hàng', text)


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_')]: setattr(ManualTests, name, None)

if __name__ == '__main__':
    unittest.main()
