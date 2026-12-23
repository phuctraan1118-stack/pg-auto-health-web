"""Paid orders are reported to the owner's Telegram bot, without buyer details."""
import os, tempfile, time, unittest
from pathlib import Path
from unittest.mock import patch
import fake_telegram
import pgah_shop as shop
import pgah_telegram as tg


class TelegramTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(); self.srv, self.fake = fake_telegram.start()
        self.env = patch.dict(os.environ, {'DB_PATH': str(Path(self.tmp.name) / 'o.db'), 'SHOP_OPEN': '1', 'SHIPPING_FEE_VND': '0', 'PRICE_INCLUDES_VAT': '1',
            'SEPAY_API_KEY': 'k', 'SEPAY_BANK': 'MBBANK', 'SEPAY_ACCOUNT': '111122223333', 'TELEGRAM_BOT_TOKEN': fake_telegram.TOKEN, 'TELEGRAM_CHAT_ID': '42',
            'TELEGRAM_ENDPOINT': f'http://127.0.0.1:{self.srv.server_port}'})
        self.env.start(); self.app = shop.App(shop.Config())
    def tearDown(self): self.env.stop(); self.srv.shutdown(); self.srv.server_close(); self.tmp.cleanup()
    def buy(self): return self.app.create_order(dict(name='Khách Bí Mật', phone='0901234567', email='bimat@example.com', province='Tây Ninh', ward='Xã Bến Lức', address='14 Đường 7', qty=1, method='bank', agree=True, expected_amount=349000), 'x')[1]['code']
    def pay(self, code, id=1): self.app.handle_sepay('Apikey k', dict(id=id, transferType='in', transferAmount=349000, content=code))
    def wait(self, n):
        end = time.time() + 5
        while len(self.fake['sent']) < n and time.time() < end: time.sleep(.02)

    def test_paid_order_is_reported_once_without_buyer_details(self):
        self.app.start_telegram(); code = self.buy(); time.sleep(.2); self.assertEqual(self.fake['sent'], [])
        self.pay(code); self.wait(1); self.pay(code); self.pay(code, 2); self.app.notify_paid(code); time.sleep(.3)
        self.assertEqual(len(self.fake['sent']), 1); m = self.fake['sent'][0]; text = str(m)
        for want in (code, '1 bộ', '349.000đ', 'chuyển khoản', 'Tây Ninh', '/api/shop/admin?open=' + code): self.assertIn(want, text)
        for secret in ('Bí Mật', '0901234567', '14 Đường 7', 'Bến Lức', 'bimat'): self.assertNotIn(secret, text)
        self.assertIn('Đã báo', self.app.admin_telegram_page())
    def test_failure_is_retried_then_given_up(self):
        code = self.buy(); self.pay(code); self.fake['fail'] = 500; now = time.time()
        self.app.telegram_once(); self.app.telegram_once()
        self.assertIn('Sẽ gửi lại', self.app.admin_telegram_page())
        with patch.object(tg.time, 'time', return_value=now + 61): self.fake['fail'] = 0; self.app.telegram_once()
        self.assertEqual(len(self.fake['sent']), 1)
        b = self.buy(); self.pay(b, 2); self.fake['fail'] = 403
        for i in range(9):
            with patch.object(tg.time, 'time', return_value=now + 4000 * i): self.app.telegram_once()
        page = self.app.admin_telegram_page(); self.assertIn('Đã thôi gửi lại', page); self.assertIn('chưa được bấm Start', page)
    def test_old_orders_and_missing_setup(self):
        code = self.buy(); self.pay(code)
        with self.app.store.connect() as db: db.execute("UPDATE orders SET paid_at='2026-12-01T10:00:00+07:00'")
        self.app.telegram_once(); self.assertEqual(self.fake['sent'], [])
        self.app.cfg.tg_token = 'bad'; self.assertIn('không nhận mã bot', self.app.telegram_test())
        self.app.cfg.tg_token = ''; self.assertIn('Chưa nối', self.app.telegram_test()); self.assertIn('Chưa nối', self.app.admin_telegram_page())
    def test_unreachable_never_leaks_token(self):
        self.app.cfg.tg_endpoint = 'http://127.0.0.1:1'; self.assertNotIn(fake_telegram.TOKEN, self.app.telegram_test())
        self.app.cfg.tg_endpoint = self.app.cfg.tg_endpoint + ' x'; self.assertNotIn(fake_telegram.TOKEN, self.app.telegram_test())


if __name__ == '__main__':
    unittest.main()
