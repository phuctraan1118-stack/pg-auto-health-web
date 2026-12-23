"""Buyer mails: required address, retries, state on the order page and the send button."""
import time, unittest
from unittest.mock import patch
import pgah_mail as pm
import pgah_shop as shop
import test_ghtk

ORDER = dict(name='Khách', phone='0912345678', province='Tây Ninh', ward='Xã Bến Lức', address='14 Đường 7', qty=1, method='bank', agree=True, expected_amount=349000)


class MailTests(test_ghtk.GhtkTests):
    def setUp(self):
        super().setUp(); self.app.cfg.notify_email = 'shop@b.vn'; self.broken = set()
        def deliver(subject, text, body, to, reply_to=None):
            if to in self.broken: raise OSError('smtp down')
            self.mails.append((to, subject, reply_to))
        self.app.deliver_message = deliver
    def to(self): return [m[0] for m in self.mails]
    def row_of(self, code, kind):
        with self.app.store.connect() as db: return db.execute('SELECT * FROM mail_log WHERE code=? AND kind=?', (code, kind)).fetchone()
    def page(self, code): return self.app.admin_orders_page({'open': code})
    def later(self, seconds):
        with patch.object(pm.time, 'time', return_value=time.time() + seconds): self.app.mail_once()

    def test_email_is_required(self):
        for bad in ({}, {'email': ''}, {'email': '  '}, {'email': 'x@y'}):
            st, res = self.app.create_order({**ORDER, **bad}, 'x'); self.assertEqual(st, 422); self.assertIn('mail', res['fields']['email'])
        self.assertEqual(self.app.create_order({**ORDER, 'email': 'k@x.vn'}, 'x')[0], 201)
    def test_paid_order_mails_once(self):
        c = self.app.create_order({**ORDER, 'email': 'k@x.vn'}, 'x')[1]['code']; self.app.notify_paid(c); self.assertEqual(self.mails, [])   # not paid yet
        for i in (1, 1, 2): self.app.handle_sepay('Apikey k', dict(id=i, transferType='in', transferAmount=349000, content=c))
        end = time.time() + 5
        while len(self.mails) < 2 and time.time() < end: time.sleep(.01)
        time.sleep(.1); self.app.notify_paid(c); self.app.mail_once(); self.later(9e9)
        self.assertEqual(sorted(self.to()), ['k@x.vn', 'shop@b.vn']); self.assertIn(('shop@b.vn', 'k@x.vn'), [(m[0], m[2]) for m in self.mails])
        self.assertIn('Đã gửi', self.page(c)); self.assertNotIn('<b>k@x.vn', self.page(c))
    def test_shop_failure_does_not_hold_the_buyer_and_retry(self):
        c = self.order(); self.broken = {'shop@b.vn'}; self.app.notify_paid(c); self.assertEqual(self.to(), ['k@x.vn'])
        self.later(30); self.assertEqual(self.to(), ['k@x.vn']); self.broken = set(); self.later(61); self.assertEqual(self.to(), ['k@x.vn', 'shop@b.vn'])
    def test_buyer_failure_is_shown_retried_and_given_up(self):
        c = self.order(); self.broken = {'k@x.vn'}; self.app.notify_paid(c); self.assertIn('Đang chờ gửi lại', self.page(c)); t = 0
        for wait in pm.RETRY_SECONDS: t += wait + 5; self.later(t)
        self.assertIsNone(self.row_of(c, 'paid')['next_at']); self.assertIn('Đã thôi gửi lại', self.page(c)); self.later(9e9); self.assertEqual(self.row_of(c, 'paid')['tries'], 8)
        msg = self.app.admin_ship_action('mail', {'code': c, 'kind': 'paid', 'email': 'k@x.vn'}, {})[0]; self.assertIn('chưa gửi được', msg)
        msg = self.app.admin_ship_action('mail', {'code': c, 'kind': 'paid', 'email': ' moi@x.vn '}, {})[0]; self.assertIn('đã gửi mail xác nhận đơn tới moi@x.vn', msg)
        self.assertEqual((self.row(c)['email'], self.to()[-1]), ('moi@x.vn', 'moi@x.vn'))
        for kw in (dict(kind='shop', email='a@b.vn'), dict(kind='paid', email='x'), dict(kind='shipped', email='a@b.vn')):
            self.assertNotIn('đã gửi', self.app.admin_ship_action('mail', {'code': c, **kw}, {})[0])
    def test_shipped_mail(self):
        c = self.order(); self.broken = {'k@x.vn'}; self.assertTrue(self.app.ship_create(c)[0]); time.sleep(.1); self.assertIn('Đang chờ gửi lại', self.page(c))
        self.broken = set(); self.later(61); self.assertIn('vận đơn', self.mails[-1][1]); n = len(self.mails); self.app._mail_shipped(c); time.sleep(.1); self.assertEqual(len(self.mails), n)
        d = self.order(); self.broken = {'k@x.vn'}; self.app.ship_create(d); time.sleep(.1); self.app.ship_cancel(d); self.broken = set(); self.later(61)
        self.assertEqual(len(self.mails), n); self.app.ship_create(d); time.sleep(.1); self.assertEqual(len(self.mails), n + 1)
    def test_delivered_mail(self):
        now = pm.now_iso(); c = self.order(); self.app.ship_create(c); time.sleep(.1); L = self.row(c)['ship_label']; self.mails.clear()
        self.hook(L, 5, now); self.app.mail_once(); self.assertEqual(self.mails, []); self.assertIn('Sẽ tự gửi lúc', self.page(c))
        self.hook(L, 9, now); self.later(1900); self.assertEqual(self.mails, []); self.assertIsNone(self.row_of(c, 'delivered'))        # taken back
        self.hook(L, 5, now); self.hook(L, 5, now); self.later(1900); self.assertEqual(self.to(), ['k@x.vn']); self.assertIn('đã giao thành công', self.mails[0][1])
        self.hook(L, 6, now); self.hook(L, 9, now); self.hook(L, 5, now); self.later(9e5); self.assertEqual(len(self.mails), 1)        # told once
        self.assertIn('đã gửi mail đã giao hàng', self.app.admin_ship_action('mail', {'code': c, 'kind': 'delivered', 'email': 'k@x.vn'}, {})[0]); self.assertEqual(len(self.mails), 2)
    def test_delivered_mail_not_sent(self):
        now = pm.now_iso(); a, b, d = self.order(email=''), self.order(), self.order()
        for c in (a, b, d): self.app.ship_create(c)
        time.sleep(.1); self.mails.clear(); self.hook(self.row(a)['ship_label'], 5, now); self.hook(self.row(b)['ship_label'], 5, '2026-12-01T10:00:00+07:00')
        self.app.set_fulfilment(d, 'done'); self.later(9e5); self.assertEqual(self.mails, []); self.assertIn('Gửi ngay', self.page(d))
        self.assertIn('chưa có mail', self.app.admin_ship_action('mail', {'code': self.order(), 'kind': 'delivered', 'email': 'k@x.vn'}, {})[0])
    def test_delivered_text(self):
        c = self.order(name='<b>Lan', qty=2); s, text, body = pm.pgah_email.delivered_email(self.row(c), self.app.cfg)
        for want in (c, 'Kết nối OBD', '30 ngày', '7 ngày', '0845 646 648', 'x2'): self.assertIn(want, text); self.assertIn(want, body)
        self.assertNotIn('<b>Lan', body); self.assertIn('&lt;b&gt;Lan', body)
    def test_older_orders(self):
        a, b = self.order(notified=1), self.order(email='', notified=1); self.assertIn('<span class="ok">Đã gửi.', self.page(a)); self.assertIn('không để lại email', self.page(b))
        self.assertIn('đã gửi', self.app.admin_ship_action('mail', {'code': b, 'kind': 'paid', 'email': 'b@x.vn'}, {})[0]); self.assertNotIn('Mail cho khách', self.page(self.order(status='pending')))
    def test_worker_only_picks_up_new_orders(self):
        self.order(paid_at='2026-12-01T10:00:00+07:00'); c = self.order(paid_at='2099-01-01T00:00:00+07:00', email='new@x.vn'); self.app.start_mail()
        end = time.time() + 5
        while len(self.mails) < 2 and time.time() < end: time.sleep(.01)
        time.sleep(.1); self.assertEqual(sorted(self.to()), ['new@x.vn', 'shop@b.vn'])
    def test_not_set_up(self):
        self.app.cfg.smtp_host = ''; c = self.order(); self.app.notify_paid(c); self.assertEqual(self.row(c)['notified'], 0)
        self.assertIn('chưa cài', self.app.admin_ship_action('mail', {'code': c, 'kind': 'paid', 'email': 'a@b.vn'}, {})[0])


for name in [n for n in dir(test_ghtk.GhtkTests) if n.startswith('test_')]: setattr(MailTests, name, None)

if __name__ == '__main__':
    unittest.main()
