"""Paging of the order and KOL lists."""
import re, unittest
import pgah_pages as pp
import test_ghtk
from pgah_admin import now_iso


class PagesTests(test_ghtk.GhtkTests):
    def fill(self, n):
        with self.app.store.connect() as db:
            for i in range(n):
                o = {'code': f'PG{i:08d}', 'created_at': f'2026-12-{1 + i // 100:02d}T10:{i % 100 // 2:02d}:{i % 2:02d}+07:00', 'updated_at': now_iso(), 'status': 'paid', 'method': 'bank', 'qty': 1, 'unit_price': 349000,
                     'shipping_fee': 0, 'amount': 349000, 'name': f'Khách {i}', 'phone': '0900000000', 'province': 'Huế', 'ward': 'Phú Xuân', 'address': '1 Lê Lợi', 'fulfilment': 'done'}
                known = {r['name']: r for r in db.execute('PRAGMA table_info(orders)')}
                for name, r in known.items():
                    if r['notnull'] and r['dflt_value'] is None and name not in o: o[name] = 0 if 'INT' in r['type'] or 'REAL' in r['type'] else 'x'
                o = {k: v for k, v in o.items() if k in known}
                db.execute(f'INSERT INTO orders({",".join(o)}) VALUES({",".join("?" * len(o))})', tuple(o.values()))
                db.execute("INSERT INTO kols(created_at,name,phone,email,status,source,token) VALUES(?,?,?,?,'pending','web',?)", (now_iso(), f'KOL {i}', f'09{i:08d}', f'k{i}@example.com', f't{i}'))
    def codes(self, **q): return re.findall(r'<td class="hs code">(PG\d+)<', self.app.admin_orders_page({'tab': 'done', **q}))
    def test_every_order_is_on_exactly_one_page(self):
        self.fill(230); seen = [c for n in range(1, 11) for c in self.codes(page=str(n))]
        self.assertEqual(len(seen), 230); self.assertEqual(len(set(seen)), 230); self.assertEqual(self.codes(page='99'), self.codes(page='10')); self.assertEqual(self.codes(page='x'), self.codes())
        page = self.app.admin_orders_page({'tab': 'done', 'page': '5'}); self.assertIn('101 đến 125 trong 230 đơn', page); self.assertIn('tab=done&amp;page=6', page); self.assertIn('page=5&amp;open=', page)
        one = self.app.admin_orders_page({'tab': 'done', 'page': '8', 'open': seen[180]}); self.assertIn(seen[180], one); self.assertRegex(one, r'class="back" href="[^"]*page=8')
        found = self.app.admin_orders_page({'q': 'Khách', 'page': '2'}); self.assertIn('26 đến 50 trong 230 đơn', found); self.assertIn('q=Kh%C3%A1ch&amp;page=3', found)
    def test_kols(self):
        self.fill(30); page = self.app.admin_kol_page({'tab': 'pending', 'page': '2'}); self.assertIn('26 đến 30 trong 30 KOL', page); self.assertEqual(page.count('Xem và duyệt'), 5)
        self.assertIn('26 đến 30 trong', self.app.admin_kol_page({'tab': 'pending', 'open': '1'}))
    def test_bar(self):
        self.assertEqual(pp.bar(1, 0, 'đơn', str), ''); self.assertNotIn('<a', pp.bar(1, 25, 'đơn', str)); self.assertIn('25 đơn', pp.bar(1, 25, 'đơn', str))
        self.assertEqual(re.sub('<[^>]+>', ' ', pp.bar(6, 300, 'đơn', str)).split()[6:], ['Trước', '1', '…', '5', '6', '7', '…', '12', 'Sau'])


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_') and n not in vars(PagesTests)]: setattr(PagesTests, name, None)
if __name__ == '__main__': unittest.main()
