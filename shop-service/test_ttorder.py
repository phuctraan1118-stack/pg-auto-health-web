"""TikTok orders recorded by hand: never sent to GHTK, counted once in stock and in revenue."""
import time, unittest
from urllib.parse import parse_qs, urlsplit
import pgah_ttorder, test_channels, test_ghtk, test_home
import pgah_shop as shop

FORM = dict(ref='588051365732910580', carrier='J&T Express', carrier_code='863069358330', name='V** <b>', province='Hải Phòng', qty='1', amount='349.000', income='238.522₫')


class OrderTests(test_home.HomeTests):
    def save(self, **kw): return self.app.market_order({**FORM, **kw})
    def panel(self, code): return self.app.admin_orders_page({'open': code})

    def test_from_entry_to_delivery(self):
        code, msg = self.save(); r = self.app.order_row(code); self.assertIn('Đã lưu', msg)
        self.assertEqual((r['status'], r['method'], r['amount'], r['vat_amount'], r['channel_income'], r['ship_label'], shop.pgah_admin.bucket(r)), ('cod', 'tiktok', 349000, 31727, 238522, None, 'hand'))
        page = self.panel(code)
        for want in ('Chờ giao cho J&amp;T Express', '863069358330', FORM['ref'], '110.478đ', 'Đã giao cho J&amp;T Express', 'V** &lt;b&gt;'): self.assertIn(want, page)
        for bad in ('Gửi GHTK', 'ship/create', 'Đã tạo vận đơn trên GHTK', 'tel:', '<b>&lt;', 'V** <b>'): self.assertNotIn(bad, page)
        self.assertIn(code, self.app.admin_orders_page({'tab': 'todo'})); self.assertIn('Đơn TikTok chờ giao', self.app.admin_home_page())
        self.assertIn('Chưa tính 1 đơn TikTok', self.app.admin_sales_page({})); self.assertNotIn('đơn COD chưa', self.app.admin_sales_page({}))
        for q in (FORM['ref'], '863069358330', code): self.assertIn(code, self.app.admin_search(q, True))
        self.app.admin_set_fulfilment(code, 'shipped'); self.assertIn('Khách đã nhận hàng', self.panel(code)); self.assertIn(code, self.app.admin_orders_page({'tab': 'run'}))
        self.app.admin_set_fulfilment(code, 'done'); self.assertEqual(self.app.order_row(code)['status'], 'paid')
        f = self.app._figures(self.app._sales(*[shop.datetime.now(shop.VN).date()] * 2), []); self.assertEqual((f['total'], f['fee'], f['rest']), (349000, 110478, 349000 - 31727 - 110478))
        page = self.app.admin_sales_page({}); self.assertIn('Phí TikTok', page); self.assertIn('TikTok Shop', page); self.assertTrue(self.app.sales_xlsx({'range': 'month'})[1])
        self.app.admin_set_fulfilment(code, 'returned'); self.assertEqual(self.app._figures(self.app._sales(*[shop.datetime.now(shop.VN).date()] * 2), [])['fee'], 0)
        self.app.admin_sales_page({}); self.panel(code)

    def test_never_reaches_ghtk_mail_or_bot(self):
        code, _ = self.save()
        self.assertIn('không gửi GHTK', self.app.ship_create(code)[1]); self.assertFalse(self.app.ship_link(code, 'abc12345')[0]); self.assertIsNone(self.app.admin_ship_review([code]))
        self.assertFalse(self.app.address_approve(code, 'x', '0')[0]); self.assertFalse(self.app.mail_again(code, 'paid', 'k@x.vn')[0])
        self.assertEqual(self.app.fees_json([code]), {code: 0}); self.assertEqual(self.app.ship_poll_once(), 0)
        sent = []; self.app.telegram_send = lambda *a: sent.append(a); self.app.review_once(); self.app.set_fulfilment(code, 'done'); self.app.telegram_once(); self.app.mail_once(); time.sleep(.1)
        self.assertEqual((sent, self.fake.posts, self.mails), ([], [], []))

    def test_saved_once_and_checked(self):
        code, _ = self.save(); again, msg = self.save(ref=' 588051 365732910580', qty='2'); self.assertEqual(again, code); self.assertIn('trước đó', msg)
        self.save(ref='588051365732910581'); self.save(ref='588051365732910582')          # other orders have no conflict with each other
        for bad in (dict(ref='PG1'), dict(ref=''), dict(carrier_code='<'), dict(carrier=''), dict(province='X'), dict(qty='0'), dict(qty='51'), dict(amount=''), dict(amount='0'), dict(income=''), dict(income='349.001')):
            code, err = self.save(**{'ref': '588051365732910599', **bad}); self.assertIsNone(code, bad); self.assertEqual(list(err), list(bad))
        page = self.app.admin_market_page('tiktok', {**FORM, 'name': '"><i>'}, {'ref': 'sai'}); self.assertNotIn('"><i>', page); self.assertIn('<option selected>Hải Phòng', page)

    def test_over_http(self):
        call = self.web(); self.assertEqual(call('/new/tiktok', signed=False)[0], 303); self.assertEqual(call('/new/tiktok')[0], 200); self.assertIn('new/tiktok', call('/new')[1].decode())
        self.assertEqual(call('/new/tiktok', FORM, origin='https://evil.example')[0], 403); self.assertEqual(call('/new/tiktok', {**FORM, 'ref': ''})[0], 200)
        st, _, h = call('/new/tiktok', FORM); self.assertEqual(st, 303); code = parse_qs(urlsplit(h['Location']).query)['open'][0]
        st, _, h = call(f'/orders/{code}', {'fulfilment': 'shipped', 'back': 'home'}); self.assertEqual(st, 303); self.assertEqual(self.app.order_row(code)['fulfilment'], 'shipped')


