#!/usr/bin/env python3
"""PG Auto Health shop service: orders + MoMo / SePay payment for pgautohealth.com.

Runs behind nginx at /api/shop/ (proxy_pass http://127.0.0.1:8790; keeps the
/api/shop/ prefix). Python 3.9+ standard library only. All secrets come from
the environment (systemd EnvironmentFile), never from this repository.

Endpoints
  GET  /api/shop/health                 liveness
  GET  /api/shop/product                price, shipping fee, open/closed
  POST /api/shop/orders                 create order + MoMo payment link
  GET  /api/shop/orders/<code>          payment status (no personal data)
  POST /api/shop/momo/ipn               MoMo server-to-server result (IPN)
  POST /api/shop/sepay/webhook          SePay bank-transfer notification
  GET  /api/shop/admin                  order list (HTTP Basic auth)
  POST /api/shop/admin/orders/<code>    set fulfilment status (Basic auth)
"""
import base64
import contextlib
import hashlib
import hmac
import html
import json
import logging
import os
import re
import secrets
import smtplib
import sqlite3
import threading
import time
import urllib.error
import urllib.request
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VN = timezone(timedelta(hours=7))
PREFIX = '/api/shop'
log = logging.getLogger('pgah-shop')


def env(name, default=''):
    return os.environ.get(name, default).strip()


def env_int(name, default):
    try:
        return int(env(name, str(default)))
    except ValueError:
        return default


class Config:
    def __init__(self):
        self.port = env_int('LISTEN_PORT', 8790)
        self.db_path = env('DB_PATH', '/var/lib/pgah-shop/orders.db')
        self.public_base = env('PUBLIC_BASE', 'https://pgautohealth.com').rstrip('/')
        self.shop_open = env('SHOP_OPEN', '0') == '1'
        self.sku = env('PRODUCT_SKU', 'PGAH-ELM327-BT')
        self.product_name = env('PRODUCT_NAME', 'Bộ OBD-II ELM327 Bluetooth PG Auto Health')
        self.price = env_int('PRICE_VND', 349000)
        # Empty SHIPPING_FEE_VND keeps the shop closed: a fee must be chosen.
        fee = env('SHIPPING_FEE_VND')
        self.shipping_fee = int(fee) if fee.isdigit() else None
        self.max_qty = env_int('MAX_QTY', 5)
        self.momo_endpoint = env('MOMO_ENDPOINT', 'https://test-payment.momo.vn').rstrip('/')
        self.momo_partner = env('MOMO_PARTNER_CODE')
        self.momo_access = env('MOMO_ACCESS_KEY')
        self.momo_secret = env('MOMO_SECRET_KEY')
        self.momo_request_type = env('MOMO_REQUEST_TYPE', 'payWithMethod')
        self.momo_lang = env('MOMO_LANG', 'vi')
        self.momo_timeout = env_int('MOMO_TIMEOUT_S', 30)
        # SePay: bank transfer with VietQR; SePay calls our webhook when money arrives.
        self.sepay_api_key = env('SEPAY_API_KEY')
        self.sepay_bank = env('SEPAY_BANK')          # e.g. MBBank, Vietcombank, ACB
        self.sepay_account = env('SEPAY_ACCOUNT')    # account (or virtual account) number
        self.sepay_holder = env('SEPAY_HOLDER')      # account holder name, shown to buyers
        self.sepay_qr_base = env('SEPAY_QR_BASE', 'https://qr.sepay.vn/img')
        self.smtp_host = env('SMTP_HOST')
        self.smtp_port = env_int('SMTP_PORT', 465)
        self.smtp_user = env('SMTP_USER')
        self.smtp_password = env('SMTP_PASSWORD')
        self.smtp_from = env('SMTP_FROM') or self.smtp_user
        self.notify_email = env('NOTIFY_EMAIL')
        self.admin_password = env('ADMIN_PASSWORD')
        self.order_limit_per_hour = env_int('ORDER_LIMIT_PER_IP_HOUR', 8)

    @property
    def momo_ready(self):
        return bool(self.momo_partner and self.momo_access and self.momo_secret)

    @property
    def sepay_ready(self):
        return bool(self.sepay_api_key and self.sepay_bank and self.sepay_account)

    @property
    def methods(self):
        return [m for m, ok in (('momo', self.momo_ready), ('bank', self.sepay_ready)) if ok]

    @property
    def accepting(self):
        return self.shop_open and bool(self.methods) and self.shipping_fee is not None


