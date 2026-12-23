"""Changing the receiving account from the admin."""
import json, os, re, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
import pgah_bank
import pgah_shop as shop

NEW = dict(bank='Vietcombank', account='0123 456.789', holder='Công ty  Phạm Gia', enabled='1')


class BankTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.env = patch.dict(os.environ, {'DB_PATH': str(Path(self.tmp.name) / 'o.db'), 'SHOP_OPEN': '1', 'SHIPPING_FEE_VND': '0', 'PRICE_INCLUDES_VAT': '1',
            'SEPAY_API_KEY': 'k', 'SEPAY_BANK': 'MBBANK', 'SEPAY_ACCOUNT': '111122223333', 'SEPAY_HOLDER': 'CU', 'SMTP_HOST': 'h', 'SMTP_FROM': 'a@b.vn', 'NOTIFY_EMAIL': 'shop@b.vn'})
        self.env.start(); self.app = self.boot()
    def boot(self):
        app = shop.App(shop.Config()); self.mails = []
        app.deliver_message = lambda s, t, h, to: self.mails.append((to, s, t)); return app
    def tearDown(self): self.env.stop(); self.tmp.cleanup()
    def otp(self): return re.search(r'Mã xác nhận: (\d{6})', self.mails[-1][2]).group(1)
    def buy(self): return self.app.create_order(dict(name='Khách', phone='0901234567', email='k@example.com', province='Tây Ninh', ward='Bến Lức', address='14 Đường 7', qty=1, method='bank', agree=True, expected_amount=349000), 'x')

    def test_change_needs_code_then_applies_and_survives_restart(self):
        self.assertTrue(self.app.bank_start(NEW)[0]); self.assertEqual(self.mails[0][0], 'shop@b.vn')
        self.assertEqual(self.app.cfg.sepay_dest[1], '111122223333'); page = self.app.admin_bank_page()
        self.assertIn('chưa áp dụng', page); self.assertNotIn(self.otp(), page)
        code = self.otp(); self.assertTrue(self.app.bank_confirm(code)[0]); self.assertFalse(self.app.bank_confirm(code)[0])
        want = ('Vietcombank', '0123456789', 'CÔNG TY PHẠM GIA', True); self.assertEqual(self.app.cfg.sepay_dest, want)
        b = self.buy()[1]['bank']; self.assertEqual((b['name'], b['account']), want[:2]); self.assertIn('acc=0123456789&bank=Vietcombank', b['qr_url'])
        self.assertIn('111122223333', self.mails[-1][2]); self.assertIn('Lịch sử thay đổi', self.app.admin_bank_page())
        self.assertEqual(self.boot().cfg.sepay_dest, want)
    def test_wrong_codes_and_expiry(self):
        self.app.bank_start(NEW); bad = '000000' if self.otp() != '000000' else '111111'; good = self.otp()
        for _ in range(5): self.assertFalse(self.app.bank_confirm(bad)[0])
        self.assertFalse(self.app.bank_confirm(good)[0])
        self.app.bank_start(NEW); good = self.otp()
        with patch.object(pgah_bank.time, 'time', return_value=time.time() + 601): self.assertFalse(self.app.bank_confirm(good)[0])
        self.app.bank_start(NEW); good = self.otp(); self.app.bank_cancel(); self.assertFalse(self.app.bank_confirm(good)[0])
        self.assertEqual(self.app.cfg.sepay_dest[1], '111122223333')
    def test_code_belongs_to_latest_request(self):
        self.app.bank_start(NEW); first = self.otp(); self.app.bank_start(dict(NEW, account='999988887777'))
        if first != self.otp(): self.assertFalse(self.app.bank_confirm(first)[0])
        self.app.bank_confirm(self.otp()); self.assertEqual(self.app.cfg.sepay_dest[1], '999988887777')
    def test_invalid_limit_and_mail_failure(self):
        for bad in (dict(bank='Lạ'), dict(account='12<3'), dict(holder='')): self.assertFalse(self.app.bank_start(dict(NEW, **bad))[0])
        self.assertEqual(self.mails, [])
        def boom(*a, **k): raise OSError
        ok, self.app.deliver_message = self.app.deliver_message, boom; self.assertFalse(self.app.bank_start(NEW)[0]); self.assertIsNone(self.app.bank_waiting())
        self.app.deliver_message = ok
        self.assertEqual([self.app.bank_start(NEW)[0] for _ in range(5)], [True] * 4 + [False])
        self.app.cfg.notify_email = ''; self.assertIn('chưa cấu hình email', self.app.bank_start(NEW)[1])
    def test_turn_off_keeps_existing_orders_payable(self):
        _, o = self.buy(); self.app.bank_start(dict(bank='MBBank', account='111122223333', holder='CU')); self.app.bank_confirm(self.otp())
        self.assertEqual(self.app.product()['payment'], []); self.assertFalse(self.app.product()['open'])
        self.assertIn('bank', self.app.status(o['code'])[1]); self.app.notify_paid = lambda c: None
        self.app.handle_sepay('Apikey k', dict(id=1, transferType='in', transferAmount=349000, content=o['code'], accountNumber='111122223333'))
        self.assertEqual(self.app.status(o['code'])[1]['status'], 'paid'); self.assertIn('gần nhất lúc', self.app.admin_bank_page())


if __name__ == '__main__':
    unittest.main()