class StockTests(test_channels.ChannelTests):
    def hand(self, **kw): return self.app.market_order({**FORM, **kw})[0]
    def buy(self, ref=FORM['ref'], **kw): o = self.tt.buy('K1', 1, **kw); o['id'] = ref; return o

    def test_without_the_connection(self):
        self.app.stock_set(20); self.order(1); code = self.hand(); self.assertEqual(self.left(), 18); self.assertIn('Đơn TikTok</dt><dd>-1', self.app.admin_channels_page())
        self.app.set_fulfilment(code, 'shipped'); self.app.set_fulfilment(code, 'done'); self.assertEqual(self.left(), 18)
        self.app.set_fulfilment(code, 'cancelled'); self.assertEqual(self.left(), 19); self.app.set_fulfilment(code, 'new'); self.assertEqual(self.left(), 18)
        self.app.stock_set(9); self.assertEqual(self.left(), 9); self.app.set_fulfilment(code, 'cancelled'); self.assertEqual(self.left(), 10)
        self.app.stock_set(0); self.assertIn('nhiều hơn số hàng có 1 bộ', self.app.market_order({**FORM, 'ref': '588051365732910581'})[1])
    def test_connection_takes_over_without_counting_twice(self):
        self.app.stock_set(20); self.hand(); self.buy(); self.connect(); self.assertEqual(self.left(), 19)          # read, not linked yet
        self.act('link', sku='K1', on='1'); self.assertEqual(self.left(), 19); self.app.channel_sync(); self.assertEqual(self.left(), 19)
        with self.app.store.connect() as db: self.assertEqual([r['ref'] for r in db.execute('SELECT ref FROM stock_holds')], [FORM['ref'] + ':K1'])
        self.tt.orders[0].update(status='CANCELLED', update_time=int(time.time())); self.app.channel_sync(); self.assertEqual(self.left(), 20)
    def test_typed_after_the_connection_read_it(self):
        self.linked(20); self.buy(); self.app.channel_sync(); self.assertEqual(self.left(), 19); code = self.hand(); self.assertEqual(self.left(), 19)
        self.app.set_fulfilment(code, 'cancelled'); self.assertEqual(self.left(), 19)                             # TikTok's own word counts
    def test_typed_before_the_connection_reads_it(self):
        self.linked(20); self.hand(); self.assertEqual(self.left(), 19); self.buy(); self.app.channel_sync(); self.assertEqual(self.left(), 19)
        self.act('stock', n='30'); self.app.channel_sync(); self.assertEqual(self.left(), 30)
    def test_disconnect_and_unlink_keep_the_number(self):
        self.linked(20); self.hand(); self.act('link', sku='K1', on='0'); self.assertEqual(self.left(), 19); self.act('link', sku='K1', on='1'); self.assertEqual(self.left(), 19)
        self.tt.buy('K1', 2); self.app.channel_sync(); self.assertEqual(self.left(), 17); self.act('disconnect'); self.assertEqual(self.left(), 17)


for case, base in ((OrderTests, test_home.HomeTests), (StockTests, test_channels.ChannelTests)):
    for name in [n for n in dir(base) if n.startswith('test_') and n not in vars(case)]: setattr(case, name, None)
del case, base

SHOPEE = dict(ref='261228abcd1234', carrier='SPX Express', carrier_code='', name='', province='', qty='1', amount='349.000', income='')