SCHEMA = """
CREATE TABLE IF NOT EXISTS orders (
  code TEXT PRIMARY KEY,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  status TEXT NOT NULL,            -- pending | paid | failed | expired
  fulfilment TEXT NOT NULL DEFAULT 'new',  -- new | shipped | done | cancelled
  sku TEXT NOT NULL,
  qty INTEGER NOT NULL,
  unit_price INTEGER NOT NULL,
  shipping_fee INTEGER NOT NULL,
  amount INTEGER NOT NULL,
  name TEXT NOT NULL,
  phone TEXT NOT NULL,
  email TEXT,
  address TEXT NOT NULL,
  ward TEXT,
  district TEXT,
  province TEXT NOT NULL,
  note TEXT,
  ip TEXT,
  method TEXT NOT NULL DEFAULT 'momo',  -- momo | bank
  momo_request_id TEXT,
  momo_pay_url TEXT,
  momo_trans_id TEXT,
  momo_result_code INTEGER,
  momo_message TEXT,
  momo_pay_type TEXT,
  last_query_at REAL DEFAULT 0,
  notified INTEGER NOT NULL DEFAULT 0
);
CREATE TABLE IF NOT EXISTS bank_tx (
  id TEXT PRIMARY KEY,             -- SePay transaction id (dedup)
  at TEXT NOT NULL,
  code TEXT,
  amount INTEGER,
  payload TEXT
);
CREATE TABLE IF NOT EXISTS events (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  at TEXT NOT NULL,
  code TEXT,
  kind TEXT NOT NULL,
  detail TEXT
);
"""


def now_iso():
    return datetime.now(VN).isoformat(timespec='seconds')


class Store:
    def __init__(self, path):
        self.path = path
        folder = os.path.dirname(path)
        if folder:
            os.makedirs(folder, exist_ok=True)
        with self.connect() as db:
            db.executescript(SCHEMA)
            columns = {r['name'] for r in db.execute('PRAGMA table_info(orders)')}
            if 'method' not in columns:
                db.execute("ALTER TABLE orders ADD COLUMN method TEXT NOT NULL DEFAULT 'momo'")

    @contextlib.contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA journal_mode=WAL')
            with db:
                yield db
        finally:
            db.close()

    def event(self, db, code, kind, detail=None):
        if detail is not None and not isinstance(detail, str):
            detail = json.dumps(detail, ensure_ascii=False)
        db.execute('INSERT INTO events(at,code,kind,detail) VALUES(?,?,?,?)',
                   (now_iso(), code, kind, detail))


# ---------------------------------------------------------------- MoMo

def momo_sign(secret, raw):
    return hmac.new(secret.encode(), raw.encode(), hashlib.sha256).hexdigest()


def raw_string(fields, keys):
    return '&'.join(f'{k}={fields.get(k, "")}' for k in keys)


CREATE_KEYS = ('accessKey', 'amount', 'extraData', 'ipnUrl', 'orderId', 'orderInfo',
               'partnerCode', 'redirectUrl', 'requestId', 'requestType')
IPN_KEYS = ('accessKey', 'amount', 'extraData', 'message', 'orderId', 'orderInfo',
            'orderType', 'partnerCode', 'payType', 'requestId', 'responseTime',
            'resultCode', 'transId')
QUERY_KEYS = ('accessKey', 'orderId', 'partnerCode', 'requestId')


