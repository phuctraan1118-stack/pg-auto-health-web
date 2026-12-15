"""Tests for pgah_shop with a fake MoMo gateway. Run: python3 -m unittest test_shop"""
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import pgah_shop as shop

SECRET = 'test-secret-key'
ACCESS = 'test-access-key'
PARTNER = 'TESTPARTNER'


class FakeMoMo(BaseHTTPRequestHandler):
    created = {}
    query_result = {'resultCode': 1000, 'message': 'waiting'}

    def log_message(self, *args):
        pass

    def do_POST(self):
        body = json.loads(self.rfile.read(int(self.headers['Content-Length'])))
        if self.path == '/v2/gateway/api/create':
            fields = {k: str(body.get(k, '')) for k in shop.CREATE_KEYS if k != 'accessKey'}
            fields['accessKey'] = ACCESS
            ok = shop.momo_sign(SECRET, shop.raw_string(fields, shop.CREATE_KEYS)) == body['signature']
            FakeMoMo.created[body['orderId']] = body
            reply = ({'resultCode': 0, 'payUrl': 'https://pay.example/' + body['orderId']}
                     if ok else {'resultCode': 11007, 'message': 'bad signature'})
        elif self.path == '/v2/gateway/api/query':
            fields = {k: str(body.get(k, '')) for k in shop.QUERY_KEYS if k != 'accessKey'}
            fields['accessKey'] = ACCESS
            assert shop.momo_sign(SECRET, shop.raw_string(fields, shop.QUERY_KEYS)) == body['signature']
            order = FakeMoMo.created[body['orderId']]
            reply = dict(FakeMoMo.query_result, orderId=body['orderId'], amount=order['amount'])
        else:
            reply = {'resultCode': 99}
        data = json.dumps(reply).encode()
        self.send_response(200)
        self.send_header('Content-Length', str(len(data)))
        self.end_headers()
        self.wfile.write(data)


def ipn_payload(order_id, amount, result_code=0, secret=SECRET):
    payload = {
        'partnerCode': PARTNER, 'orderId': order_id, 'requestId': order_id,
        'amount': amount, 'orderInfo': 'x', 'orderType': 'momo_wallet', 'transId': 4088878653,
        'resultCode': result_code, 'message': 'Thành công.', 'payType': 'qr',
        'responseTime': 1721720663942, 'extraData': '',
    }
    fields = {k: str(payload.get(k, '')) for k in shop.IPN_KEYS if k != 'accessKey'}
    fields['accessKey'] = ACCESS
    payload['signature'] = shop.momo_sign(secret, shop.raw_string(fields, shop.IPN_KEYS))
    return payload


ORDER = {'name': 'Nguyễn Văn A', 'phone': '0912 345 678', 'email': 'a@example.com',
         'address': '12 Đường Số 3', 'ward': 'Phường 1', 'province': 'TP. Hồ Chí Minh',
         'qty': 2, 'agree': True}


class ShopTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.momo = ThreadingHTTPServer(('127.0.0.1', 0), FakeMoMo)
        threading.Thread(target=cls.momo.serve_forever, daemon=True).start()
        cls.tmp = tempfile.TemporaryDirectory()
        os.environ.update({
            'DB_PATH': os.path.join(cls.tmp.name, 'orders.db'), 'SHOP_OPEN': '1',
            'SHIPPING_FEE_VND': '30000', 'MOMO_ENDPOINT': f'http://127.0.0.1:{cls.momo.server_port}',
            'MOMO_PARTNER_CODE': PARTNER, 'MOMO_ACCESS_KEY': ACCESS, 'MOMO_SECRET_KEY': SECRET,
            'ADMIN_PASSWORD': 'pw', 'SEPAY_API_KEY': 'sepay-key', 'SEPAY_BANK': 'MBBank',
            'SEPAY_ACCOUNT': '0123456789', 'SEPAY_HOLDER': 'CONG TY TEST', 'ORDER_LIMIT_PER_IP_HOUR': '50', 'SMTP_HOST': '',
        })
        cls.app = shop.App(shop.Config())
        cls.server = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(cls.app))
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()
        cls.base = f'http://127.0.0.1:{cls.server.server_port}/api/shop'

    @classmethod
    def tearDownClass(cls):
        for srv in (cls.server, cls.momo):
            srv.shutdown()
            srv.server_close()
        cls.tmp.cleanup()

    def call(self, method, path, body=None, headers=None):
        data = json.dumps(body).encode() if body is not None else None
        req = urllib.request.Request(self.base + path, data=data, method=method,
                                     headers=dict({'Content-Type': 'application/json'}, **(headers or {})))
        try:
            with urllib.request.urlopen(req) as resp:
                raw = resp.read()
                return resp.status, (json.loads(raw) if raw and raw[:1] in b'{[' else raw)
        except urllib.error.HTTPError as err:
            raw = err.read()
            return err.code, (json.loads(raw) if raw and raw[:1] in b'{[' else raw)

    def test_product(self):
        status, data = self.call('GET', '/product')
        self.assertEqual(status, 200)
        self.assertTrue(data['open'])
        self.assertEqual(data['price'], 349000)
        self.assertEqual(data['shipping_fee'], 30000)

    def test_full_payment_flow(self):
        status, data = self.call('POST', '/orders', ORDER)
        self.assertEqual(status, 201, data)
        code = data['code']
        self.assertEqual(data['amount'], 2 * 349000 + 30000)
        self.assertTrue(data['pay_url'].endswith(code))
        sent = FakeMoMo.created[code]
        self.assertEqual(sent['amount'], 728000)
        self.assertTrue(sent['ipnUrl'].endswith('/api/shop/momo/ipn'))
        self.assertTrue(sent['redirectUrl'].endswith('/vi/mua/ket-qua.html'))
        # forged IPN is rejected
        status, _ = self.call('POST', '/momo/ipn', ipn_payload(code, 728000, secret='wrong'))
        self.assertEqual(status, 400)
        # IPN with a different amount is not accepted as paid
        status, _ = self.call('POST', '/momo/ipn', ipn_payload(code, 1000))
        self.assertEqual(status, 400)
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'pending')
        # genuine IPN marks it paid, and replays are harmless
        for _ in range(2):
            status, _ = self.call('POST', '/momo/ipn', ipn_payload(code, 728000))
            self.assertEqual(status, 204)
        status, data = self.call('GET', f'/orders/{code}')
        self.assertEqual((status, data['status']), (200, 'paid'))
        self.assertNotIn('phone', data)
        # a later failure IPN does not undo a payment
        self.call('POST', '/momo/ipn', ipn_payload(code, 728000, result_code=1006))
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'paid')

    def test_status_queries_momo_when_ipn_missing(self):
        status, data = self.call('POST', '/orders', ORDER)
        code = data['code']
        FakeMoMo.query_result = {'resultCode': 0, 'message': 'ok', 'transId': 1, 'payType': 'qr'}
        try:
            status, data = self.call('GET', f'/orders/{code}')
        finally:
            FakeMoMo.query_result = {'resultCode': 1000, 'message': 'waiting'}
        self.assertEqual(data['status'], 'paid')

    def test_user_cancel_marks_failed(self):
        status, data = self.call('POST', '/orders', ORDER)
        code = data['code']
        self.assertEqual(self.call('POST', '/momo/ipn', ipn_payload(code, data['amount'], 1006))[0], 204)
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'failed')

    def test_validation(self):
        bad = dict(ORDER, phone='123', qty=9, agree=False, email='nope')
        status, data = self.call('POST', '/orders', bad)
        self.assertEqual(status, 422)
        self.assertEqual(set(data['fields']), {'phone', 'qty', 'agree', 'email'})

    def test_honeypot(self):
        status, _ = self.call('POST', '/orders', dict(ORDER, website='http://spam'))
        self.assertEqual(status, 400)

    def test_unknown_order(self):
        self.assertEqual(self.call('GET', '/orders/PG261215ZZZZZZ')[0], 404)
        self.assertEqual(self.call('GET', '/orders/PG12345678')[0], 404)
        self.assertEqual(self.call('GET', '/orders/..%2Fetc')[0], 404)

    def test_admin_requires_password(self):
        self.assertEqual(self.call('GET', '/admin')[0], 401)
        import base64
        auth = 'Basic ' + base64.b64encode(b'admin:pw').decode()
        status, page = self.call('GET', '/admin', headers={'Authorization': auth})
        self.assertEqual(status, 200)
        self.assertIn(b'<table>', page)

    def sepay(self, payload, key='sepay-key'):
        return self.call('POST', '/sepay/webhook', payload, headers={'Authorization': f'Apikey {key}'})

    def test_bank_transfer_flow(self):
        self.assertEqual(self.call('GET', '/product')[1]['payment'], ['momo', 'bank'])
        status, data = self.call('POST', '/orders', dict(ORDER, method='bank', qty=1))
        self.assertEqual(status, 201, data)
        code, amount = data['code'], data['amount']
        self.assertEqual(amount, 379000)
        self.assertNotIn('pay_url', data)
        self.assertEqual(data['bank']['content'], code)
        self.assertIn('acc=0123456789', data['bank']['qr_url'])
        self.assertIn(f'amount={amount}', data['bank']['qr_url'])
        status, info = self.call('GET', f'/orders/{code}')
        self.assertEqual((info['status'], info['method']), ('pending', 'bank'))
        self.assertIn('bank', info)
        tx = {'id': 9001, 'gateway': 'MBBank', 'transactionDate': '2026-12-15 14:00:00',
              'accountNumber': '0123456789', 'code': None, 'transferType': 'in',
              'content': f'MBVCB.123.{code} chuyen tien', 'transferAmount': 200000,
              'referenceCode': 'FT1', 'description': ''}
        # wrong key is refused
        self.assertEqual(self.sepay(tx, key='nope')[0], 401)
        # partial payment keeps the order pending
        self.assertEqual(self.sepay(tx), (200, {'success': True}))
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'pending')
        # the same transaction sent again is not counted twice
        self.sepay(tx)
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'pending')
        # the rest arrives
        self.assertEqual(self.sepay(dict(tx, id=9002, transferAmount=179000, referenceCode='FT2'))[0], 200)
        status, info = self.call('GET', f'/orders/{code}')
        self.assertEqual(info['status'], 'paid')
        self.assertNotIn('bank', info)

    def test_bank_outgoing_and_unknown_ignored(self):
        status, data = self.call('POST', '/orders', dict(ORDER, method='bank'))
        code = data['code']
        out = {'id': 9100, 'transferType': 'out', 'content': code, 'transferAmount': 10 ** 7}
        self.assertEqual(self.sepay(out)[0], 200)
        self.assertEqual(self.sepay({'id': 9101, 'transferType': 'in', 'content': 'tien an trua',
                                     'transferAmount': 10 ** 7})[0], 200)
        self.assertEqual(self.call('GET', f'/orders/{code}')[1]['status'], 'pending')

    def test_unknown_method_rejected(self):
        status, data = self.call('POST', '/orders', dict(ORDER, method='cash'))
        self.assertEqual(status, 422)
        self.assertIn('method', data['fields'])

    def test_code_format(self):
        for _ in range(200):
            code = shop.new_code()
            self.assertRegex(code, r'^PG[1-9]\d{7}$')
            self.assertTrue(shop.CODE_RE.match(code))
        self.assertEqual(shop.code_from_text('PG12345678 chuyen tien'), 'PG12345678')
        self.assertEqual(shop.code_from_text('ck pg 12345678'), 'PG12345678')
        self.assertIsNone(shop.code_from_text('PG123456789'))
        self.assertEqual(shop.code_from_text('PG261215 ahqlsf'), 'PG261215AHQLSF')

    def test_paid_order_sends_html_emails(self):
        sent = []

        class FakeSMTP:
            def __init__(self, *a, **k): pass
            def __enter__(self): return self
            def __exit__(self, *a): return False
            def login(self, *a): pass
            def send_message(self, msg): sent.append(msg)

        cfg = self.app.cfg
        saved = (shop.smtplib.SMTP_SSL, cfg.smtp_host, cfg.smtp_from, cfg.notify_email)
        shop.smtplib.SMTP_SSL = FakeSMTP
        cfg.smtp_host, cfg.smtp_from, cfg.notify_email = 'smtp.test', 'PG <don-hang@x.test>', 'shop@x.test'
        try:
            status, data = self.call('POST', '/orders', dict(ORDER, name='Trần <b>Phúc</b>', note='Giao giờ hành chính'))
            code = data['code']
            self.call('POST', '/momo/ipn', ipn_payload(code, data['amount']))
            for _ in range(50):
                if len(sent) == 2:
                    break
                import time; time.sleep(0.05)
        finally:
            shop.smtplib.SMTP_SSL, cfg.smtp_host, cfg.smtp_from, cfg.notify_email = saved
        self.assertEqual(len(sent), 2)
        shop_msg, buyer = sent
        self.assertEqual(buyer['To'], 'a@example.com')
        self.assertIn(code, buyer['Subject'])
        html = buyer.get_body(('html',)).get_content()
        text = buyer.get_body(('plain',)).get_content()
        self.assertIn('Trần &lt;b&gt;Phúc&lt;/b&gt;', html)
        self.assertNotIn('<b>Phúc</b>', html)
        self.assertIn('728.000đ', html)
        self.assertIn('Giao giờ hành chính', text)
        self.assertEqual(shop_msg['Reply-To'], 'a@example.com')

    def test_closed_without_shipping_fee(self):
        saved = self.app.cfg.shipping_fee
        self.app.cfg.shipping_fee = None
        try:
            self.assertFalse(self.call('GET', '/product')[1]['open'])
            self.assertEqual(self.call('POST', '/orders', ORDER)[0], 503)
        finally:
            self.app.cfg.shipping_fee = saved


if __name__ == '__main__':
    unittest.main()
