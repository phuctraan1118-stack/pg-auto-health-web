"""python3 test_moi_nhom_zalo.py : dữ liệu mẫu và máy chủ mail giả."""
import os
import pathlib
import sys
import tempfile
import unittest
from unittest import mock

HERE = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent)]
import moi_nhom_zalo as m
import pgah_shop


class Invite(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        d = self.dir.name
        self.db = os.path.join(d, 'orders.db')
        store = pgah_shop.Store(self.db)
        rows = [('PG1', 'An', 'an@x.vn', 'paid', 'done'), ('PG2', 'An mới', 'AN@x.vn', 'paid', 'new'), ('PG3', 'Bình', 'binh@x.vn', 'cod', 'shipped'),
                ('PG4', 'Chờ', 'cho@x.vn', 'pending', 'new'), ('PG5', 'Hủy', 'huy@x.vn', 'paid', 'cancelled'), ('PG6', 'Hoàn', 'hoan@x.vn', 'paid', 'returned'),
                ('PG7', 'Không mail', None, 'cod', 'new'), ('PG8', 'Chủ shop', 'Shop@x.vn', 'paid', 'done'), ('PG9', 'Hỏng', 'hong@x', 'paid', 'done')]
        with store.connect() as db:
            for i, (code, name, email, status, ful) in enumerate(rows):
                db.execute('INSERT INTO orders(code,created_at,updated_at,status,fulfilment,sku,qty,unit_price,shipping_fee,amount,name,phone,email,address,province)'
                           " VALUES(?,?,?,?,?,'s',1,1,0,1,?,'0912345678',?,'a','b')", (code, f'2026-12-2{i}', '', status, ful, name, email))
        self.env = os.path.join(d, 'env')
        pathlib.Path(self.env).write_text(f'# x\nDB_PATH={self.db}\nSMTP_HOST=h\nSMTP_FROM="PG <a@x.vn>"\nNOTIFY_EMAIL=shop@x.vn\n')
        self.qr = os.path.join(d, 'qr.png')
        pathlib.Path(self.qr).write_bytes(b'\x89PNG')
        self.sent = []

    def run_it(self, *answers, bad=()):
        def send(env, msg):
            if msg['To'] in bad:
                raise OSError('x')
            self.sent.append(msg)
        self.sent.clear()
        it = iter(answers)
        with mock.patch.object(m, 'send', send), mock.patch('builtins.print'):
            return m.main(['--env', self.env, '--link', 'https://zalo.me/g/thu', '--qr', self.qr], ask=lambda _: next(it), pause=0)

    def to(self):
        return [x['To'] for x in self.sent]

    def test_only_buyers_once_each(self):
        self.assertEqual(self.run_it('', 'gui'), 0)
        self.assertEqual(self.to(), ['shop@x.vn', 'binh@x.vn', 'AN@x.vn'])
        self.run_it()
        self.assertEqual(self.to(), [])

    def test_nothing_without_confirmation(self):
        self.run_it('', '')
        self.assertEqual(self.to(), ['shop@x.vn'])
        with self.assertRaises(SystemExit):
            self.run_it('9')
        self.assertEqual(self.to(), ['shop@x.vn'])

    def test_exclude_and_retry(self):
        self.assertEqual(self.run_it('1', 'GUI', bad=('AN@x.vn',)), 1)
        self.assertEqual(self.to(), ['shop@x.vn'])
        self.run_it('1', 'GUI')
        self.assertEqual(self.to(), ['shop@x.vn', 'AN@x.vn'])

    def test_failed_sample_stops(self):
        with self.assertRaises(SystemExit):
            self.run_it('', 'GUI', bad=('shop@x.vn',))
        self.assertEqual(self.to(), [])

    def test_message(self):
        msg = m.build(m.read_env(self.env), 'a@x.vn', '<b>An', 'https://zalo.me/g/thu', b'\x89PNG')
        self.assertEqual(msg['From'], 'PG <a@x.vn>')
        html = msg.get_body(('html',)).get_content()
        self.assertIn('&lt;b&gt;An', html)
        self.assertIn('cid:nhom-zalo-qr', html)
        self.assertIn(b'Content-ID: <nhom-zalo-qr>', bytes(msg))
        self.assertIn('https://zalo.me/g/thu', msg.get_body(('plain',)).get_content())


if __name__ == '__main__':
    unittest.main()