class MoMo:
    def __init__(self, cfg):
        self.cfg = cfg

    def _post(self, path, body):
        data = json.dumps(body).encode()
        req = urllib.request.Request(self.cfg.momo_endpoint + path, data=data,
                                     headers={'Content-Type': 'application/json'})
        try:
            with urllib.request.urlopen(req, timeout=self.cfg.momo_timeout) as resp:
                return json.loads(resp.read().decode())
        except urllib.error.HTTPError as err:
            text = err.read().decode(errors='replace')[:500]
            try:
                return json.loads(text)
            except ValueError:
                raise RuntimeError(f'MoMo HTTP {err.code}: {text}') from None

    def create(self, order_id, request_id, amount, info):
        c = self.cfg
        fields = {
            'accessKey': c.momo_access,
            'amount': str(amount),
            'extraData': '',
            'ipnUrl': f'{c.public_base}{PREFIX}/momo/ipn',
            'orderId': order_id,
            'orderInfo': info,
            'partnerCode': c.momo_partner,
            'redirectUrl': f'{c.public_base}/vi/mua/ket-qua.html',
            'requestId': request_id,
            'requestType': c.momo_request_type,
        }
        body = {k: v for k, v in fields.items() if k != 'accessKey'}
        body.update(amount=amount, lang=c.momo_lang, autoCapture=True,
                    storeName='PG Auto Health', orderExpireTime=30,
                    signature=momo_sign(c.momo_secret, raw_string(fields, CREATE_KEYS)))
        return self._post('/v2/gateway/api/create', body)

    def query(self, order_id):
        c = self.cfg
        request_id = f'{order_id}-q{int(time.time())}'
        fields = {'accessKey': c.momo_access, 'orderId': order_id,
                  'partnerCode': c.momo_partner, 'requestId': request_id}
        body = {'partnerCode': c.momo_partner, 'requestId': request_id,
                'orderId': order_id, 'lang': c.momo_lang,
                'signature': momo_sign(c.momo_secret, raw_string(fields, QUERY_KEYS))}
        return self._post('/v2/gateway/api/query', body)

    def verify_ipn(self, payload):
        fields = {k: payload.get(k, '') for k in IPN_KEYS if k != 'accessKey'}
        fields['accessKey'] = self.cfg.momo_access
        fields = {k: ('' if v is None else str(v)) for k, v in fields.items()}
        expected = momo_sign(self.cfg.momo_secret, raw_string(fields, IPN_KEYS))
        return hmac.compare_digest(expected, str(payload.get('signature', '')))


# ---------------------------------------------------------------- helpers

PHONE_RE = re.compile(r'^(?:\+?84|0)(?:3|5|7|8|9)\d{8}$')
EMAIL_RE = re.compile(r'^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,}$')
# Order code: PG + 8 digits, matching SePay's payment-code rule (prefix PG, 6-8 digits).
# The older PG + yymmdd + 6 letters/digits form is still accepted for existing orders.
CODE_RE = re.compile(r'^PG(?:[1-9]\d{7}|\d{6}[A-Z2-9]{6})$')
CODE_IN_TEXT = re.compile(r'PG\s?([1-9]\d{7})(?!\d)|PG\s?(\d{6})\s?([A-Z2-9]{6})(?![A-Z0-9])', re.I)


def new_code():
    return 'PG' + str(secrets.randbelow(90000000) + 10000000)


def code_from_text(text):
    match = CODE_IN_TEXT.search(text or '')
    if not match:
        return None
    if match.group(1):
        return 'PG' + match.group(1)
    return 'PG' + match.group(2) + match.group(3).upper()


def clean(value, limit):
    value = '' if value is None else str(value)
    value = re.sub(r'[\x00-\x1f\x7f]', ' ', value)
    return re.sub(r'\s+', ' ', value).strip()[:limit]


def validate_order(data, cfg):
    errors = {}
    name = clean(data.get('name'), 80)
    phone = re.sub(r'[\s.\-()]', '', clean(data.get('phone'), 20))
    email = clean(data.get('email'), 254)
    address = clean(data.get('address'), 200)
    ward = clean(data.get('ward'), 80)
    district = clean(data.get('district'), 80)
    province = clean(data.get('province'), 80)
    note = clean(data.get('note'), 500)
    try:
        qty = int(data.get('qty', 1))
    except (TypeError, ValueError):
        qty = 0
    if len(name) < 2:
        errors['name'] = 'Nhập họ tên người nhận.'
    if not PHONE_RE.match(phone):
        errors['phone'] = 'Số điện thoại Việt Nam chưa đúng.'
    if email and not EMAIL_RE.match(email):
        errors['email'] = 'Email chưa đúng.'
    if len(address) < 5:
        errors['address'] = 'Nhập số nhà, tên đường.'
    if len(province) < 2:
        errors['province'] = 'Chọn tỉnh/thành phố.'
    if not 1 <= qty <= cfg.max_qty:
        errors['qty'] = f'Số lượng từ 1 đến {cfg.max_qty}.'
    if data.get('agree') not in (True, 'on', '1', 1):
        errors['agree'] = 'Cần đồng ý chính sách bán hàng.'
    method = data.get('method') or 'momo'
    if method not in cfg.methods:
        errors['method'] = 'Chọn phương thức thanh toán.'
    return errors, dict(method=method, name=name, phone=phone, email=email, address=address,
                        ward=ward, district=district, province=province,
                        note=note, qty=qty)


