"""Revenue and profit pages, stock purchases, costs, and the two app stores against a fake server."""
import csv, gzip, io, json, os, re, subprocess, tempfile, threading, unittest, zipfile
import base64
from datetime import date, datetime, timedelta
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, unquote, urlsplit
import pgah_appsales, pgah_money, pgah_sales
import pgah_shop as shop

TODAY = datetime.now(shop.VN).date()
PKG = 'vn.phamgia.autohealth'
HEAD = ['Order Number', 'Order Charged Date', 'Order Charged Timestamp', 'Financial Status', 'Device Model', 'Product Title', 'Package ID', 'Product Type', 'SKU ID',
        'Currency of Sale', 'Item Price', 'Taxes Collected', 'Charged Amount', 'City of Buyer', 'Base Plan or Purchase Option ID']
APPLE = ['Provider', 'SKU', 'Title', 'Units', 'Developer Proceeds', 'Customer Currency', 'Currency of Proceeds', 'Customer Price', 'Subscription', 'Period']


def stamp(d): return str(int(datetime(d.year, d.month, d.day, 12, tzinfo=shop.VN).timestamp()))


class Stores:
    """Google's token, storage and orders addresses, and Apple's reports."""
    def __init__(self, folder):
        self.sales, self.version, self.worth, self.days, self.calls, self.deny = [], 1, {}, {}, [], {}
        subprocess.run(['openssl', 'genpkey', '-algorithm', 'RSA', '-pkeyopt', 'rsa_keygen_bits:2048', '-out', f'{folder}/play.pem'], check=True, capture_output=True)
        subprocess.run(['openssl', 'genpkey', '-algorithm', 'EC', '-pkeyopt', 'ec_paramgen_curve:P-256', '-out', f'{folder}/apple.p8'], check=True, capture_output=True)
        fake = self

        class Api(BaseHTTPRequestHandler):
            def log_message(self, *a): pass
            def out(self, status, raw):
                raw = raw if isinstance(raw, bytes) else json.dumps(raw).encode()
                self.send_response(status); self.send_header('Content-Length', str(len(raw))); self.end_headers(); self.wfile.write(raw)
            def do_POST(self):
                form = parse_qs(self.rfile.read(int(self.headers['Content-Length'])).decode()); fake.jwt = form['assertion'][0]
                self.out(*fake.deny.get('token', (200, {'access_token': 'T', 'expires_in': 3600})))
            def do_GET(self):
                u = urlsplit(self.path); q = parse_qs(u.query); fake.calls.append(unquote(u.path) + '?' + unquote(u.query))
                if u.path == '/v1/salesReports':
                    fake.apple_jwt = self.headers['Authorization'][7:]; day = q['filter[reportDate]'][0]
                    if 'apple' in fake.deny: return self.out(*fake.deny['apple'])
                    if day not in fake.days: return self.out(404, {'errors': [{'code': 'NOT_FOUND'}]})
                    return self.out(200, gzip.compress(('\t'.join(APPLE) + '\n' + ''.join('\t'.join(r) + '\n' for r in fake.days[day])).encode()))
                assert self.headers['Authorization'] == 'Bearer T'
                if u.path.endswith('/orders:batchGet'):
                    ids = q['orderIds']
                    if 'worth' in fake.deny: return self.out(*fake.deny['worth'])
                    if any(i not in fake.worth for i in ids): return self.out(404, {})
                    return self.out(200, {'orders': [{'orderId': i, 'developerRevenueInBuyerCurrency': dict(zip(('currencyCode', 'units', 'nanos'), fake.worth[i]))} for i in ids]})
                if 'files' in fake.deny: return self.out(*fake.deny['files'])
                if 'alt' in q:
                    text = io.StringIO(); w = csv.writer(text); w.writerow(HEAD); w.writerows(fake.sales); raw = io.BytesIO()
                    with zipfile.ZipFile(raw, 'w') as z: z.writestr('salesreport_202612.csv', text.getvalue().encode('utf-16'))
                    return self.out(200, raw.getvalue())
                self.out(200, {'items': [{'name': 'sales/salesreport_202612.zip', 'generation': str(fake.version)}]})
        self.srv = ThreadingHTTPServer(('127.0.0.1', 0), Api); threading.Thread(target=self.srv.serve_forever, daemon=True).start(); self.url = f'http://127.0.0.1:{self.srv.server_port}'
    def close(self): self.srv.shutdown(); self.srv.server_close()
    def google(self, order, d, amount='59,000.00', status='Charged', plan='monthly', cur='VND', package=PKG):
        self.version += 1; self.sales.append([order, str(d), stamp(d), status, 'x', 'PRO', package, 'subscription', 'pro_subscription', cur, amount, '0', amount, 'Hà Nội', plan])
    def apple(self, d, sku='pro_1m', units='1', proceeds='50150', price='59000', cur='VND', kind='New', prefix=PKG):
        self.days.setdefault(str(d), []).append(['APPLE', f'{prefix}.{sku}', 'PRO', units, proceeds, cur, cur, price, kind, '1 Month'])


class MoneyTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(); self.addCleanup(tmp.cleanup); self.f = Stores(tmp.name); self.addCleanup(self.f.close); u = self.f.url
        env = patch.dict(os.environ, {'DB_PATH': f'{tmp.name}/o.db', 'SHOP_OPEN': '1', 'PRICE_INCLUDES_VAT': '1', 'PLAY_SALES_EMAIL': 'x@y.iam.gserviceaccount.com', 'PLAY_SALES_BUCKET': 'pubsite_prod_rev_1',
                                      'PLAY_SALES_KEY': f'{tmp.name}/play.pem', 'PLAY_TOKEN_URL': u + '/token', 'PLAY_STORAGE_URL': u, 'PLAY_API_URL': u, 'APPLE_SALES_KEY_ID': 'K1', 'APPLE_SALES_ISSUER': 'I1',
                                      'APPLE_SALES_VENDOR': '85', 'APPLE_SALES_KEY': f'{tmp.name}/apple.p8', 'APPLE_API_URL': u})
        env.start(); self.addCleanup(env.stop); self.app = shop.App(shop.Config()); self.n = 0; self.tmp = tmp.name
    def order(self, qty=1, days=0, **k):
        self.n += 1; at = (datetime.now(shop.VN) - timedelta(days=days)).isoformat(timespec='seconds')
        v = dict(code=f'PG{self.n:08d}', created_at=at, updated_at=at, status='paid', sku='S', qty=qty, unit_price=349000, shipping_fee=0, amount=349000 * qty, vat_amount=round(349000 * qty / 11), vat_included=1,
                 name='Khách Mẫu', phone='0901234567', address='a', province='p', method='bank', paid_at=at); v.update(k)
        with self.app.store.connect() as db: db.execute(f'INSERT INTO orders({",".join(v)}) VALUES({",".join("?" * len(v))})', list(v.values()))
        return v['code']
    def act(self, action, **f): return self.app.money_action(action, {'day': str(TODAY), **f})
    def page(self, t='tong', **q): return self.app.admin_money_page({'t': t, 'range': 'week', **q})
    def left(self):
        with self.app.store.connect() as db: return self.app.stock_left(db)
    def rows(self, sql="SELECT * FROM app_sales ORDER BY day, kind='refund', kind"):
        with self.app.store.connect() as db: return [dict(r) for r in db.execute(sql)]
    def money(self, days=30): return self.app.money_totals(TODAY - timedelta(days=days), TODAY)

    # ---- purchases
    def test_purchase_moves_stock_and_average_price(self):
        self.assertIn('Tồn kho chung đang tắt', self.act('lot', units='5', price='200000', vat='1000'))
        self.app.stock_set(10); self.app.sales_cost_action({'cost': '221000', 'since': str(TODAY - timedelta(days=9))}); self.order(2, 3); self.app.stock_set(10)
        before = self.money()['all']
        self.assertIn('Giá vốn từ', self.act('lot', units='30', price='201.000', vat='1000', supplier='A <b>')); self.assertEqual(self.left(), 40)
        self.assertEqual(self.app.unit_costs()[-1], [str(TODAY), 206000]); self.assertEqual(self.money()['all'], before)          # sold earlier, at the earlier price
        self.act('lot', units='40', price='220.000', vat='1000', deduct='1'); self.assertEqual(self.app.unit_costs()[-1][1], 203000); self.assertEqual(self.left(), 80)
        page = self.page('kho'); self.assertIn('80 bộ', page); self.assertIn('A &lt;b&gt;', page); self.assertIn('VAT 10%, khấu trừ', page); self.assertIn(shop.money(80 * 203000), page)
        first, second = [r['id'] for r in self.rows('SELECT id FROM stock_lots ORDER BY id')]
        self.assertIn('Chỉ xóa được lần nhập gần nhất', self.act('lot-drop', id=str(first)))
        self.assertIn('trừ 40 bộ', self.act('lot-drop', id=str(second))); self.assertEqual((self.left(), self.app.unit_costs()[-1][1]), (40, 206000))
        self.act('lot-drop', id=str(first)); self.assertEqual((self.left(), len(self.app.unit_costs())), (10, 1)); self.assertIn('không còn', self.act('lot-drop', id=str(first)))
    def test_purchase_already_counted_is_a_note(self):
        self.app.stock_set(10); self.app.sales_cost_action({'cost': '221000', 'since': str(TODAY)}); costs = self.app.unit_costs(); old = str(TODAY - timedelta(days=20))
        self.assertIn('Giá vốn đã tính đến', self.act('lot', day=old, units='20', price='1', vat='0')); self.assertEqual(self.left(), 10)
        self.assertIn('giữ nguyên', self.act('lot', day=old, units='20', price='221000', vat='1000', counted='1')); self.assertEqual((self.left(), self.app.unit_costs()), (10, costs))
        self.act('lot-drop', id='1'); self.assertEqual((self.left(), self.app.unit_costs()), (10, costs))
    def test_first_purchase_sets_the_price(self):
        self.app.stock_set(0); self.act('lot', units='5', price='110000', vat='1000', deduct='1'); self.assertEqual(self.app.unit_costs(), [[str(TODAY), 100000]]); self.assertEqual(self.left(), 5)
    def test_bad_purchases(self):
        self.app.stock_set(1)
        for bad in (dict(units='0'), dict(units='x'), dict(price=''), dict(vat='5'), dict(day=str(TODAY + timedelta(days=1))), dict(day='x'), dict(vat='0', deduct='1')):
            self.act('lot', **{'units': '5', 'price': '100000', 'vat': '1000', **bad}); self.assertEqual((self.left(), self.app.unit_costs()), (1, []))
        self.assertEqual(pgah_money.net_price(221000, 1000, 1), 200909); self.assertEqual(pgah_money.net_price(221000, 1000, 0), 221000)

    # ---- costs
    def test_costs_lower_the_profit_of_their_side(self):
        self.order(1, 1); base = self.money()
        self.assertIn('Đã ghi khoản chi 100.000đ', self.act('spend', amount='100.000', kind='ads', side='shop', note='<i>FB')); self.act('spend', amount='30000', kind='server', side='app')
        now = self.money(); self.assertEqual((now['shop'], now['app'], now['all']), (base['shop'] - 100000, base['app'] - 30000, base['all'] - 130000))
        page = self.page('chi'); self.assertIn('&lt;i&gt;FB', page); self.assertIn('130.000đ', page); self.assertIn('100.000đ chia 1 đơn', page)
        for bad in (dict(amount='0'), dict(kind='x'), dict(side='x'), dict(day=str(TODAY + timedelta(days=2)))): self.act('spend', **{'amount': '5', 'kind': 'ads', 'side': 'shop', **bad})
        self.assertEqual(len(self.rows('SELECT * FROM spends')), 2); self.act('spend-drop', id='1'); self.assertEqual(self.money()['all'], base['all'] - 30000)
    def test_monthly_costs(self):
        r = dict(day='2026-01-31', monthly=1, until=None); d = date; days = lambda a, b, **k: pgah_money.spend_days({**r, **k}, a, b)
        self.assertEqual(days(d(2026, 1, 1), d(2026, 4, 30)), [d(2026, 1, 31), d(2026, 2, 28), d(2026, 3, 31), d(2026, 4, 30)]); self.assertEqual(days(d(2026, 12, 1), d(2027, 1, 31)), [d(2026, 12, 31), d(2027, 1, 31)])
        self.assertEqual(days(d(2026, 1, 1), d(2026, 12, 31), until='2026-03-05'), [d(2026, 1, 31), d(2026, 2, 28)]); self.assertEqual(days(d(2025, 1, 1), d(2026, 1, 30)), []); self.assertEqual(days(d(2026, 2, 1), d(2026, 2, 28), monthly=0), [])
        self.act('spend', amount='5000', kind='ads', side='shop', monthly='1'); self.assertIn('Dừng lặp', self.page('chi')); self.assertIn('Từ tháng sau', self.act('spend-stop', id='1')); self.assertNotIn('Dừng lặp', self.page('chi')); self.assertEqual(self.money()['cost']['shop'], 5000)

    # ---- Google Play
    def test_google_sales_renewals_and_net(self):
        d = TODAY - timedelta(days=5); self.f.google('GPA.1', d); self.f.google('GPA.1..0', d, '149,000.00', plan='quarterly'); self.f.google('GPA.9', d, package='other.app'); self.f.google('GPA.8', d, '0')
        self.f.worth = {'GPA.1': ('VND', '50150', 0)}
        self.assertEqual(self.app.app_sync(), ''); self.assertEqual([(r['kind'], r['plan'], r['gross'], r['net']) for r in self.rows()], [('new', 1, 59000_000000, 50150_000000), ('renew', 3, 149000_000000, None)])
        now = self.money(); self.assertEqual((now['gross'], now['net']), (59000, 50150)); self.assertIn('Chưa tính 1 lượt Google Play, tổng 149.000đ', self.page())
        self.f.worth['GPA.1..0'] = ('VND', '126650', 0); self.app.app_sync(); now = self.money(); self.assertEqual((now['gross'], now['net'], now['app']), (208000, 176800, 176800))
        page = self.page('app'); self.assertIn('176.800đ', page); self.assertIn('<b>1, 1</b>', page); self.assertIn('Đang nối', page); self.assertNotIn('Hà Nội', json.dumps(self.rows()))
        n = len(self.f.calls); self.app.app_sync(); self.assertFalse([c for c in self.f.calls[n:] if 'alt=media' in c or 'batchGet' in c])          # nothing new, nothing downloaded
        head, body, sig = self.f.jwt.split('.'); claims = json.loads(base64.urlsafe_b64decode(body + '==')); self.assertEqual(claims['iss'], 'x@y.iam.gserviceaccount.com'); self.verify('play.pem', head + '.' + body, base64.urlsafe_b64decode(sig + '=='))
    def verify(self, key, text, sig):
        Path(self.tmp, 'sig').write_bytes(sig); pub = subprocess.run(['openssl', 'pkey', '-in', f'{self.tmp}/{key}', '-pubout', '-out', f'{self.tmp}/pub'], check=True)
        self.assertEqual(subprocess.run(['openssl', 'dgst', '-sha256', '-verify', f'{self.tmp}/pub', '-signature', f'{self.tmp}/sig'], input=text.encode(), capture_output=True).returncode, 0)
    def test_google_refund_leaves_the_sale_day_alone(self):
        d = TODAY - timedelta(days=9); self.f.google('GPA.1', d); self.f.worth = {'GPA.1': ('VND', '50000', 0)}; self.app.app_sync()
        self.f.google('GPA.1', d + timedelta(days=4), '-20,000.00', 'Partial refund'); self.f.worth['GPA.1'] = ('VND', '33000', 0); self.app.app_sync()
        self.f.google('GPA.1', d + timedelta(days=6), '39,000.00', 'Refund'); self.f.worth['GPA.1'] = ('VND', '0', 0); self.app.app_sync()
        self.assertEqual([(r['units'], r['gross'] // 10**6, r['net'] // 10**6) for r in self.rows()], [(1, 59000, 50000), (-1, -20000, -17000), (-1, -39000, -33000)])
        self.assertEqual((self.money()['gross'], self.money()['net']), (0, 0)); self.assertIn('2 lượt', self.page('app', range='month', **{'from': str(TODAY - timedelta(days=20)), 'to': str(TODAY)}))
    def test_google_sale_and_refund_read_together(self):
        d = TODAY - timedelta(days=9); self.f.google('GPA.1', d); self.f.google('GPA.1', d + timedelta(days=1), status='Refund'); self.f.worth = {'GPA.1': ('VND', '0', 0)}; self.app.app_sync(); self.assertEqual([r['net'] for r in self.rows()], [0, 0])
    def test_foreign_money_waits_for_a_rate(self):
        self.f.google('GPA.1', TODAY - timedelta(days=5), '1.99', cur='USD'); self.f.worth = {'GPA.1': ('USD', '1', 690000000)}; self.app.app_sync()
        self.assertEqual(self.money()['gross'], 0); page = self.page('app'); self.assertIn('1 lượt trả bằng USD chưa tính', page); self.assertIn('1 USD bằng bao nhiêu đồng', page); self.app.sales_xlsx({'range': 'week'})
        self.assertIn('Nhập tỷ giá', self.act('rate', cur='US<', rate='1')); self.act('rate', cur='usd', rate='26.000'); self.assertEqual((self.money()['gross'], self.money()['net']), (51740, 43940)); self.assertNotIn('chưa tính', self.page('app'))
    def test_google_refusals_are_explained(self):
        self.f.google('GPA.1', TODAY)
        for where, answer, text in (('files', (403, {}), 'Xem dữ liệu tài chính'), ('files', (404, {}), 'gs://'), ('worth', (403, {}), 'số tiền nhận về'), ('files', (500, {}), 'lỗi 500'), ('files', (200, b'x'), 'khác với tài liệu')):
            self.f.deny = {where: answer}; self.assertIn(text, self.app.app_sync()); self.assertIn(text, self.page('app'))
        self.assertIn('Có lỗi', self.page('app')); self.f.deny = {'token': (400, {})}; app = shop.App(shop.Config()); self.assertIn('không nhận tệp khóa', app.app_sync())
        self.f.deny = {}; self.f.worth = {'GPA.1': ('VND', '1', 0)}; self.assertEqual(self.app.app_sync(), '')

    # ---- App Store
    def test_apple_reports(self):
        d = TODAY - timedelta(days=1); self.f.apple(d, units='2'); self.f.apple(d, 'pro_12m', price='449000', proceeds='381650', kind='Renewal'); self.f.apple(d, units='-1', price='-59000', proceeds='-50150'); self.f.apple(d, prefix='vn.other.app'); self.f.apple(d, 'x', price='0', proceeds='0')
        self.assertEqual(self.app.app_sync(), ''); now = self.money(); self.assertEqual((now['gross'], now['net']), (59000 + 449000, 50150 + 381650))
        self.assertEqual([(r['kind'], r['plan'], r['units']) for r in self.rows()], [('new', 1, 2), ('renew', 12, 1), ('refund', 1, -1)])
        self.app.app_sync(); self.assertEqual(self.money()['gross'], 508000)          # read again, not added again
        head, body, sig = self.f.apple_jwt.split('.'); self.assertEqual(json.loads(base64.urlsafe_b64decode(head + '=='))['kid'], 'K1'); raw = base64.urlsafe_b64decode(sig + '=='); self.assertEqual(len(raw), 64)
        num = lambda b: (lambda x: b'\x02' + bytes([len(x)]) + x)((b'\0' if b.lstrip(b'\0')[:1] >= b'\x80' else b'') + (b.lstrip(b'\0') or b'\0')); pair = num(raw[:32]) + num(raw[32:]); self.verify('apple.p8', head + '.' + body, b'\x30' + bytes([len(pair)]) + pair)
    def test_apple_late_day_is_asked_again(self):
        late, done = TODAY - timedelta(days=2), TODAY - timedelta(days=1); self.f.apple(done); self.app.app_sync(); self.f.apple(late); n = len(self.f.calls); self.app.app_sync(); asked = [c for c in self.f.calls[n:] if 'salesReports' in c]
        self.assertLessEqual(len(asked), pgah_appsales.WAIT_DAYS + 1); self.assertEqual(self.money()['gross'], 118000)
    def test_apple_refusals(self):
        for status, text in ((401, 'không nhận khóa'), (403, 'Team Key'), (400, 'Vendor'), (500, 'lỗi 500')): self.f.deny = {'apple': (status, {})}; self.assertIn(text, self.app.app_sync())

    # ---- pages
    def test_hand_income_and_totals(self):
        self.order(1, 1); self.act('income', amount='449.000', kind='pro', note='Anh <A>'); self.act('income', amount='50000', kind='admob'); self.assertIn('hợp lệ', self.act('income', amount='5', kind='x'))
        now = self.money(); self.assertEqual((now['gross'], now['net'], now['all']), (499000, 499000, 499000 + 349000 - 31727)); page = self.page('app'); self.assertIn('Anh &lt;A&gt;', page); self.assertIn('PRO bán trực tiếp', self.page())
        self.act('income-drop', id='1'); self.assertEqual(self.money()['gross'], 50000)
    def test_every_tab_on_an_empty_and_a_full_shop(self):
        for full in (0, 1):
            if full:
                self.app.stock_set(9); self.app.sales_cost_action({'cost': '221000', 'since': str(TODAY)}); self.act('spend', amount='1000', kind='ads', side='shop', monthly='1')
                for i in range(30): self.order(1 + i % 2, i % 6, ship_fee=33600, method=('bank', 'tiktok', 'cod')[i % 3], fulfilment=('done', 'returned')[i == 4])
            for t in ('tong', 'shop', 'app', 'kho', 'chi', '<x>'):
                for q in ({'range': 'today'}, {'range': 'month'}, {'range': 'last'}, {'range': 'year'}, {'range': 'x'}, {'from': '2026-01-01', 'to': '2026-01-01'}, {'from': 'x'}): self.assertIn('class="side"', self.app.admin_money_page({'t': t, **q}))
        page = self.page('shop'); self.assertIn('Lãi từng đơn', page); self.assertIn('Lãi theo nơi bán', page); self.assertIn('trong 30 đơn', page); self.assertIn('chưa có', page); self.assertIn('page=2#don', page); self.assertNotIn('<x>', self.page('kho', msg='<x>'))
        self.assertEqual(self.act('zzz'), 'Thao tác không hợp lệ.')
    def test_parts_add_up(self):
        self.app.sales_cost_action({'cost': '221000', 'since': str(TODAY)})
        for i in range(12): self.order(1 + i % 3, i % 5, ship_fee=33600, fulfilment=('done', 'returned')[i == 4], method=('bank', 'tiktok')[i % 2], channel_income=300000 if i % 2 else None)
        a, b = TODAY - timedelta(days=9), TODAY; sales, costs = self.app._sales(a, b), self.app.unit_costs(); whole = self.app._figures(sales, costs)['rest']
        self.assertEqual(sum(self.app._figures([x], costs)['rest'] for x in sales), whole); self.assertEqual(self.app.money_totals(a, b)['shop'], whole)
    def test_excel(self):
        self.order(); self.act('spend', amount='1000', kind='ads', side='shop'); self.act('income', amount='5000', kind='pro'); self.app.stock_set(1); self.act('lot', units='2', price='221000', vat='800')
        name, data = self.app.sales_xlsx({'range': 'week'}); z = zipfile.ZipFile(io.BytesIO(data)); self.assertEqual(re.findall(r'sheet name="([^"]+)"', z.read('xl/workbook.xml').decode()), ['Đơn tính doanh thu', 'Đơn hủy và trả hàng', 'Tổng hợp', 'Thu từ app', 'Chi phí khác', 'Nhập hàng'])
        self.assertIn(str(349000 - 31727 - 221000 - 1000 + 5000), z.read('xl/worksheets/sheet3.xml').decode()); self.assertIn('<f>SUM(G2:G2)</f><v>442000</v>', z.read('xl/worksheets/sheet6.xml').decode())
        try: import openpyxl
        except ImportError: return
        self.assertEqual(openpyxl.load_workbook(io.BytesIO(data))['Tổng hợp']['D9'].value, 349000 - 31727 - 221000 - 1000 + 5000)


if __name__ == '__main__':
    unittest.main()
