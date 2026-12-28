"""KOL admin page, revenue page and Excel export."""
import io, os, tempfile, unittest, zipfile
from datetime import date, datetime, timedelta
from pathlib import Path
from unittest.mock import patch
import pgah_kol, pgah_sales
import pgah_shop as shop

NOW = datetime.now(shop.VN)


class KolAdminTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'DB_PATH': str(Path(self.tmp.name) / 'o.db'), 'SHOP_OPEN': '1', 'PRICE_INCLUDES_VAT': '1'})
        self.env.start(); self.app = shop.App(shop.Config()); self.app.kol_welcome = lambda k: None; self.n = 0
        self.app.admin_kol_action('add', dict(name='Nguyễn <b>Hùng', phone='0912345678', email='k@example.com', code='HUNG', channel='javascript:alert(1)'))
        self.id = str(self.row()['id'])
    def tearDown(self): self.env.stop(); self.tmp.cleanup()
    def row(self):
        with self.app.store.connect() as db: return db.execute("SELECT * FROM kols WHERE code='HUNG'").fetchone()
    def order(self, qty=1, days=0, state='new', kol='HUNG', done=None, fee=None):
        self.n += 1; at = (NOW - timedelta(days=days)).isoformat(timespec='seconds'); disc = 17450 * qty if kol else 0; amount = 349000 * qty - disc
        v = dict(code=f'PG{self.n:08d}', created_at=at, updated_at=at, status='paid', fulfilment=state, sku='S', qty=qty, unit_price=349000, shipping_fee=0, amount=amount,
                 discount_amount=disc, vat_amount=round(amount / 11), vat_included=1, name='x', phone='0901234567', address='a', province='p', method='bank', kol_code=kol, paid_at=at,
                 done_at=(NOW - timedelta(days=done)).isoformat() if done is not None else None, ship_fee=fee)
        with self.app.store.connect() as db: db.execute(f'INSERT INTO orders({",".join(v)}) VALUES({",".join("?" * len(v))})', list(v.values()))
    def act(self, a, **f): return self.app.admin_kol_action(a, dict(f, id=self.id))

    def test_page_payout_and_bank(self):
        self.order(2, 20, 'done', done=10); self.order(1, 5, 'done', done=3); self.order(3, 1); self.order(1, 9, 'returned', done=8)
        page = self.app.admin_kol_page({'open': self.id})
        for want in ('Cần trả 99.465đ', '149.198đ, 3 bộ', '49.733đ, 1 bộ', 'Nhập tài khoản nhận tiền'): self.assertIn(want, page)
        self.assertNotIn('<b>Hùng', page); self.assertNotIn('href="javascript', page)
        self.assertIsNotNone(self.act('bank', bank='Lạ', account='1', holder='')); self.assertIsNone(self.act('bank', bank='MBBank', account='0123 4567', holder='Nguyễn Hùng'))
        page = self.app.admin_kol_page({'open': self.id}); self.assertIn('acc=01234567&amp;bank=MBBank&amp;amount=99465', page)
        self.assertIn('Chỉ còn cần trả', self.act('payout', amount='994.650')); self.assertIsNone(self.act('payout', amount='99.465', note='T12'))
        page = self.app.admin_kol_page({'open': self.id}); self.assertIn('Chưa có hoa hồng nào cần trả', page); self.assertIn('Lịch sử đã trả', page); self.assertNotIn('Ghi nhận đã trả', page)
        with self.app.store.connect() as db: db.execute("UPDATE orders SET fulfilment='returned'")
        self.assertIn('Đã trả dư 99.465đ', self.app.admin_kol_page({'open': self.id, 'tab': 'active'}))
    def test_pending_first_and_bad_query(self):
        self.app.kol_register(dict(name='Trần B', phone='0987654321', email='b@example.com', channel='https://t.co/b', agree=True), 'ip')
        page = self.app.admin_kol_page({'open': '2'}); self.assertIn('Duyệt và gửi email mã', page); self.assertIn('href="https://t.co/b"', page)
        for q in ({'open': 'x', 'tab': 'zz'}, {'new': '1'}, {'msg': '<i>'}): self.assertNotIn('<i>', self.app.admin_kol_page(q))
    def test_next_pay_day(self):
        for a, b in (((2026, 12, 22), (2026, 12, 22)), ((2026, 12, 23), (2027, 1, 22)), ((2026, 1, 31), (2026, 2, 22))): self.assertEqual(pgah_kol.next_pay_day(date(*a)), date(*b))
    def test_profit_uses_the_price_of_each_day(self):
        self.order(2, 0, kol=None, fee=30000); self.order(1, 5, kol=None); self.order(1, 1, 'returned', kol=None, fee=20000)
        page = self.app.admin_sales_page({}); self.assertIn('Còn lại sau các khoản trừ', page); self.assertNotIn('>Lãi<', page)
        for bad in ('', '0', '-5', 'x', '1,5'): self.assertIn('Nhập giá nhập', self.app.sales_cost_action({'cost': bad, 'since': str(NOW.date())}))
        self.assertIn('Chọn ngày', self.app.sales_cost_action({'cost': '5', 'since': 'x'})); self.assertEqual(self.app.unit_costs(), [])
        old, new = NOW.date() - timedelta(days=30), NOW.date() - timedelta(days=2)
        self.app.sales_cost_action({'cost': '150.000', 'since': str(old)}); self.app.sales_cost_action({'cost': '180.000đ', 'since': str(new)})
        rest = 1047000 - round(698000 / 11) - round(349000 / 11) - 50000 - 2 * 180000 - 150000
        page = self.app.admin_sales_page({'msg': '<x>'}); self.assertNotIn('<x>', page)
        for want in ('−510.000đ', shop.money(rest), '<span>Lãi</span>', 'Tiền nhập</th>'): self.assertIn(want, page)
        self.assertIn('Giá nhập một bộ: 180.000đ', self.app.admin_money_page({'t': 'kho'}))
        self.assertEqual(pgah_sales.cost_on(self.app.unit_costs(), old - timedelta(days=400)), 150000)
        z = zipfile.ZipFile(io.BytesIO(self.app.sales_xlsx({})[1])); s1, s2 = (z.read(f'xl/worksheets/sheet{i}.xml').decode() for i in (1, 2))
        self.assertIn('<f>SUM(M2:M3)</f><v>510000</v>', s1); self.assertIn('<f>SUM(N2:N3)</f>', s1); self.assertNotIn('Lãi', s2)
        self.app.sales_cost_action({'drop': '1', 'since': str(new)}); self.assertEqual(self.app.unit_costs(), [[str(old), 150000]])
    def test_periods_compared(self):
        e = pgah_sales.earlier; d = date
        self.assertEqual(e(d(2026, 3, 1), d(2026, 3, 31), 'month'), (d(2026, 2, 1), d(2026, 2, 28)))
        self.assertEqual(e(d(2026, 12, 1), d(2026, 12, 26), 'month'), (d(2026, 11, 1), d(2026, 11, 26)))
        self.assertEqual(e(d(2026, 2, 1), d(2026, 2, 28), 'last'), (d(2026, 1, 1), d(2026, 1, 31)))
        self.assertEqual(e(d(2028, 1, 1), d(2028, 2, 29), 'year'), (d(2027, 1, 1), d(2027, 2, 28)))
        self.assertEqual(e(d(2026, 1, 5), d(2026, 1, 5), 'today'), (d(2026, 1, 4), d(2026, 1, 4)))
        self.assertEqual(e(d(2026, 1, 1), d(2026, 1, 10), 'custom'), (d(2025, 12, 22), d(2025, 12, 31)))
        self.assertEqual(len(pgah_sales.periods(d(2026, 1, 31), d(2026, 12, 26), True)), 12)
        for q in ({}, {'range': 'today'}, {'range': 'year'}, {'from': '2026-01-01', 'to': '2026-01-01'}): self.assertIn('Chưa có đơn nào', self.app.admin_sales_page(q))
    def test_sales_page_and_excel(self):
        self.order(2, 0, 'done', done=0, fee=30000); self.order(1, 2, kol=None); self.order(1, 1, 'returned', fee=20000); self.order(5, 40, kol=None)
        page = self.app.admin_sales_page({})
        rest = 1012100 - round(663100 / 11) - round(349000 / 11) - 50000 - 99465
        for want in ('1.012.100đ', '<span>Số đơn</span><b>2</b>', '<span>Số bộ</span><b>3</b>', '−50.000đ', '−99.465đ', shop.money(rest), 'Không tính 1 đơn'): self.assertIn(want, page)
        self.assertIn('<span>Số bộ</span><b>8</b>', self.app.admin_sales_page({'from': str(NOW.date() - timedelta(days=90)), 'to': str(NOW.date())}))
        self.app.admin_sales_page({'from': 'x', 'to': '<'}); self.app.admin_sales_page({'range': 'last'})
        name, data = self.app.sales_xlsx({}); self.assertTrue(name.endswith('.xlsx')); z = zipfile.ZipFile(io.BytesIO(data)); self.assertIsNone(z.testzip())
        s1, s2 = (z.read(f'xl/worksheets/sheet{i}.xml').decode() for i in (1, 2)); self.assertIn('<f>SUM(D2:D3)</f><v>1012100</v>', s1); self.assertIn('Trả hàng', s2); self.assertNotIn('PG00000003', s1)
        try: import openpyxl
        except ImportError: return
        ws = openpyxl.load_workbook(io.BytesIO(data)).worksheets[0]; self.assertEqual((ws['A2'].value, ws['B2'].value.date(), ws['C4'].value), ('PG00000002', NOW.date() - timedelta(days=2), '=SUM(C2:C3)'))
    def test_dashboard_stages(self):
        self.order(2, 40, 'done', done=30); self.order(1, 20, 'done', done=10); self.order(1, 5, 'done', done=3); self.order(3, 1)
        self.act('bank', bank='MBBank', account='01234567', holder='A B'); self.act('payout', amount='99465')
        d = self.app.kol_dashboard(self.row()['token'])[1]
        self.assertEqual(d['stages'], {'moving': [149198, 3], 'window': [49733, 1], 'due': [49733, 1], 'paid': [99465, 2]})
        self.assertEqual([o['state'] for o in d['orders']], ['waiting', 'waiting', 'eligible', 'paid']); self.assertEqual(d['bank'], 'MBBank, số cuối 4567')
    def test_send_link_again(self):
        sent = []; self.app.send_mail = lambda *a: sent.append(a); self.app.cfg.smtp_host = self.app.cfg.smtp_from = 'x'
        with patch.object(shop.threading, 'Thread', lambda target, args, daemon: type('T', (), {'start': lambda s: target(*args)})()):
            yes, no = self.app.kol_send_link({'email': 'K@example.com'}, 'a'), self.app.kol_send_link({'email': 'la@example.com'}, 'a')
            self.app.kol_send_link({'email': 'k@example.com'}, 'b')
        self.assertEqual(yes, no); self.assertEqual(len(sent), 1); self.assertEqual(sent[0][0], 'k@example.com'); self.assertIn(self.row()['token'], sent[0][2])
        self.assertEqual(self.app.kol_send_link({'email': 'x'}, 'a')[0], 422)
        self.assertEqual([self.app.kol_send_link({'email': 'z@z.vn'}, 'c')[0] for _ in range(9)][-1], 429)
        self.app.cfg.smtp_host = ''; self.assertEqual(self.app.kol_send_link({'email': 'k@example.com'}, 'd')[0], 503)
    def test_empty_export(self):
        self.app.admin_sales_page({'range': 'year'}); self.assertTrue(self.app.sales_xlsx({'range': 'month'})[1])


if __name__ == '__main__':
    unittest.main()