class ShopeeTests(test_home.HomeTests):
    def save(self, **kw): return self.app.market_order({**SHOPEE, **kw}, 'shopee')
    def left(self): return self.app.sellable()

    def test_from_entry_to_delivery(self):
        code, _ = self.save(); r = self.app.order_row(code); self.assertEqual((r['method'], r['status'], r['channel_ref'], r['channel_income'], r['name'], shop.pgah_admin.bucket(r)), ('shopee', 'cod', '261228ABCD1234', None, 'Khách Shopee', 'hand'))
        page = self.app.admin_orders_page({'open': code}); self.assertIn('Mã đơn Shopee', page); self.assertIn('Nhập mã vận đơn', page); self.assertIn('Chưa rõ tỉnh', page)
        for bad in ('TikTok trả', 'Nhãn vận', 'ship/create', 'label/'): self.assertNotIn(bad, page)
        self.assertIn('Đơn Shopee chờ giao', self.app.admin_home_page()); self.assertIn('Chưa tính 1 đơn Shopee', self.app.admin_sales_page({})); self.assertNotIn('đơn COD chưa', self.app.admin_sales_page({}))
        self.assertIn('không gửi GHTK', self.app.ship_create(code)[1]); self.assertFalse(self.app.ship_link(code, 'abc12345')[0]); self.assertFalse(self.app.mail_again(code, 'paid', 'k@x.vn')[0])
        self.assertEqual(self.app.admin_market_action('carrier', {'code': code, 'carrier': 'SPX Express', 'carrier_code': '<'})[1], 'Hãng giao hoặc mã vận đơn chưa đúng.')
        self.app.admin_market_action('carrier', {'code': code, 'carrier': 'SPX Express', 'carrier_code': 'SPXVN061234567'}); self.assertIn(code, self.app.admin_search('SPXVN061234567', True))
        self.app.set_fulfilment(code, 'shipped'); self.app.set_fulfilment(code, 'done'); self.assertIn('1 đơn sàn chưa có', self.app.admin_sales_page({}))
        self.assertIn('chưa đúng', self.app.admin_market_action('income', {'code': code, 'income': '349.001'})[1]); self.app.admin_market_action('income', {'code': code, 'income': '300.000'})
        page = self.app.admin_sales_page({}); self.assertIn('Phí Shopee', page); self.assertNotIn('Phí TikTok', page); self.assertIn('Chưa rõ', page)
        f = self.app._figures(self.app._sales(*[shop.datetime.now(shop.VN).date()] * 2), []); self.assertEqual((f['fee'], f['rest']), (49000, 349000 - 31727 - 49000)); self.assertTrue(self.app.sales_xlsx({'range': 'month'})[1])
        sent = []; self.app.telegram_send = lambda *a: sent.append(a); self.app.review_once(); self.app.telegram_once(); self.app.mail_once(); self.assertEqual((sent, self.fake.posts, self.mails), ([], [], []))

    def test_stock(self):
        with self.app.store.connect() as db: self.app._keep(db, 'stock', {'n': 9, 'at': 0, 'web': 0})          # counted by a package without Shopee
        code, _ = self.save(qty='2'); self.assertEqual(self.left(), 7); self.assertIn('Tồn kho nên đặt trên Shopee: <b>7 bộ', self.app.admin_channels_page()); self.assertIn('Đơn Shopee</dt><dd>-2', self.app.admin_channels_page())
        self.app.set_fulfilment(code, 'done'); self.assertEqual(self.left(), 7); self.app.stock_set(5); self.assertEqual(self.left(), 5)
        self.app.set_fulfilment(code, 'returned'); self.assertEqual(self.left(), 5); self.app.set_fulfilment(code, 'cancelled'); self.assertEqual(self.left(), 7)
        with self.app.store.connect() as db: self.assertEqual(db.execute('SELECT COUNT(*) FROM stock_holds').fetchone()[0], 0)

    def test_checked_and_saved_once(self):
        code, _ = self.save(); self.assertEqual(self.save(ref=' 261228ABCD1234 ')[0], code)
        for bad in (dict(ref='588051365732910580'), dict(ref=''), dict(carrier_code='<'), dict(carrier=''), dict(province='X'), dict(qty='0'), dict(amount=''), dict(income='x'), dict(income='349.001')):
            code, err = self.save(**{'ref': '261228ZZZZ9999', **bad}); self.assertIsNone(code, bad); self.assertEqual(list(err), list(bad))

    def test_over_http(self):
        call = self.web(); self.assertEqual(call('/new/shopee', signed=False)[0], 303); self.assertIn('Lưu đơn Shopee', call('/new/shopee')[1].decode()); self.assertIn('Lưu đơn Shopee', call('/new/shopee', {**SHOPEE, 'ref': ''})[1].decode())
        self.assertEqual(call('/new/shopee', SHOPEE, origin='https://evil.example')[0], 403)
        st, _, h = call('/new/shopee', SHOPEE); self.assertEqual(st, 303); code = parse_qs(urlsplit(h['Location']).query)['open'][0]
        self.assertEqual(call('/market/income', {'code': code, 'income': '300000'}, origin='https://evil.example')[0], 403); self.assertEqual(call('/market/income', {'code': code, 'income': '300000'})[0], 303); self.assertEqual(self.app.order_row(code)['channel_income'], 300000)
        self.assertEqual(call('/market/income', {'code': 'PG00000000', 'income': '1'})[0], 303)

if __name__ == '__main__': unittest.main()