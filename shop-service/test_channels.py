"""Shared stock count and TikTok Shop, against a fake TikTok server."""
import json, os, stat, tempfile, threading, time, unittest
import urllib.error, urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlsplit
import fake_tiktok, pgah_channels, pgah_tiktok
import pgah_shop as shop

BUYER = dict(name='Khách A', phone='0912345678', email='k@x.vn', address='1 Đường A', ward='Phường B', province='Lâm Đồng', agree='1', method='bank')


class ChannelTests(unittest.TestCase):
    def setUp(self):
        self.tt = fake_tiktok.FakeTikTok(); self.addCleanup(self.tt.close)
        self.tmp = tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup)
        env = patch.dict(os.environ, {
            'DB_PATH': str(Path(self.tmp.name) / 'o.db'), 'SHOP_OPEN': '1', 'SHIPPING_FEE_VND': '0', 'PRICE_INCLUDES_VAT': '1',
            'SEPAY_API_KEY': 'k', 'SEPAY_BANK': 'MB', 'SEPAY_ACCOUNT': '1', 'ADMIN_PASSWORD': 'pw',
            'TIKTOK_APP_KEY': fake_tiktok.KEY, 'TIKTOK_APP_SECRET': fake_tiktok.SECRET, 'TIKTOK_SERVICE_ID': '77',
            'TIKTOK_ENDPOINT': self.tt.url, 'TIKTOK_AUTH_ENDPOINT': self.tt.url})
        env.start(); self.addCleanup(env.stop)
        self.tt.products = [fake_tiktok.product('P1', 'K1', 'Bộ ELM327 <b>')]
        self.app = shop.App(shop.Config()); self.n = 0

    def order(self, qty=1, status='paid', **kw):
        self.n += 1; v = dict(code='PG%08d' % (10000000 + self.n), created_at=shop.now_iso(), updated_at='x', status=status, sku='S', qty=qty,
                              unit_price=349000, shipping_fee=0, amount=349000 * qty, name='A', phone='0912345678', email='', address='1', ward='B',
                              province='C', method='bank'); v.update(kw)
        with self.app.store.connect() as db:
            db.execute(f"INSERT INTO orders({','.join(v)}) VALUES({','.join('?' * len(v))})", list(v.values()))
        return v['code']
    def connect(self):
        state = parse_qs(urlsplit(self.app.tiktok_connect()).query)['state'][0]
        return self.app.tiktok_callback({'code': 'good', 'state': state})
    def act(self, action, **form): return self.app.admin_channels_action(action, form)
    def linked(self, n=20):
        self.connect(); self.act('stock', n=str(n)); self.act('link', sku='K1', on='1')
    def sku(self):
        with self.app.store.connect() as db: return db.execute("SELECT * FROM channel_skus WHERE sku_id='K1'").fetchone()
    def left(self):
        with self.app.store.connect() as db: return self.app.stock_left(db)

    # ---- shared count, website only
    def test_nothing_is_limited_before_the_count(self):
        self.order(3); p = self.app.product(); self.assertEqual((p['open'], p['max_qty']), (True, self.app.cfg.max_qty)); self.assertIsNone(self.app.sellable())
        self.assertEqual(self.app.create_order({**BUYER, 'qty': 1, 'expected_amount': 1 * self.app.cfg.price}, 'ip')[0], 201)
    def test_web_orders_take_and_give_back(self):
        old = self.order(2); self.app.stock_set(5); self.assertEqual(self.left(), 5)
        self.order(1); self.order(1, 'cod'); self.order(4, 'pending'); self.assertEqual(self.left(), 3)
        self.app.set_fulfilment(old, 'cancelled'); self.assertEqual(self.left(), 5)
        back = self.order(2); self.app.set_fulfilment(back, 'returned'); self.assertEqual(self.left(), 3)      # may be faulty
        self.app.stock_set(9); self.assertEqual(self.left(), 9)
    def test_website_stops_at_the_count(self):
        self.app.stock_set(2); self.assertEqual(self.app.product()['max_qty'], 2)
        st, body = self.app.create_order({**BUYER, 'qty': 3, 'expected_amount': 3 * self.app.cfg.price}, 'ip'); self.assertEqual((st, list(body['fields'])), (422, ['qty']))
        self.assertEqual(self.app.create_order({**BUYER, 'qty': 2, 'expected_amount': 2 * self.app.cfg.price}, 'ip')[0], 201)
        self.order(2); p = self.app.product(); self.assertEqual((p['open'], p['max_qty']), (False, 1))
        st, body = self.app.create_order({**BUYER, 'qty': 1, 'expected_amount': 1 * self.app.cfg.price}, 'ip'); self.assertEqual((st, body['error']), (503, 'sold_out'))
    def test_typed_order_may_pass_the_count_with_a_warning(self):
        self.app.stock_set(1)
        code, msg = self.app.manual_order({**BUYER, 'code': 'PG55555555', 'qty': '3', 'pay': 'cod'}); self.assertEqual(code, 'PG55555555')
        self.assertIn('nhiều hơn số hàng có 2 bộ', msg); self.assertIn('nhiều hơn số hàng có 2 bộ', self.app.admin_channels_page())
    def test_bad_counts_and_turning_off(self):
        for bad in ('', '-1', 'abc', '1,5', '100000', '²'): self.assertIn('Nhập số bộ', self.act('stock', n=bad)); self.assertIsNone(self.left())
        self.act('stock', n='0'); self.assertFalse(self.app.product()['open']); self.act('stock-off'); self.assertTrue(self.app.product()['open'])

    # ---- connection
    def test_signature_matches_the_documented_recipe(self):
        # secret + path + sorted key/value pairs + body + secret, without sign and access_token
        import hashlib, hmac
        want = hmac.new(b's', b's/p/x' + b'a1b2' + b'{"c":3}' + b's', hashlib.sha256).hexdigest()
        self.assertEqual(pgah_tiktok.sign('s', '/p/x', {'b': 2, 'a': 1, 'sign': 'z', 'access_token': 't'}, b'{"c":3}'), want)
    def test_connect_saves_tokens_outside_the_database(self):
        url = self.app.tiktok_connect(); self.assertTrue(url.startswith('https://services.tiktokshop.com/open/authorize?service_id=77&state='))
        self.assertIn('Đã nối cửa hàng PG Auto Health', self.connect()); f = Path(self.tmp.name) / 'tiktok.json'
        self.assertEqual(stat.S_IMODE(f.stat().st_mode), 0o600); self.assertIn('access1', f.read_text())
        for db in Path(self.tmp.name).glob('o.db*'): self.assertNotIn(b'access1', db.read_bytes()); self.assertNotIn(b'refresh1', db.read_bytes())
        self.assertTrue(shop.App(shop.Config()).tiktok.ready)                                                  # after a restart
        with patch.dict(os.environ, TIKTOK_APP_KEY='other'): self.assertFalse(shop.App(shop.Config()).tiktok.ready)
    def test_state_is_single_use_and_required(self):
        state = parse_qs(urlsplit(self.app.tiktok_connect()).query)['state'][0]
        self.assertIn('hết hạn', self.app.tiktok_callback({'code': 'good', 'state': 'sai é'}))
        self.assertIn('hết hạn', self.app.tiktok_callback({'code': 'good', 'state': state})); self.assertEqual(self.tt.calls, [])
        state = parse_qs(urlsplit(self.app.tiktok_connect()).query)['state'][0]
        self.assertIn('chưa đồng ý', self.app.tiktok_callback({'code': 'null', 'error': 'auth_denied', 'state': state}))
    def test_wrong_accounts_are_refused(self):
        self.tt.user_type = 1; self.assertIn('không phải tài khoản người bán', self.connect()); self.tt.user_type = 0
        self.tt.region = 'TH'; self.assertIn('Việt Nam', self.connect()); self.assertFalse(self.app.tiktok.ready)
    def test_token_is_refreshed(self):
        self.connect(); t = self.app.tiktok
        t.tokens['access_until'] = time.time() + 3600; self.assertEqual(self.act('sync'), 'Đã cập nhật từ TikTok.'); self.assertEqual(t.tokens['access'], 'access2')
        self.tt.access = 'ended early'; self.assertEqual(self.act('sync'), 'Đã cập nhật từ TikTok.'); self.assertEqual(t.tokens['access'], 'access3')
        self.assertTrue(t.tokens['cipher'])

    # ---- both together
    def test_linking_sends_the_shared_number(self):
        self.connect(); self.assertEqual(self.sku()['qty'], 50); self.assertIn('trước', self.act('link', sku='K1', on='1'))
        self.act('stock', n='20'); self.assertEqual(self.tt.pushes(), []); self.act('link', sku='K1', on='1'); self.assertEqual(self.tt.products[0]['qty'], 20)
        self.order(3); self.assertTrue(self.app._push_due()); self.app.channel_sync(); self.assertEqual(self.tt.products[0]['qty'], 17); self.assertFalse(self.app._push_due())
    def test_equal_number_is_not_sent_and_not_retried(self):
        self.linked(50); self.assertEqual(self.tt.pushes(), []); self.assertFalse(self.app._push_due())
    def test_tiktok_order_lowers_the_website_without_a_push(self):
        self.linked(20); o = self.tt.buy('K1', 2); self.app.channel_sync(); self.assertEqual((self.left(), self.app.sellable()), (18, 18)); self.assertEqual(self.tt.pushes(), [20])
        self.app.channel_sync(); self.assertEqual(self.left(), 18)                                              # read again, counted once
        o.update(status='CANCELLED', update_time=int(time.time())); self.tt.products[0]['qty'] += 2; self.app.channel_sync(); self.assertEqual(self.left(), 20)
        o = self.tt.buy('K1', 3); o['line_items'][0]['display_status'] = 'CANCELLED'; self.app.channel_sync(); self.assertEqual(self.left(), 18)
    def test_orders_from_before_the_count_are_not_taken_twice(self):
        self.linked(20); self.tt.buy('K1', 2, at=time.time() - 600); self.app.channel_sync(); self.assertEqual(self.left(), 20)
    def test_a_sale_not_seen_yet_is_not_put_back_on_sale(self):
        self.linked(20); self.tt.products[0]['qty'] = 19; self.app.channel_sync(); self.assertEqual(self.tt.pushes(), [20])
    def test_oversold_sends_zero(self):
        self.linked(2); self.order(2); self.tt.buy('K1', 1); self.app.channel_sync(); self.assertEqual(self.left(), -1); self.assertEqual(self.tt.pushes()[-1], 0)
        self.assertFalse(self.app.product()['open'])
    def test_failed_order_page_stops_the_push(self):
        self.linked(20); self.order(1); self.tt.down = True; self.assertIn('chưa trả lời', self.app.channel_sync()); self.tt.down = False
        self.assertEqual(self.tt.pushes(), [20]); self.app.channel_sync(); self.assertEqual(self.tt.pushes(), [20, 19])
    def test_refusal_inside_a_success_answer_is_shown(self):
        self.linked(20); self.order(1); self.tt.stock_error = 12052393; self.app.channel_sync(); self.assertIn('khuyến mãi', self.sku()['note'])
        self.assertIn('khuyến mãi', self.app.admin_channels_page()); self.assertEqual(self.sku()['qty'], 20)
        self.tt.stock_error = 0; self.app.channel_sync(); self.assertIsNone(self.sku()['note']); self.assertEqual(self.sku()['qty'], 19)
    def test_unlink_keeps_the_number_and_stops_counting(self):
        self.linked(20); self.tt.buy('K1', 2); self.app.channel_sync(); self.act('link', sku='K1', on='0'); self.assertEqual(self.left(), 18)
        self.tt.buy('K1', 1); self.app.channel_sync(); self.assertEqual(self.left(), 18); self.act('link', sku='K1', on='1'); self.assertEqual(self.left(), 18)
    def test_deleted_product_keeps_its_sales_counted(self):
        self.linked(20); self.tt.buy('K1', 2); self.app.channel_sync(); self.tt.products = []; self.app.channel_sync(); self.assertEqual(self.left(), 18)
        self.assertIn('Đã xóa trên TikTok', self.app.admin_channels_page()); self.act('link', sku='K1', on='0'); self.assertEqual(self.left(), 18); self.assertIsNone(self.sku())
    def test_disconnect_keeps_the_number(self):
        self.linked(20); self.tt.buy('K1', 2); self.app.channel_sync(); self.act('disconnect'); self.assertEqual(self.left(), 18)
        self.assertFalse((Path(self.tmp.name) / 'tiktok.json').exists()); self.connect(); self.assertEqual(self.left(), 18)
        self.act('link', sku='K1', on='1'); self.assertEqual(self.left(), 18)
    def test_two_warehouses_are_left_alone(self):
        self.tt.products[0]['warehouses'] = ['W1', 'W2']; self.linked(20); self.assertEqual(self.tt.pushes(), []); self.assertIn('đúng một kho', self.sku()['note'])
    def test_pages_are_followed(self):
        self.tt.page = 2; self.tt.products += [fake_tiktok.product(f'P{i}', f'K{i}', f'SP {i}') for i in range(2, 6)]; self.linked(20)
        for _ in range(5): self.tt.buy('K1')
        self.app.channel_sync(); self.assertEqual(self.left(), 15); self.assertEqual(self.app.admin_channels_page().count('class="sku"'), 5)

    # ---- product actions
    def test_price(self):
        self.connect(); self.assertIn('Đã gửi giá 299.000đ', self.act('price', sku='K1', price='299.000đ')); self.assertEqual((self.tt.products[0]['price'], self.sku()['price']), ('299000', 299000))
        self.tt.promotion = True; self.assertIn('khuyến mãi', self.act('price', sku='K1', price='1.000')); self.assertEqual(self.sku()['price'], 299000)
        self.assertIn('Nhập giá', self.act('price', sku='K1', price='349')); self.assertIn('Không tìm thấy', self.act('price', sku='X', price='349000'))
        self.assertEqual(self.app.product()['price'], self.app.cfg.price)
    def test_selling_switch_and_own_stock(self):
        self.connect(); self.act('sell', sku='K1', on='0'); self.assertEqual(self.sku()['status'], 'SELLER_DEACTIVATED')
        self.assertIn('duyệt', self.act('sell', sku='K1', on='1')); self.assertEqual(self.sku()['status'], 'PENDING')
        self.act('qty', sku='K1', qty='7'); self.assertEqual(self.sku()['qty'], 7); self.act('stock', n='5'); self.act('link', sku='K1', on='1')
        self.assertIn('Chưa đổi được', self.act('qty', sku='K1', qty='9')); self.assertEqual(self.tt.products[0]['qty'], 5)
        self.tt.down = True; self.assertIn('chưa trả lời', self.act('sell', sku='K1', on='0')); self.assertIn('không hợp lệ', self.act('hack', sku='K1'))
    def test_page_states(self):
        page = self.app.admin_channels_page(); self.assertIn('Nối TikTok Shop', page); self.assertIn('Chưa đếm tồn kho', page); self.assertIn('Shop Yêu Thích', page)
        self.app.cfg.tiktok_app_key = ''; self.assertIn('nhap-tiktok.py', self.app.admin_channels_page()); self.assertIsNone(self.app.tiktok_connect()); self.app.cfg.tiktok_app_key = fake_tiktok.KEY
        self.tt.products[0].update(status='FAILED', reasons=['Ảnh <mờ>']); self.connect(); page = self.app.admin_channels_page('<x>')
        self.assertIn('Bộ ELM327 &lt;b&gt;', page); self.assertIn('Ảnh &lt;mờ&gt;', page); self.assertIn('TikTok từ chối', page); self.assertNotIn('<x>', page); self.assertNotIn('Đổi giá</summary>', page)
    def test_http_needs_sign_in_and_same_origin(self):
        srv = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start()
        self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown); base = f'http://127.0.0.1:{srv.server_port}'
        auth = {'Cookie': self.app._open_session(False, 'x').split(';')[0]}; org = {'Origin': 'https://pgautohealth.com'}
        class Stay(urllib.request.HTTPRedirectHandler):
            def redirect_request(self, *a): return None
        op = urllib.request.build_opener(Stay)
        def call(path, data=None, **h):
            try: r = op.open(urllib.request.Request(base + path, data=data, headers=h))
            except urllib.error.HTTPError as e: r = e
            return r.status, r.read().decode(), r.headers.get('Location') or ''
        C = pgah_channels.CHANNELS
        st, _, to = call(C + '/tiktok?code=good&state=x'); self.assertEqual(st, 303); self.assertIn('login', to); self.assertEqual(self.tt.calls, [])
        self.assertIn('login', call(C)[2]); call(C + '/stock', b'n=5', **org); self.assertEqual(call(C + '/stock', b'n=5', **auth)[0], 403); self.assertIsNone(self.left())
        self.assertEqual(call(C + '/stock', b'n=5', **auth, **org)[0], 303); self.assertEqual(self.left(), 5)
        st, _, to = call(C + '/connect', b'', **auth, **org); self.assertEqual(st, 303); state = parse_qs(urlsplit(to).query)['state'][0]
        with self.assertLogs('pgah-shop', 'INFO') as logs: st, _, to = call(f'{C}/tiktok?code=good&state={state}', **auth)
        self.assertIn('Đã nối', unquote(to)); self.assertNotIn(state, ''.join(logs.output)); self.assertIn('Bộ ELM327', call(to, **auth)[1])


if __name__ == '__main__':
    unittest.main()