def money(n):
    return f'{n:,}'.replace(',', '.') + 'đ'


# ---------------------------------------------------------------- app

class App:
    def __init__(self, cfg):
        self.cfg = cfg
        self.store = Store(cfg.db_path)
        self.momo = MoMo(cfg)
        self.hits = {}
        self.lock = threading.Lock()

    # rate limit for order creation, per client IP
    def allow(self, ip):
        cutoff = time.time() - 3600
        with self.lock:
            stamps = [t for t in self.hits.get(ip, []) if t > cutoff]
            if len(stamps) >= self.cfg.order_limit_per_hour:
                self.hits[ip] = stamps
                return False
            stamps.append(time.time())
            self.hits[ip] = stamps
            if len(self.hits) > 5000:
                self.hits = {k: v for k, v in self.hits.items() if v and v[-1] > cutoff}
            return True

    def product(self):
        c = self.cfg
        return {
            'sku': c.sku, 'name': c.product_name, 'price': c.price,
            'shipping_fee': c.shipping_fee, 'max_qty': c.max_qty,
            'open': c.accepting, 'payment': c.methods, 'currency': 'VND',
        }

    def create_order(self, data, ip):
        c = self.cfg
        if not c.accepting:
            return 503, {'error': 'closed', 'message': 'Cửa hàng đang tạm ngưng nhận đơn online.'}
        if data.get('website'):  # honeypot field, hidden from people
            return 400, {'error': 'invalid'}
        errors, order = validate_order(data, c)
        if errors:
            return 422, {'error': 'validation', 'fields': errors}
        if not self.allow(ip):
            return 429, {'error': 'rate_limited', 'message': 'Bạn đặt quá nhiều đơn. Vui lòng thử lại sau.'}
        amount = order['qty'] * c.price + c.shipping_fee
        stamp = now_iso()
        with self.store.connect() as db:
            code = new_code()
            while db.execute('SELECT 1 FROM orders WHERE code=?', (code,)).fetchone():
                code = new_code()
            db.execute(
                'INSERT INTO orders(code,created_at,updated_at,status,sku,qty,unit_price,'
                'shipping_fee,amount,name,phone,email,address,ward,district,province,note,ip,'
                'momo_request_id,method) VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                (code, stamp, stamp, 'pending', c.sku, order['qty'], c.price, c.shipping_fee,
                 amount, order['name'], order['phone'], order['email'], order['address'],
                 order['ward'], order['district'], order['province'], order['note'], ip, code,
                 order['method']))
            self.store.event(db, code, 'created', {'amount': amount, 'qty': order['qty'],
                                                   'method': order['method']})
        if order['method'] == 'bank':
            return 201, dict({'code': code, 'amount': amount, 'method': 'bank'}, **self.bank_info(code, amount))
        info = f'PG Auto Health ELM327 x{order["qty"]} - {code}'
        try:
            result = self.momo.create(code, code, amount, info)
        except Exception as exc:  # network or MoMo error
            log.exception('momo create failed for %s', code)
            self._set_failed(code, None, f'create error: {exc}')
            return 502, {'error': 'gateway', 'message': 'Chưa tạo được thanh toán MoMo. Vui lòng thử lại.'}
        pay_url = result.get('payUrl')
        if result.get('resultCode') != 0 or not pay_url:
            self._set_failed(code, result.get('resultCode'), result.get('message'))
            return 502, {'error': 'gateway', 'message': 'MoMo từ chối tạo thanh toán. Vui lòng thử lại.',
                         'detail': result.get('message')}
        with self.store.connect() as db:
            db.execute('UPDATE orders SET momo_pay_url=?, updated_at=? WHERE code=?',
                       (pay_url, now_iso(), code))
            self.store.event(db, code, 'momo_created', {'resultCode': 0})
        return 201, {'code': code, 'amount': amount, 'method': 'momo', 'pay_url': pay_url}

    # ------------------------------------------------------------ SePay
    def bank_info(self, code, amount):
        from urllib.parse import urlencode
        c = self.cfg
        qr = c.sepay_qr_base + '?' + urlencode({'acc': c.sepay_account, 'bank': c.sepay_bank,
                                                 'amount': amount, 'des': code, 'template': 'compact'})
        return {'bank': {'name': c.sepay_bank, 'account': c.sepay_account, 'holder': c.sepay_holder,
                         'content': code, 'qr_url': qr}}

    def handle_sepay(self, auth_header, payload):
        key = self.cfg.sepay_api_key
        expected = f'Apikey {key}'
        if not key or not hmac.compare_digest((auth_header or '').strip(), expected):
            log.warning('SePay webhook rejected: bad API key')
            return 401, {'success': False}
        tx_id = clean(payload.get('id'), 40)
        try:
            amount = int(payload.get('transferAmount') or 0)
        except (TypeError, ValueError):
            amount = 0
        text = ' '.join(clean(payload.get(k), 300) for k in ('code', 'content', 'description'))
        code = code_from_text(text)
        if not tx_id:
            return 400, {'success': False}
        with self.store.connect() as db:
            if db.execute('SELECT 1 FROM bank_tx WHERE id=?', (tx_id,)).fetchone():
                return 200, {'success': True}  # already processed
            db.execute('INSERT INTO bank_tx(id,at,code,amount,payload) VALUES(?,?,?,?,?)',
                       (tx_id, now_iso(), code, amount, json.dumps(payload, ensure_ascii=False)[:4000]))
            if payload.get('transferType') != 'in' or not code:
                self.store.event(db, code, 'bank_unmatched', {'id': tx_id, 'amount': amount})
                return 200, {'success': True}
            row = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if row is None:
                self.store.event(db, code, 'bank_unknown_order', {'id': tx_id, 'amount': amount})
                return 200, {'success': True}
            paid_total = db.execute('SELECT COALESCE(SUM(amount),0) FROM bank_tx WHERE code=?',
                                    (code,)).fetchone()[0]
            self.store.event(db, code, 'bank_in', {'id': tx_id, 'amount': amount, 'total': paid_total,
                                                   'ref': payload.get('referenceCode')})
            newly_paid = False
            if paid_total >= row['amount'] and row['status'] != 'paid':
                db.execute("UPDATE orders SET status='paid', momo_trans_id=?, momo_pay_type='bank',"
                           " momo_message=?, updated_at=? WHERE code=?",
                           (clean(payload.get('referenceCode') or tx_id, 40),
                            f'SePay {clean(payload.get("gateway"), 40)}', now_iso(), code))
                newly_paid = True
        if newly_paid:
            threading.Thread(target=self.notify_paid, args=(code,), daemon=True).start()
        return 200, {'success': True}

    def _set_failed(self, code, result_code, message):
        with self.store.connect() as db:
            db.execute("UPDATE orders SET status='failed', momo_result_code=?, momo_message=?,"
                       " updated_at=? WHERE code=? AND status='pending'",
                       (result_code, clean(message, 300), now_iso(), code))
            self.store.event(db, code, 'failed', {'resultCode': result_code, 'message': message})

    def apply_result(self, code, payload, source):
        """Apply a MoMo payment result (from IPN or query). Idempotent."""
        result_code = payload.get('resultCode')
        try:
            result_code = int(result_code)
        except (TypeError, ValueError):
            return False
        with self.store.connect() as db:
            row = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if row is None:
                return False
            try:
                amount = int(payload.get('amount'))
            except (TypeError, ValueError):
                amount = None
            if result_code == 0 and amount != row['amount']:
                self.store.event(db, code, 'amount_mismatch', {'source': source, 'amount': amount})
                return False
            self.store.event(db, code, source, {k: payload.get(k) for k in
                                                ('resultCode', 'message', 'transId', 'payType', 'amount')})
            if row['status'] == 'paid':
                return True
            if result_code == 0:
                db.execute("UPDATE orders SET status='paid', momo_trans_id=?, momo_result_code=0,"
                           " momo_message=?, momo_pay_type=?, updated_at=? WHERE code=?",
                           (clean(payload.get('transId'), 40), clean(payload.get('message'), 300),
                            clean(payload.get('payType'), 30), now_iso(), code))
                paid = True
            elif result_code in (1000, 7000, 7002, 9000):
                # 1000: waiting for user, 7000/7002: processing, 9000: authorised
                paid = False
            else:
                db.execute("UPDATE orders SET status=?, momo_result_code=?, momo_message=?,"
                           " updated_at=? WHERE code=? AND status='pending'",
                           ('expired' if result_code == 1005 else 'failed', result_code,
                            clean(payload.get('message'), 300), now_iso(), code))
                paid = False
        if paid:
            threading.Thread(target=self.notify_paid, args=(code,), daemon=True).start()
        return True

    def handle_ipn(self, payload):
        c = self.cfg
        if payload.get('partnerCode') != c.momo_partner or not self.momo.verify_ipn(payload):
            log.warning('IPN rejected: bad signature or partner for %s', payload.get('orderId'))
            with self.store.connect() as db:
                self.store.event(db, clean(payload.get('orderId'), 40), 'ipn_bad_signature')
            return 400
        code = str(payload.get('orderId', ''))
        if not self.apply_result(code, payload, 'ipn'):
            return 400
        return 204

    def status(self, code):
        if not CODE_RE.match(code):
            return 404, {'error': 'not_found'}
        with self.store.connect() as db:
            row = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if row is None:
                return 404, {'error': 'not_found'}
            stale = (row['status'] == 'pending' and row['method'] == 'momo'
                     and time.time() - row['last_query_at'] > 8)
            if stale:
                db.execute('UPDATE orders SET last_query_at=? WHERE code=?', (time.time(), code))
        if stale and self.cfg.momo_ready:
            try:
                self.apply_result(code, self.momo.query(code), 'query')
            except Exception:
                log.exception('momo query failed for %s', code)
            with self.store.connect() as db:
                row = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
        result = {'code': row['code'], 'status': row['status'], 'amount': row['amount'],
                  'qty': row['qty'], 'method': row['method'], 'created_at': row['created_at']}
        if row['method'] == 'bank' and row['status'] == 'pending' and self.cfg.sepay_ready:
            result.update(self.bank_info(row['code'], row['amount']))
        return 200, result

    # ------------------------------------------------------------ email
    def notify_paid(self, code):
        c = self.cfg
        if not (c.smtp_host and c.smtp_from):
            return
        with self.store.connect() as db:
            row = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if row is None or row['notified']:
                return
            db.execute('UPDATE orders SET notified=1 WHERE code=?', (code,))
        lines = [
            f'Mã đơn: {row["code"]}',
            f'Sản phẩm: {c.product_name} x{row["qty"]}',
            f'Tổng thanh toán: {money(row["amount"])} (đã gồm phí vận chuyển {money(row["shipping_fee"])})',
            f'Thanh toán: {"chuyển khoản (SePay)" if row["method"] == "bank" else "MoMo"}, mã giao dịch {row["momo_trans_id"]}',
            '',
            f'Người nhận: {row["name"]}',
            f'Điện thoại: {row["phone"]}',
            f'Địa chỉ: {", ".join(x for x in (row["address"], row["ward"], row["district"], row["province"]) if x)}',
            f'Ghi chú: {row["note"] or "-"}',
        ]
        messages = []
        if c.notify_email:
            shop = EmailMessage()
            shop['Subject'] = f'[PG Auto Health] Đơn mới đã thanh toán {row["code"]}'
            shop['To'] = c.notify_email
            shop.set_content('\n'.join(lines))
            messages.append(shop)
        if row['email']:
            buyer = EmailMessage()
            buyer['Subject'] = f'PG Auto Health: đã nhận thanh toán đơn {row["code"]}'
            buyer['To'] = row['email']
            if c.notify_email:
                buyer['Reply-To'] = c.notify_email
            buyer.set_content('Cảm ơn bạn đã mua hàng tại pgautohealth.com.\n\n' + '\n'.join(lines)
                              + '\n\nShop sẽ liên hệ khi giao hàng. Chính sách bán hàng: '
                              + f'{c.public_base}/vi/chinh-sach-ban-hang.html\n')
            messages.append(buyer)
        try:
            smtp_cls = smtplib.SMTP_SSL if c.smtp_port == 465 else smtplib.SMTP
            with smtp_cls(c.smtp_host, c.smtp_port, timeout=20) as smtp:
                if smtp_cls is smtplib.SMTP:
                    smtp.starttls()
                if c.smtp_user:
                    smtp.login(c.smtp_user, c.smtp_password)
                for msg in messages:
                    msg['From'] = c.smtp_from
                    smtp.send_message(msg)
        except Exception:
            log.exception('email failed for %s', code)
            with self.store.connect() as db:
                db.execute('UPDATE orders SET notified=0 WHERE code=?', (code,))

    # ------------------------------------------------------------ admin
    def admin_ok(self, header):
        if not self.cfg.admin_password or not header or not header.startswith('Basic '):
            return False
        try:
            user, _, password = base64.b64decode(header[6:]).decode().partition(':')
        except Exception:
            return False
        return user == 'admin' and hmac.compare_digest(password, self.cfg.admin_password)

    def admin_page(self, status_filter):
        with self.store.connect() as db:
            if status_filter in ('pending', 'paid', 'failed', 'expired'):
                rows = db.execute('SELECT * FROM orders WHERE status=? ORDER BY created_at DESC LIMIT 300',
                                  (status_filter,)).fetchall()
            else:
                rows = db.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 300').fetchall()
        e = html.escape
        body = []
        for r in rows:
            addr = ', '.join(x for x in (r['address'], r['ward'], r['district'], r['province']) if x)
            options = ''.join(f'<option{" selected" if r["fulfilment"] == f else ""}>{f}</option>'
                              for f in ('new', 'shipped', 'done', 'cancelled'))
            body.append(
                f'<tr class="{e(r["status"])}"><td>{e(r["code"])}<br><small>{e(r["created_at"])}</small></td>'
                f'<td>{e(r["status"])} · {e(r["method"])}<br><small>{e(r["momo_trans_id"] or "")}</small></td>'
                f'<td>{r["qty"]}</td><td>{money(r["amount"])}</td>'
                f'<td>{e(r["name"])}<br>{e(r["phone"])}<br><small>{e(r["email"] or "")}</small></td>'
                f'<td>{e(addr)}<br><small>{e(r["note"] or "")}</small></td>'
                f'<td><form method="post" action="{PREFIX}/admin/orders/{e(r["code"])}">'
                f'<select name="fulfilment">{options}</select> <button>Lưu</button></form></td></tr>')
        return ('<!doctype html><meta charset="utf-8"><meta name="robots" content="noindex">'
                '<title>Đơn hàng PG Auto Health</title><style>body{font:14px system-ui;margin:20px}'
                'table{border-collapse:collapse;width:100%}td,th{border:1px solid #ccc;padding:6px;'
                'vertical-align:top;text-align:left}tr.paid{background:#eaffea}tr.failed,tr.expired'
                '{color:#888}</style><h1>Đơn hàng</h1><p><a href="?">Tất cả</a> · <a href="?status=paid">'
                'Đã thanh toán</a> · <a href="?status=pending">Chờ thanh toán</a></p><table><tr><th>Mã</th>'
                '<th>Thanh toán</th><th>SL</th><th>Tổng</th><th>Người nhận</th><th>Địa chỉ</th>'
                '<th>Giao hàng</th></tr>' + ''.join(body) + '</table>')

    def set_fulfilment(self, code, value):
        if value not in ('new', 'shipped', 'done', 'cancelled') or not CODE_RE.match(code):
            return False
        with self.store.connect() as db:
            cur = db.execute('UPDATE orders SET fulfilment=?, updated_at=? WHERE code=?',
                             (value, now_iso(), code))
            self.store.event(db, code, 'fulfilment', value)
            return cur.rowcount == 1


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version = 'pgah-shop'
        sys_version = ''

        def log_message(self, fmt, *args):
            log.info('%s %s', self.client_ip(), fmt % args)

        def client_ip(self):
            return self.headers.get('X-Real-IP') or self.client_address[0]

        def send(self, status, payload=None, content_type='application/json; charset=utf-8', extra=None):
            body = b''
            if payload is not None:
                body = payload if isinstance(payload, bytes) else (
                    payload.encode() if isinstance(payload, str)
                    else json.dumps(payload, ensure_ascii=False).encode())
            self.send_response(status)
            if body:
                self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', 'no-store')
            self.send_header('X-Content-Type-Options', 'nosniff')
            for key, value in (extra or {}).items():
                self.send_header(key, value)
            self.end_headers()
            if body and self.command != 'HEAD':
                self.wfile.write(body)

        def read_body(self, limit=16384):
            length = int(self.headers.get('Content-Length') or 0)
            if length > limit:
                raise ValueError('too large')
            return self.rfile.read(length) if length else b''

        def path_only(self):
            return self.path.split('?', 1)[0]

        def query(self):
            from urllib.parse import parse_qs, urlsplit
            return {k: v[0] for k, v in parse_qs(urlsplit(self.path).query).items()}

        def do_GET(self):
            path = self.path_only()
            if path == f'{PREFIX}/health':
                return self.send(200, {'ok': True, 'open': app.cfg.accepting})
            if path == f'{PREFIX}/product':
                return self.send(200, app.product())
            if path.startswith(f'{PREFIX}/orders/'):
                status, payload = app.status(path.rsplit('/', 1)[1])
                return self.send(status, payload)
            if path in (f'{PREFIX}/admin', f'{PREFIX}/admin/'):
                if not app.admin_ok(self.headers.get('Authorization')):
                    return self.send(401, 'Unauthorized', 'text/plain; charset=utf-8',
                                     {'WWW-Authenticate': 'Basic realm="pgah-shop"'})
                page = app.admin_page(self.query().get('status'))
                return self.send(200, page, 'text/html; charset=utf-8')
            return self.send(404, {'error': 'not_found'})

        def do_POST(self):
            path = self.path_only()
            try:
                raw = self.read_body()
            except ValueError:
                return self.send(413, {'error': 'too_large'})
            if path == f'{PREFIX}/orders':
                try:
                    data = json.loads(raw.decode() or '{}')
                    assert isinstance(data, dict)
                except Exception:
                    return self.send(400, {'error': 'invalid_json'})
                status, payload = app.create_order(data, self.client_ip())
                return self.send(status, payload)
            if path == f'{PREFIX}/momo/ipn':
                try:
                    payload = json.loads(raw.decode())
                    assert isinstance(payload, dict)
                except Exception:
                    return self.send(400, {'error': 'invalid_json'})
                return self.send(app.handle_ipn(payload))
            if path == f'{PREFIX}/sepay/webhook':
                try:
                    payload = json.loads(raw.decode())
                    assert isinstance(payload, dict)
                except Exception:
                    return self.send(400, {'success': False})
                status, body = app.handle_sepay(self.headers.get('Authorization'), payload)
                return self.send(status, body)
            if path.startswith(f'{PREFIX}/admin/orders/'):
                if not app.admin_ok(self.headers.get('Authorization')):
                    return self.send(401, 'Unauthorized', 'text/plain; charset=utf-8',
                                     {'WWW-Authenticate': 'Basic realm="pgah-shop"'})
                from urllib.parse import parse_qs
                form = {k: v[0] for k, v in parse_qs(raw.decode()).items()}
                ok = app.set_fulfilment(path.rsplit('/', 1)[1], form.get('fulfilment', ''))
                return self.send(303 if ok else 400, None, extra={'Location': f'{PREFIX}/admin'})
            return self.send(404, {'error': 'not_found'})

    return Handler


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    cfg = Config()
    app = App(cfg)
    server = ThreadingHTTPServer(('127.0.0.1', cfg.port), make_handler(app))
    log.info('pgah-shop on 127.0.0.1:%s open=%s methods=%s momo_endpoint=%s', cfg.port,
             cfg.accepting, ','.join(cfg.methods) or '-', cfg.momo_endpoint)
    server.serve_forever()


if __name__ == '__main__':
    main()
