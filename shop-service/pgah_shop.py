#!/usr/bin/env python3
"""PG Auto Health shop service: orders + MoMo / SePay payment for pgautohealth.com.

Runs behind nginx at /api/shop/ (proxy_pass http://127.0.0.1:8790; keeps the
/api/shop/ prefix). Python 3.9+ standard library only. All secrets come from
the environment (systemd EnvironmentFile), never from this repository.

Endpoints
  GET  /api/shop/health                 liveness
  GET  /api/shop/product                price, shipping fee, open/closed
  GET  /api/shop/wards?q=...            wards by present or old name
  POST /api/shop/orders                 create order + MoMo payment link
  GET  /api/shop/orders/<code>          payment status (no personal data)
  POST /api/shop/momo/ipn               MoMo server-to-server result (IPN)
  POST /api/shop/sepay/webhook          SePay bank-transfer notification
  POST /api/shop/ghtk/webhook?hash=X    GHTK shipment status
  GET  /api/shop/admin                  what needs the owner today, see pgah_home.py; sign-in in pgah_login.py
  GET  /api/shop/admin?tab=...&open=... order queues and detail, see pgah_admin.py
  GET  /api/shop/admin/search?q=...     orders, app accounts and KOLs
  GET  /api/shop/admin/settings         state of every connection
  GET  /api/shop/admin/fees?code=...    GHTK fees of orders for a list (JSON)
  POST /api/shop/admin/parse, /quote    split a pasted message; fee of an order being typed (JSON)
  GET  /api/shop/admin/font/<file>      font of the admin, no sign-in
  GET  /api/shop/admin/new              type in an order (Zalo, phone, COD); POST saves it, see pgah_manual.py
  GET  /api/shop/admin/ship?code=...    review fees of several orders
  POST /api/shop/admin/ship/<action>    create | link | cancel | again | refresh | address | approve | mail | seen
  GET  /api/shop/admin/bank             receiving account; POST start | confirm | cancel
  GET  /api/shop/admin/telegram         order messages to the owner; POST test
  GET  /api/shop/admin/errors           failures sent from the app, /file?code= as text; POST mark
  GET  /api/shop/admin/users            app accounts; POST gift | remove-device | sign-out | lock | unlock
  GET  /api/shop/admin/channels         shared stock count and TikTok Shop products, see pgah_channels.py; POST <action>
  GET  /api/shop/print/next   next label for the printer's Mac (its own secret), POST /api/shop/print/done its result
  GET  /api/shop/admin/channels/tiktok  TikTok sends the owner back here after the consent page
  GET  /api/shop/admin/label/<code>     GHTK label PDF
  POST /api/shop/admin/orders/<code>    set fulfilment status (signed in)
  GET  /api/shop/kol/check?code=X       is a KOL referral code active (public)
  POST /api/shop/kol/register           KOL self-registration, owner approves
  POST /api/shop/kol/link               email the dashboard link to a registered KOL again
  GET  /api/shop/kol/me                 KOL dashboard (header X-KOL-Token)
  GET  /api/shop/admin/kol              KOL list, approvals, commissions, payouts
  POST /api/shop/admin/kol/<action>     add | approve | status | link | payout | bank
"""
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

import pgah_address
import pgah_admin
import pgah_bank
import pgah_channels
import pgah_home
import pgah_kol
import pgah_sales
import pgah_appsales
import pgah_money
import pgah_login
import pgah_mail
import pgah_review
import pgah_telegram
import pgah_errors
import pgah_users
import pgah_manual
import pgah_paste
import pgah_ui
import pgah_email
import pgah_ghtk
import pgah_tiktok
import pgah_ttorder
import pgah_ttship
import pgah_print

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
        self.vat_rate_bps = env_int('VAT_RATE_BPS', 1000)
        if not 0 <= self.vat_rate_bps <= 10000:
            raise ValueError('Invalid VAT_RATE_BPS')
        # 1 = PRICE_VND is the final price with VAT included (owner 22/12/2026); 0 = VAT added on top.
        self.price_includes_vat = env('PRICE_INCLUDES_VAT', '0') == '1'
        self.momo_endpoint = env('MOMO_ENDPOINT', 'https://test-payment.momo.vn').rstrip('/')
        self.momo_partner = env('MOMO_PARTNER_CODE')
        self.momo_access = env('MOMO_ACCESS_KEY')
        self.momo_secret = env('MOMO_SECRET_KEY')
        self.momo_request_type = env('MOMO_REQUEST_TYPE', 'payWithMethod')
        self.momo_lang = env('MOMO_LANG', 'vi')
        self.momo_timeout = env_int('MOMO_TIMEOUT_S', 30)
        # SePay: bank transfer with VietQR; SePay calls our webhook when money arrives.
        self.sepay_api_key = env('SEPAY_API_KEY')
        # (bank, account or virtual account, holder, enabled). Replaced as a whole when the owner
        # changes it in the admin (pgah_bank.py), so a QR never mixes two accounts.
        self.sepay_dest = (env('SEPAY_BANK'), env('SEPAY_ACCOUNT'), env('SEPAY_HOLDER'), True)
        self.sepay_qr_base = env('SEPAY_QR_BASE', 'https://qr.sepay.vn/img')
        self.smtp_host = env('SMTP_HOST')
        self.smtp_port = env_int('SMTP_PORT', 465)
        self.smtp_user = env('SMTP_USER')
        self.smtp_password = env('SMTP_PASSWORD')
        self.smtp_from = env('SMTP_FROM') or self.smtp_user
        self.notify_email = env('NOTIFY_EMAIL')
        self.admin_password = env('ADMIN_PASSWORD')
        self.admin_code = env('ADMIN_LOGIN_CODE', '1') != '0'        # second step of the sign-in, see pgah_login.py
        self.tg_endpoint = env('TELEGRAM_ENDPOINT', 'https://api.telegram.org').rstrip('/')
        self.tg_token = env('TELEGRAM_BOT_TOKEN')
        self.tg_chat = env('TELEGRAM_CHAT_ID')
        self.order_limit_per_hour = env_int('ORDER_LIMIT_PER_IP_HOUR', 8)
        # KOL affiliate programme (owner decision 22/12/2026).
        self.kol_discount_bps = env_int('KOL_DISCOUNT_BPS', 500)     # buyer discount on goods
        self.kol_rate_bps = env_int('KOL_RATE_BPS', 1500)            # units 1..tier-1 per year
        self.kol_rate2_bps = env_int('KOL_RATE2_BPS', 2000)          # unit `tier` onward
        self.kol_tier_unit = env_int('KOL_TIER_UNIT', 500)
        self.kol_hold_days = env_int('KOL_HOLD_DAYS', 7)             # return window after delivery
        # GHTK shipping. Without a token the admin works, but shipments are made by hand.
        self.ghtk_endpoint = env('GHTK_ENDPOINT', 'https://services.giaohangtietkiem.vn').rstrip('/')
        self.ghtk_token = env('GHTK_TOKEN')
        self.ghtk_partner = env('GHTK_PARTNER_CODE')          # shop code, sent as X-Client-Source
        self.ghtk_webhook_secret = env('GHTK_WEBHOOK_SECRET')
        self.ghtk_pick_address_id = env('GHTK_PICK_ADDRESS_ID')
        self.ghtk_pick_name = env('GHTK_PICK_NAME')
        self.ghtk_pick_tel = env('GHTK_PICK_TEL')
        self.ghtk_pick_address = env('GHTK_PICK_ADDRESS')
        self.ghtk_pick_ward = env('GHTK_PICK_WARD')
        self.ghtk_pick_province = env('GHTK_PICK_PROVINCE')
        self.ghtk_transport = env('GHTK_TRANSPORT', 'road')
        # 10 = buyer may inspect, 13 = call the shop when the buyer does not take the parcel
        self.ghtk_tags = [int(t) for t in env('GHTK_TAGS', '10,13').split(',') if t.strip().isdigit()]
        self.ghtk_unit_weight = env_int('GHTK_UNIT_WEIGHT_G', 200)
        self.ghtk_poll_minutes = env_int('GHTK_POLL_MINUTES', 30)
        # The app's account service on the local network, see pgah_users.py.
        self.app_api_url = env('APP_API_URL').rstrip('/')
        self.app_api_key = env('APP_API_KEY')
        self.app_api_cert = env('APP_API_CERT')
        # TikTok Shop, see pgah_tiktok.py. The keys are written by nhap-tiktok.py on the server.
        self.tiktok_app_key = env('TIKTOK_APP_KEY')
        self.tiktok_app_secret = env('TIKTOK_APP_SECRET')
        self.tiktok_service_id = env('TIKTOK_SERVICE_ID')
        self.tiktok_endpoint = env('TIKTOK_ENDPOINT', 'https://open-api.tiktokglobalshop.com').rstrip('/')
        self.tiktok_auth_endpoint = env('TIKTOK_AUTH_ENDPOINT', 'https://auth.tiktok-shops.com').rstrip('/')
        self.tiktok_authorize_url = env('TIKTOK_AUTHORIZE_URL', 'https://services.tiktokshop.com/open/authorize')
        # Sales figures of the app, see pgah_appsales.py. Written by nhap-app.py on the server.
        self.play_package = env('PLAY_PACKAGE', 'vn.phamgia.autohealth')
        self.play_email, self.play_bucket, self.play_key = env('PLAY_SALES_EMAIL'), env('PLAY_SALES_BUCKET'), env('PLAY_SALES_KEY')
        self.play_token_url = env('PLAY_TOKEN_URL', 'https://oauth2.googleapis.com/token')
        self.play_storage_url = env('PLAY_STORAGE_URL', 'https://storage.googleapis.com')
        self.play_api_url = env('PLAY_API_URL', 'https://androidpublisher.googleapis.com')
        self.apple_key_id, self.apple_issuer = env('APPLE_SALES_KEY_ID'), env('APPLE_SALES_ISSUER')
        self.apple_vendor, self.apple_key = env('APPLE_SALES_VENDOR'), env('APPLE_SALES_KEY')
        self.apple_url = env('APPLE_API_URL', 'https://api.appstoreconnect.apple.com')
        for v in (self.kol_discount_bps, self.kol_rate_bps, self.kol_rate2_bps):
            if not 0 <= v <= 10000:
                raise ValueError('Invalid KOL rate')

    @property
    def play_ready(self):
        return bool(self.play_email and self.play_bucket and self.play_key)

    @property
    def apple_ready(self):
        return bool(self.apple_key_id and self.apple_issuer and self.apple_vendor and self.apple_key)

    @property
    def app_api_ready(self):
        return bool(self.app_api_url and self.app_api_key)

    @property
    def tg_ready(self):
        return bool(self.tg_token and self.tg_chat)

    @property
    def momo_ready(self):
        return bool(self.momo_partner and self.momo_access and self.momo_secret)

    @property
    def sepay_ready(self):
        return self.sepay_set and self.sepay_dest[3]

    @property
    def sepay_set(self):
        """An account is known; buyers of existing orders can still pay when new transfers are off."""
        return bool(self.sepay_api_key and self.sepay_dest[0] and self.sepay_dest[1])

    @property
    def ghtk_ready(self):
        return all((self.ghtk_token, self.ghtk_partner, self.ghtk_pick_name, self.ghtk_pick_tel,
                    self.ghtk_pick_address, self.ghtk_pick_ward, self.ghtk_pick_province))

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
  status TEXT NOT NULL,            -- pending | paid | cod | failed | expired
  fulfilment TEXT NOT NULL DEFAULT 'new',  -- new | shipped | done | cancelled | returned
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
  method TEXT NOT NULL DEFAULT 'momo',  -- momo | bank | cod | tiktok | shopee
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
CREATE TABLE IF NOT EXISTS kols (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  code TEXT UNIQUE,                -- NULL until approved
  status TEXT NOT NULL,            -- pending | active | paused | rejected
  created_at TEXT NOT NULL,
  approved_at TEXT,
  name TEXT NOT NULL,
  phone TEXT NOT NULL,
  email TEXT,
  channel TEXT,
  note TEXT,
  bank TEXT,                       -- payout account, entered by the owner
  token TEXT UNIQUE,               -- secret for the KOL dashboard link
  source TEXT NOT NULL,            -- web | admin
  ip TEXT
);
CREATE TABLE IF NOT EXISTS kol_payouts (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  kol_id INTEGER NOT NULL,
  at TEXT NOT NULL,
  amount INTEGER NOT NULL,
  note TEXT
);
CREATE TABLE IF NOT EXISTS settings (
  key TEXT PRIMARY KEY,            -- sepay: [bank, account, holder, enabled]
  value TEXT NOT NULL,
  at TEXT NOT NULL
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
            db.executescript(SCHEMA + pgah_telegram.SCHEMA + pgah_review.SCHEMA + pgah_mail.SCHEMA + pgah_login.SCHEMA
                             + pgah_channels.SCHEMA + pgah_ttship.SCHEMA + pgah_appsales.SCHEMA + pgah_money.SCHEMA)
            columns = {r['name'] for r in db.execute('PRAGMA table_info(orders)')}
            if 'method' not in columns:
                db.execute("ALTER TABLE orders ADD COLUMN method TEXT NOT NULL DEFAULT 'momo'")
            # Existing orders retain their original total; tax is never backfilled.
            for name in ('vat_rate_bps', 'vat_amount', 'discount_bps', 'discount_amount', 'vat_included'):
                if name not in columns:
                    db.execute(f'ALTER TABLE orders ADD COLUMN {name} INTEGER NOT NULL DEFAULT 0')
            for name in ('kol_code', 'paid_at', 'done_at'):
                if name not in columns:
                    db.execute(f'ALTER TABLE orders ADD COLUMN {name} TEXT')
            for name, kind in pgah_admin.SHIP_COLUMNS.items():
                if name not in columns:
                    db.execute(f'ALTER TABLE orders ADD COLUMN {name} {kind}')
            for name, kind in pgah_ttorder.COLUMNS.items():
                if name not in columns:
                    db.execute(f'ALTER TABLE orders ADD COLUMN {name} {kind}')
            db.execute(pgah_ttorder.INDEX)
            kol_columns = {r['name'] for r in db.execute('PRAGMA table_info(kols)')}
            for name in pgah_kol.KOL_COLUMNS:
                if name not in kol_columns:
                    db.execute(f'ALTER TABLE kols ADD COLUMN {name} TEXT')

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
EMAIL_RE = pgah_admin.EMAIL_RE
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
    if not email:
        errors['email'] = 'Nhập email để nhận xác nhận đơn và mã vận đơn.'
    elif not EMAIL_RE.match(email):
        errors['email'] = 'Email chưa đúng.'
    if len(address) < 5:
        errors['address'] = 'Nhập số nhà, tên đường.'
    if len(ward) < 2:
        errors['ward'] = 'Nhập phường/xã nhận hàng.'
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
                        ward_picked=int(data.get('ward_picked') in (1, '1', True)),
                        note=note, qty=qty)


FULFILMENT = ('new', 'shipped', 'done', 'cancelled', 'returned')
KOL_CODE_RE = re.compile(r'^[A-Z0-9]{3,16}$')


def normalize_kol_code(value):
    return re.sub(r'[^A-Z0-9]', '', clean(value, 40).upper())[:16]


def ascii_upper(text):
    import unicodedata
    text = unicodedata.normalize('NFD', text.replace('Đ', 'D').replace('đ', 'd'))
    return ''.join(ch for ch in text if not unicodedata.combining(ch)).upper()


def suggest_kol_code(name):
    words = re.findall(r'[A-Z0-9]+', ascii_upper(name))
    return (words[-1][:10] if words else 'KOL') + str(secrets.randbelow(90) + 10)


def split_commission(net, qty, units_before, cfg):
    """Commission for one order. Units numbered from 1 within the KOL's year: units
    1..tier-1 earn rate 1, unit `tier` onward earns rate 2; an order crossing it is split."""
    low = max(0, min(qty, cfg.kol_tier_unit - 1 - units_before))
    high = qty - low
    total = net * (low * cfg.kol_rate_bps + high * cfg.kol_rate2_bps)
    return (total + qty * 5000) // (qty * 10000), low, high


def money(n):
    return f'{n:,}'.replace(',', '.') + 'đ'


def build_message(subject, text, html_body, to, reply_to=None):
    msg = EmailMessage()
    msg['Subject'] = subject
    msg['To'] = to
    if reply_to:
        msg['Reply-To'] = reply_to
    msg.set_content(text)
    msg.add_alternative(html_body, subtype='html')
    return msg


# ---------------------------------------------------------------- app

class App(pgah_admin.AdminMixin, pgah_bank.BankMixin, pgah_telegram.TelegramMixin,
          pgah_review.ReviewMixin, pgah_mail.MailMixin, pgah_login.LoginMixin,
          pgah_kol.KolAdminMixin, pgah_sales.SalesMixin, pgah_appsales.AppSalesMixin, pgah_money.MoneyMixin, pgah_users.UsersMixin, pgah_errors.ErrorsMixin,
          pgah_manual.ManualMixin, pgah_channels.ChannelsMixin, pgah_home.HomeMixin,
          pgah_ttorder.TikTokOrderMixin, pgah_ttship.TikTokShipMixin, pgah_print.PrintMixin):
    def __init__(self, cfg):
        self.cfg = cfg
        self.store = Store(cfg.db_path)
        self.momo = MoMo(cfg)
        self.ghtk = pgah_ghtk.Ghtk(cfg)
        self.fee_cache = {}
        self.hits = {}
        self.lock = threading.Lock()
        self.load_bank()
        self.link_mails = {}     # KOL id -> time its dashboard link was last emailed
        self.telegram_wake = threading.Event()
        self.tiktok = pgah_tiktok.TikTok(cfg)
        self.channel_lock = threading.RLock()
        self.channels_wake = threading.Event()
        self.ship_wake = threading.Event()
        self.app_lock, self.app_wake = threading.Lock(), threading.Event()
        self.app_counts_seen = 0, None
        self.printer_seen = 0
        self.mail_lock = threading.Lock()
        self.login_fails, self.login_sent, self.login_codes = {}, {}, {}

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
        c, left = self.cfg, self.sellable()
        return {
            'sku': c.sku, 'name': c.product_name, 'price': c.price,
            'shipping_fee': c.shipping_fee, 'max_qty': c.max_qty if left is None else max(1, min(c.max_qty, left)),
            'open': c.accepting and left != 0, 'payment': c.methods, 'currency': 'VND',
            'price_includes_vat': c.price_includes_vat, 'vat_rate_bps': c.vat_rate_bps,
            'shipping_fee_is_final': True, 'kol_discount_bps': c.kol_discount_bps,
        }

    def totals(self, qty, discount_bps=0):
        subtotal = qty * self.cfg.price
        discount = (subtotal * discount_bps + 5000) // 10000
        net = subtotal - discount
        bps = self.cfg.vat_rate_bps
        if self.cfg.price_includes_vat:
            # VAT is the part already inside the price: net * r / (1 + r)
            vat = (net * bps + (10000 + bps) // 2) // (10000 + bps)
            amount = net + self.cfg.shipping_fee
        else:
            vat = (net * bps + 5000) // 10000
            amount = net + vat + self.cfg.shipping_fee
        return {'subtotal': subtotal, 'discount_bps': discount_bps, 'discount_amount': discount,
                'vat_rate_bps': bps, 'vat_included': self.cfg.price_includes_vat,
                'vat_amount': vat, 'shipping_fee': self.cfg.shipping_fee, 'amount': amount}

    def create_order(self, data, ip):
        c = self.cfg
        if not c.accepting:
            return 503, {'error': 'closed', 'message': 'Cửa hàng đang tạm ngưng nhận đơn online.'}
        if data.get('website'):  # honeypot field, hidden from people
            return 400, {'error': 'invalid'}
        left = self.sellable()
        if left == 0:
            return 503, {'error': 'sold_out', 'message': 'Sản phẩm tạm hết hàng. Vui lòng quay lại sau hoặc gọi 0965 000 068.'}
        errors, order = validate_order(data, c)
        if left is not None and 'qty' not in errors and order['qty'] > left:
            errors['qty'] = f'Hiện chỉ còn {left} bộ.'
        if errors:
            return 422, {'error': 'validation', 'fields': errors}
        kol_code = None
        ref = normalize_kol_code(data.get('ref'))
        if ref:
            kol = self.active_kol(ref)
            if kol is None:
                return 422, {'error': 'validation', 'fields': {
                    'ref': 'Mã giới thiệu không đúng hoặc đã ngừng áp dụng.'}}
            kol_code = kol['code']
        if not self.allow(ip):
            return 429, {'error': 'rate_limited', 'message': 'Bạn đặt quá nhiều đơn. Vui lòng thử lại sau.'}
        totals = self.totals(order['qty'], self.cfg.kol_discount_bps if kol_code else 0)
        amount = totals['amount']
        # Require an explicit reviewed total. Stale pages cannot place untaxed orders.
        if type(data.get('expected_amount')) is not int or data['expected_amount'] != amount:
            return 409, {'error': 'price_changed', 'message': 'Thông tin giá đã thay đổi. Vui lòng tải lại trang và kiểm tra tổng thanh toán.', **totals}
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
            db.execute('UPDATE orders SET ward_picked=?, vat_rate_bps=?, vat_amount=?, discount_bps=?,'
                       ' discount_amount=?, kol_code=?, vat_included=? WHERE code=?',
                       (order['ward_picked'], c.vat_rate_bps, totals['vat_amount'], totals['discount_bps'],
                        totals['discount_amount'], kol_code, int(totals['vat_included']), code))
            self.store.event(db, code, 'created', {'amount': amount, 'qty': order['qty'],
                                                   'method': order['method'], 'kol': kol_code})
        if order['method'] == 'bank':
            return 201, dict({'code': code, 'method': 'bank', **totals}, **self.bank_info(code, amount))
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
        return 201, {'code': code, 'method': 'momo', 'pay_url': pay_url, **totals}

    # ------------------------------------------------------------ SePay
    def bank_info(self, code, amount):
        from urllib.parse import urlencode
        c = self.cfg
        bank, account, holder, _ = c.sepay_dest
        qr = c.sepay_qr_base + '?' + urlencode({'acc': account, 'bank': bank,
                                                 'amount': amount, 'des': code, 'template': 'compact'})
        return {'bank': {'name': bank, 'account': account, 'holder': holder,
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
                           " momo_message=?, updated_at=?, paid_at=? WHERE code=?",
                           (clean(payload.get('referenceCode') or tx_id, 40),
                            f'SePay {clean(payload.get("gateway"), 40)}', now_iso(), now_iso(), code))
                if row['status'] == 'cod':       # paid ahead by transfer: a transfer order from now on, with a receipt
                    db.execute("UPDATE orders SET method='bank', notified=0 WHERE code=?", (code,))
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
                           " momo_message=?, momo_pay_type=?, updated_at=?, paid_at=? WHERE code=?",
                           (clean(payload.get('transId'), 40), clean(payload.get('message'), 300),
                            clean(payload.get('payType'), 30), now_iso(), now_iso(), code))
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
                  'qty': row['qty'], 'method': row['method'], 'created_at': row['created_at'],
                  'subtotal': row['qty'] * row['unit_price'], 'shipping_fee': row['shipping_fee'],
                  'vat_rate_bps': row['vat_rate_bps'], 'vat_amount': row['vat_amount'],
                  'discount_amount': row['discount_amount'], 'kol_code': row['kol_code'],
                  'vat_included': bool(row['vat_included'])}
        if row['method'] == 'bank' and row['status'] == 'pending' and self.cfg.sepay_set:
            result.update(self.bank_info(row['code'], row['amount']))
        return 200, result

    # ------------------------------------------------------------ admin
    def set_fulfilment(self, code, value):
        if value not in FULFILMENT or not CODE_RE.match(code):
            return False
        with self.store.connect() as db:
            # done_at starts the KOL return window; it is kept from the first delivery.
            cur = db.execute('UPDATE orders SET fulfilment=?, updated_at=?, done_at=CASE WHEN ?'
                             " = 'done' AND done_at IS NULL THEN ? ELSE done_at END WHERE code=?",
                             (value, now_iso(), value, now_iso(), code))
            self.store.event(db, code, 'fulfilment', value)
            if cur.rowcount == 1:
                self.cod_sync(db, code)
                self.tiktok_hold(db, code)
            return cur.rowcount == 1

    # ------------------------------------------------------------ KOL affiliate
    def active_kol(self, code):
        with self.store.connect() as db:
            return db.execute("SELECT * FROM kols WHERE code=? AND status='active'", (code,)).fetchone()

    def kol_check(self, code):
        code = normalize_kol_code(code)
        kol = self.active_kol(code) if KOL_CODE_RE.match(code) else None
        if kol is None:
            return 404, {'valid': False}
        return 200, {'valid': True, 'code': kol['code'], 'discount_bps': self.cfg.kol_discount_bps}

    def kol_register(self, data, ip):
        if data.get('website'):
            return 400, {'error': 'invalid'}
        name = clean(data.get('name'), 80)
        phone = re.sub(r'[\s.\-()]', '', clean(data.get('phone'), 20))
        email = clean(data.get('email'), 254)
        channel = clean(data.get('channel'), 300)
        note = clean(data.get('note'), 500)
        errors = {}
        if len(name) < 2:
            errors['name'] = 'Nhập họ tên.'
        if not PHONE_RE.match(phone):
            errors['phone'] = 'Số điện thoại Việt Nam chưa đúng.'
        if not EMAIL_RE.match(email):
            errors['email'] = 'Nhập email để nhận mã và link theo dõi.'
        if len(channel) < 4:
            errors['channel'] = 'Nhập link kênh hoặc trang bạn dùng để giới thiệu.'
        if data.get('agree') not in (True, 'on', '1', 1):
            errors['agree'] = 'Cần đồng ý điều khoản chương trình.'
        if errors:
            return 422, {'error': 'validation', 'fields': errors}
        if not self.allow('kol:' + ip):
            return 429, {'error': 'rate_limited', 'message': 'Bạn gửi quá nhiều lần. Vui lòng thử lại sau.'}
        with self.store.connect() as db:
            dup = db.execute("SELECT 1 FROM kols WHERE phone=? AND status IN ('pending','active','paused')",
                             (phone,)).fetchone()
            if not dup:
                db.execute('INSERT INTO kols(status,created_at,name,phone,email,channel,note,source,ip)'
                           " VALUES('pending',?,?,?,?,?,?,'web',?)",
                           (now_iso(), name, phone, email, channel, note, ip))
                self.store.event(db, None, 'kol_register', {'phone': phone[-3:]})
        if not dup:
            threading.Thread(target=self.send_mail, args=(
                self.cfg.notify_email, 'KOL mới đăng ký: ' + name,
                f'{name} - {phone} - {email}\nKênh: {channel}\nGhi chú: {note}\n\n'
                f'Duyệt tại {self.cfg.public_base}{PREFIX}/admin/kol'), daemon=True).start()
        return 201, {'ok': True}

    def kol_ledger(self, db, code, now=None):
        """Every paid order of a KOL with its commission and state."""
        cfg = self.cfg
        now = now or datetime.now(VN)
        rows = db.execute("SELECT * FROM orders WHERE kol_code=? AND status='paid'"
                          ' ORDER BY paid_at, created_at, code', (code,)).fetchall()
        units = {}
        out = []
        for r in rows:
            year = (r['paid_at'] or r['created_at'])[:4]
            net = r['qty'] * r['unit_price'] - r['discount_amount']
            item = {'code': r['code'], 'paid_at': r['paid_at'] or r['created_at'], 'year': year,
                    'qty': r['qty'], 'net': net, 'commission': 0, 'low': 0, 'high': 0, 'done_at': r['done_at']}
            if r['fulfilment'] in ('cancelled', 'returned'):
                item['state'] = 'void'
            else:
                before = units.get(year, 0)
                units[year] = before + r['qty']
                item['units_from'] = before + 1
                item['commission'], item['low'], item['high'] = split_commission(net, r['qty'], before, cfg)
                done = datetime.fromisoformat(r['done_at']) if r['done_at'] else None
                if done and done + timedelta(days=cfg.kol_hold_days) <= now:
                    item['state'] = 'eligible'
                else:
                    item['state'] = 'waiting'
                    if done:
                        item['eligible_on'] = (done + timedelta(days=cfg.kol_hold_days)).date().isoformat()
            out.append(item)
        return out, units

    def kol_summary(self, db, kol, now=None):
        ledger, units = self.kol_ledger(db, kol['code'], now) if kol['code'] else ([], {})
        paid_out = db.execute('SELECT COALESCE(SUM(amount),0) FROM kol_payouts WHERE kol_id=?',
                              (kol['id'],)).fetchone()[0]
        eligible = sum(i['commission'] for i in ledger if i['state'] == 'eligible')
        waiting = sum(i['commission'] for i in ledger if i['state'] == 'waiting')
        year = str((now or datetime.now(VN)).year)
        return {'ledger': ledger, 'units_year': units.get(year, 0), 'year': year,
                'eligible': eligible, 'waiting': waiting, 'paid_out': paid_out,
                'balance': eligible - paid_out}

    def kol_dashboard(self, token):
        if not token or len(token) < 20:
            return 404, {'error': 'not_found'}
        with self.store.connect() as db:
            kol = db.execute("SELECT * FROM kols WHERE token=? AND status IN ('active','paused')",
                             (token,)).fetchone()
            if kol is None:
                return 404, {'error': 'not_found'}
            summary = self.kol_summary(db, kol)
            payouts = [dict(at=r['at'], amount=r['amount'], note=r['note'] or '') for r in db.execute(
                'SELECT * FROM kol_payouts WHERE kol_id=? ORDER BY at DESC', (kol['id'],))]
        c = self.cfg
        orders = [{'ref': '…' + i['code'][-4:], 'paid_at': i['paid_at'][:10], 'qty': i['qty'],
                   'net': i['net'], 'commission': i['commission'], 'state': i['state'],
                   'eligible_on': i.get('eligible_on')} for i in reversed(summary['ledger'])]
        stages = pgah_kol.dashboard_stages(summary)
        paid = stages.pop('paid_codes')
        for order, item in zip(orders, reversed(summary['ledger'])):
            if item['code'] in paid:
                order['state'] = 'paid'
        return 200, {
            'name': kol['name'], 'code': kol['code'], 'status': kol['status'],
            'link': f'{c.public_base}/vi/mua/?ref={kol["code"]}',
            'discount_bps': c.kol_discount_bps, 'rate_bps': c.kol_rate_bps,
            'rate2_bps': c.kol_rate2_bps, 'tier_unit': c.kol_tier_unit, 'hold_days': c.kol_hold_days,
            'year': summary['year'], 'units_year': summary['units_year'],
            'eligible': summary['eligible'], 'waiting': summary['waiting'],
            'paid_out': summary['paid_out'], 'balance': summary['balance'],
            'orders': orders[:200], 'payouts': payouts, 'stages': stages,
            'pay_day': pgah_kol.next_pay_day(datetime.now(VN).date()).isoformat(),
            'bank': f'{kol["bank_code"]}, số cuối {kol["bank_account"][-4:]}' if kol['bank_account'] else ''}

    def kol_send_link(self, data, ip):
        """Email the dashboard link again. The answer never tells whether the address is a KOL's."""
        email = clean(data.get('email'), 254)
        if not EMAIL_RE.match(email):
            return 422, {'error': 'validation', 'message': 'Email chưa đúng.'}
        if not self.mail_ready:
            return 503, {'error': 'unavailable', 'message': 'Chưa gửi được email. Nhắn Zalo 0845 646 648 để nhận link.'}
        if not self.allow('kol-link:' + ip):
            return 429, {'error': 'rate_limited', 'message': 'Bạn gửi quá nhiều lần. Vui lòng thử lại sau.'}
        with self.store.connect() as db:
            kols = [dict(r) for r in db.execute("SELECT * FROM kols WHERE email=? COLLATE NOCASE AND status IN ('active','paused')", (email,))]
        for kol in kols:
            with self.lock:
                recent = time.time() - self.link_mails.get(kol['id'], 0) < 600
                if not recent:
                    self.link_mails[kol['id']] = time.time()
            if not recent:
                threading.Thread(target=self.kol_link_mail, args=(kol,), daemon=True).start()
        return 200, {'ok': True}

    def kol_link_mail(self, kol):
        self.send_mail(kol['email'], 'Link theo dõi hoa hồng PG Auto Health',
                       f'Chào {kol["name"]},\n\nLink trang theo dõi hoa hồng của bạn (giữ riêng, không chia sẻ):\n'
                       f'{self.cfg.public_base}/vi/kol/tai-khoan/#t={kol["token"]}\n\n'
                       'Nếu bạn không yêu cầu, có thể bỏ qua thư này.\nHỗ trợ: gọi 0965 000 068, Zalo 0845 646 648.\n')

    @property
    def mail_ready(self):
        return bool(self.cfg.smtp_host and self.cfg.smtp_from)

    @staticmethod
    def phone_ok(phone):
        return bool(PHONE_RE.match(phone))

    def deliver_message(self, subject, text, html_body, to, reply_to=None):
        """Send one HTML email; raises when it cannot be sent."""
        c = self.cfg
        msg = build_message(subject, text, html_body, to=to, reply_to=reply_to or c.notify_email or None)
        msg['From'] = c.smtp_from
        smtp_cls = smtplib.SMTP_SSL if c.smtp_port == 465 else smtplib.SMTP
        with smtp_cls(c.smtp_host, c.smtp_port, timeout=20) as smtp:
            if smtp_cls is smtplib.SMTP:
                smtp.starttls()
            if c.smtp_user:
                smtp.login(c.smtp_user, c.smtp_password)
            smtp.send_message(msg)

    def send_mail(self, to, subject, text):
        c = self.cfg
        if not (to and c.smtp_host and c.smtp_from):
            return
        msg = EmailMessage()
        msg['Subject'], msg['To'], msg['From'] = subject, to, c.smtp_from
        msg.set_content(text)
        try:
            smtp_cls = smtplib.SMTP_SSL if c.smtp_port == 465 else smtplib.SMTP
            with smtp_cls(c.smtp_host, c.smtp_port, timeout=20) as smtp:
                if smtp_cls is smtplib.SMTP:
                    smtp.starttls()
                if c.smtp_user:
                    smtp.login(c.smtp_user, c.smtp_password)
                smtp.send_message(msg)
        except Exception:
            log.exception('email failed: %s', subject)

    def kol_welcome(self, kol):
        c = self.cfg
        self.send_mail(kol['email'], 'Mã KOL PG Auto Health của bạn: ' + kol['code'],
                       f'Chào {kol["name"]},\n\nBạn đã tham gia chương trình KOL của PG Auto Health.\n\n'
                       f'Mã giới thiệu: {kol["code"]}\n'
                       f'Link bán hàng: {c.public_base}/vi/mua/?ref={kol["code"]}\n'
                       f'Người mua qua link hoặc nhập mã được giảm {c.kol_discount_bps / 100:g}% tiền hàng.\n\n'
                       f'Trang theo dõi doanh số và hoa hồng (giữ riêng, không chia sẻ):\n'
                       f'{c.public_base}/vi/kol/tai-khoan/#t={kol["token"]}\n\n'
                       f'Điều khoản: {c.public_base}/vi/chinh-sach/chuong-trinh-kol.html\n'
                       'Hỗ trợ: gọi 0965 000 068, Zalo 0845 646 648.\n')

    def admin_kol_action(self, action, form):
        e = clean
        with self.store.connect() as db:
            kid = form.get('id', '')
            kol = db.execute('SELECT * FROM kols WHERE id=?', (kid,)).fetchone() if kid.isdigit() else None
            if action == 'add':
                name = e(form.get('name'), 80)
                phone = re.sub(r'[\s.\-()]', '', e(form.get('phone'), 20))
                email = e(form.get('email'), 254)
                code = normalize_kol_code(form.get('code')) or suggest_kol_code(name)
                if len(name) < 2 or not PHONE_RE.match(phone) or (email and not EMAIL_RE.match(email)):
                    return 'Thiếu họ tên hoặc số điện thoại/email chưa đúng.'
                if not KOL_CODE_RE.match(code) or db.execute('SELECT 1 FROM kols WHERE code=?', (code,)).fetchone():
                    return f'Mã {code} không hợp lệ (3-16 chữ cái hoặc số) hoặc đã có người dùng.'
                db.execute('INSERT INTO kols(code,status,created_at,approved_at,name,phone,email,channel,'
                           "note,bank,token,source) VALUES(?,'active',?,?,?,?,?,?,?,?,?,'admin')",
                           (code, now_iso(), now_iso(), name, phone, email, e(form.get('channel'), 300),
                            e(form.get('note'), 500), e(form.get('bank'), 200), secrets.token_urlsafe(24)))
                self.store.event(db, None, 'kol_add', code)
                kol = db.execute('SELECT * FROM kols WHERE code=?', (code,)).fetchone()
                threading.Thread(target=self.kol_welcome, args=(dict(kol),), daemon=True).start()
                return None
            if kol is None:
                return 'Không tìm thấy KOL.'
            if action == 'approve':
                if kol['status'] != 'pending':
                    return 'KOL này không ở trạng thái chờ duyệt.'
                code = normalize_kol_code(form.get('code')) or suggest_kol_code(kol['name'])
                if not KOL_CODE_RE.match(code) or db.execute('SELECT 1 FROM kols WHERE code=?', (code,)).fetchone():
                    return f'Mã {code} không hợp lệ hoặc đã có người dùng.'
                db.execute("UPDATE kols SET code=?, status='active', approved_at=?, token=? WHERE id=?",
                           (code, now_iso(), secrets.token_urlsafe(24), kol['id']))
                self.store.event(db, None, 'kol_approve', code)
                kol = db.execute('SELECT * FROM kols WHERE id=?', (kol['id'],)).fetchone()
                threading.Thread(target=self.kol_welcome, args=(dict(kol),), daemon=True).start()
            elif action == 'status':
                value = form.get('status')
                allowed = {'pending': ('rejected',), 'active': ('paused',), 'paused': ('active',)}
                if value not in allowed.get(kol['status'], ()):
                    return 'Không đổi được trạng thái.'
                db.execute('UPDATE kols SET status=? WHERE id=?', (value, kol['id']))
                self.store.event(db, None, 'kol_status', f'{kol["code"] or kol["id"]}:{value}')
            elif action == 'link':
                if not kol['code']:
                    return 'KOL chưa được duyệt.'
                db.execute('UPDATE kols SET token=? WHERE id=?', (secrets.token_urlsafe(24), kol['id']))
                self.store.event(db, None, 'kol_new_link', kol['code'])
            elif action == 'bank':
                account = pgah_kol.parse_bank(form)
                if account is None:
                    return 'Tài khoản chưa đúng. Chọn ngân hàng, nhập số tài khoản và tên chủ tài khoản.'
                db.execute('UPDATE kols SET bank=?, bank_code=?, bank_account=?, bank_holder=? WHERE id=?',
                           (' '.join(account), *account, kol['id']))
                self.store.event(db, None, 'kol_bank', {'kol': kol['code'], 'account': account[1][-4:]})
            elif action == 'payout':
                try:
                    amount = int(re.sub(r'[^\d]', '', form.get('amount', '')) or 0)
                except ValueError:
                    amount = 0
                if amount <= 0:
                    return 'Nhập số tiền đã chuyển.'
                balance = self.kol_summary(db, kol)['balance']
                if amount > balance:
                    return f'Chỉ còn cần trả {money(max(balance, 0))}, chưa ghi nhận {money(amount)}.'
                db.execute('INSERT INTO kol_payouts(kol_id,at,amount,note) VALUES(?,?,?,?)',
                           (kol['id'], now_iso(), amount, e(form.get('note'), 200)))
                self.store.event(db, None, 'kol_payout', {'kol': kol['code'], 'amount': amount})
            else:
                return 'Thao tác không hợp lệ.'
        return None


def parse_body(content_type, raw):
    """JSON, urlencoded or multipart body -> dict (GHTK's own examples use all three)."""
    from urllib.parse import parse_qs
    try:
        if 'json' in content_type:
            data = json.loads(raw.decode())
            return data if isinstance(data, dict) else {}
        if 'multipart/form-data' in content_type:
            from email import policy
            from email.parser import BytesParser
            msg = BytesParser(policy=policy.default).parsebytes(
                b'Content-Type: ' + content_type.encode() + b'\r\n\r\n' + raw)
            return {p.get_param('name', header='content-disposition'): p.get_payload(decode=True).decode().strip()
                    for p in msg.iter_parts()}
        return {k: v[0] for k, v in parse_qs(raw.decode()).items()}
    except Exception:
        return {}


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version = 'pgah-shop'
        sys_version = ''

        def log_message(self, fmt, *args):
            # Query strings can hold the GHTK webhook secret or a buyer's phone number.
            log.info('%s %s', self.client_ip(), re.sub(r'\?\S*', '', fmt % args))

        def client_ip(self):
            return self.headers.get('X-Real-IP') or self.client_address[0]

        def send(self, status, payload=None, content_type='application/json; charset=utf-8', extra=None, cache='no-store'):
            body = b''
            if payload is not None:
                body = payload if isinstance(payload, bytes) else (
                    payload.encode() if isinstance(payload, str)
                    else json.dumps(payload, ensure_ascii=False).encode())
            self.send_response(status)
            if body:
                self.send_header('Content-Type', content_type)
            self.send_header('Content-Length', str(len(body)))
            self.send_header('Cache-Control', cache)
            self.send_header('X-Content-Type-Options', 'nosniff')
            self.send_header('X-Frame-Options', 'DENY')
            for key, value in (extra or {}).items():
                for item in value if isinstance(value, list) else [value]:
                    self.send_header(key, item)
            self.end_headers()
            if body and self.command != 'HEAD':
                self.wfile.write(body)

        def read_body(self, limit=16384):
            length = int(self.headers.get('Content-Length') or 0)
            if length > limit:
                raise ValueError('too large')
            return self.rfile.read(length) if length else b''

        def same_origin(self):
            # Admin forms are posted by the browser from our own pages; refuse cross-site posts.
            base = app.cfg.public_base
            origin = self.headers.get('Origin')
            if origin:
                return origin.rstrip('/') == base
            referer = self.headers.get('Referer') or ''
            return referer == base or referer.startswith(base + '/')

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
            if path == f'{PREFIX}/wards':               # the address box of the checkout and of the admin
                hits = pgah_address.search(clean(self.query().get('q'), 120))
                return self.send(200, [h._asdict() for h in hits], cache='public, max-age=3600')
            if path.startswith(f'{PREFIX}/orders/'):
                status, payload = app.status(path.rsplit('/', 1)[1])
                return self.send(status, payload)
            if path == f'{PREFIX}/kol/check':
                status, payload = app.kol_check(self.query().get('code', ''))
                return self.send(status, payload)
            if path == f'{PREFIX}/kol/me':
                status, payload = app.kol_dashboard((self.headers.get('X-KOL-Token') or '').strip())
                return self.send(status, payload)
            if path == f'{PREFIX}/print/next':          # the Mac with the label printer
                if not app.printer_ok(self.headers.get('Authorization')):
                    return self.send(401)
                job = app.print_next()
                return self.send(200, job[1], 'application/pdf', {'X-Job': job[0]}) if job else self.send(204)
            if path == pgah_login.LOGIN:
                if app.admin_ok(self.headers.get('Cookie')):
                    return self.send(303, None, extra={'Location': pgah_login.safe_next(self.query().get('next'))})
                return self.send(200, app.login_view(self.query(), self.headers.get('Cookie')), 'text/html; charset=utf-8')
            if path.startswith(pgah_ui.FONTS):
                font = pgah_ui.font_file(path[len(pgah_ui.FONTS):])
                return self.send(200, font, 'font/woff2', cache='public, max-age=31536000, immutable') if font else self.send(404, {'error': 'not_found'})
            if path == f'{PREFIX}/admin/session':       # the Zalo bot's admin asks this with its visitor's cookie
                return self.send(204 if app.admin_ok(self.headers.get('Cookie')) else 401)
            if path == f'{PREFIX}/admin/kol':
                if not app.admin_ok(self.headers.get('Cookie')):
                    return self.send(303, None, extra={'Location': pgah_login.login_url(self.path)})
                return self.send(200, app.admin_kol_page(self.query()),
                                 'text/html; charset=utf-8')
            if path in (f'{PREFIX}/admin', f'{PREFIX}/admin/', f'{PREFIX}/admin/new', *pgah_ttorder.NEW.values(), f'{PREFIX}/admin/ship', f'{PREFIX}/admin/bank',
                        f'{PREFIX}/admin/telegram', f'{PREFIX}/admin/users', pgah_errors.ERRORS, pgah_errors.ERRORS + '/file', pgah_channels.CHANNELS, pgah_print.PRINTER, pgah_tiktok.CALLBACK, f'{PREFIX}/admin/sales', f'{PREFIX}/admin/sales.xlsx',
                        f'{PREFIX}/admin/search', f'{PREFIX}/admin/settings', f'{PREFIX}/admin/fees') \
                    or path.startswith(f'{PREFIX}/admin/label/'):
                if not app.admin_ok(self.headers.get('Cookie')):
                    return self.send(303, None, extra={'Location': pgah_login.login_url(self.path)})
                if path.startswith(f'{PREFIX}/admin/label/'):
                    pdf, error = app.label_pdf(path.rsplit('/', 1)[1])
                    if pdf is None:
                        return self.send(502, error, 'text/plain; charset=utf-8')
                    return self.send(200, pdf, 'application/pdf')
                if path.endswith('/search'):
                    q = self.query()
                    return self.send(200, app.admin_search(clean(q.get('q'), 80), q.get('part') == '1'), 'text/html; charset=utf-8')
                if path.endswith('/settings'):
                    return self.send(200, app.admin_links_page(), 'text/html; charset=utf-8')
                if path.endswith('/fees'):
                    from urllib.parse import parse_qs, urlsplit
                    return self.send(200, app.fees_json(parse_qs(urlsplit(self.path).query).get('code', [])))
                if path.endswith('/new'):
                    return self.send(200, app.admin_manual_page(), 'text/html; charset=utf-8')
                if path in pgah_ttorder.NEW.values():
                    return self.send(200, app.admin_market_page(path.rsplit('/', 1)[1]), 'text/html; charset=utf-8')
                if path == pgah_tiktok.CALLBACK:
                    from urllib.parse import quote
                    return self.send(303, None, extra={'Location': f'{pgah_channels.CHANNELS}?msg={quote(app.tiktok_callback(self.query()))}'})
                if path == pgah_channels.CHANNELS:
                    return self.send(200, app.admin_channels_page(clean(self.query().get('msg'), 600)), 'text/html; charset=utf-8')
                if path == pgah_print.PRINTER:
                    return self.send(200, app.admin_printer_page(self.query()), 'text/html; charset=utf-8')
                if path == pgah_errors.ERRORS:
                    return self.send(200, app.admin_errors_page(self.query()), 'text/html; charset=utf-8')
                if path == pgah_errors.ERRORS + '/file':
                    name, text = app.admin_errors_file(self.query().get('code'))
                    return self.send(200 if name else 404, text, 'text/plain; charset=utf-8', {'Content-Disposition': f'attachment; filename="{name}"'} if name else None)
                if path == pgah_users.USERS:
                    return self.send(200, app.admin_users_page(self.query()), 'text/html; charset=utf-8')
                if path.endswith('/sales'):
                    return self.send(200, app.admin_money_page(self.query()), 'text/html; charset=utf-8')
                if path.endswith('/sales.xlsx'):
                    name, data = app.sales_xlsx(self.query())
                    return self.send(200, data, 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                                     {'Content-Disposition': f'attachment; filename="{name}"'})
                if path.endswith('/telegram'):
                    return self.send(200, app.admin_telegram_page(clean(self.query().get('msg'), 300)),
                                     'text/html; charset=utf-8')
                if path.endswith('/bank'):
                    return self.send(200, app.admin_bank_page(clean(self.query().get('msg'), 300)),
                                     'text/html; charset=utf-8')
                if path.endswith('/ship'):
                    from urllib.parse import parse_qs, urlsplit
                    page = app.admin_ship_review(parse_qs(urlsplit(self.path).query).get('code', []))
                    if page is None:
                        return self.send(303, None, extra={'Location': f'{PREFIX}/admin?tab=ship'})
                    return self.send(200, page, 'text/html; charset=utf-8')
                query = self.query()
                if not query.keys() & {'tab', 'open', 'q', 'page', 'pay'}:
                    return self.send(200, app.admin_home_page(clean(query.get('msg'), 900)), 'text/html; charset=utf-8')
                return self.send(200, app.admin_orders_page(query), 'text/html; charset=utf-8')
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
            if path in (f'{PREFIX}/kol/register', f'{PREFIX}/kol/link'):
                try:
                    data = json.loads(raw.decode() or '{}')
                    assert isinstance(data, dict)
                except Exception:
                    return self.send(400, {'error': 'invalid_json'})
                handle = app.kol_register if path.endswith('/register') else app.kol_send_link
                status, payload = handle(data, self.client_ip())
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
            if path == f'{PREFIX}/print/done':
                if not app.printer_ok(self.headers.get('Authorization')):
                    return self.send(401)
                try:
                    data = json.loads(raw.decode())
                    assert isinstance(data, dict)
                except Exception:
                    return self.send(400, {'error': 'invalid_json'})
                app.print_done(data)
                return self.send(204)
            if path == f'{PREFIX}/ghtk/webhook':
                status, body = app.handle_ghtk(self.query().get('hash'),
                                               parse_body(self.headers.get('Content-Type') or '', raw))
                return self.send(status, body)
            if path.startswith(f'{PREFIX}/admin/'):
                if not self.same_origin():
                    return self.send(403, 'Forbidden', 'text/plain; charset=utf-8')
                from urllib.parse import parse_qs, quote, urlencode
                lists = parse_qs(raw.decode())
                form = {k: v[0] for k, v in lists.items()}
                cookie, ip = self.headers.get('Cookie'), self.client_ip()
                if path in (pgah_login.LOGIN, pgah_login.LOGIN + '/code'):
                    page, target, cookies = app.login_password(form, ip) if path == pgah_login.LOGIN else app.login_code(form, cookie, ip)
                    if page:
                        return self.send(200, page, 'text/html; charset=utf-8')
                    return self.send(303, None, extra={'Location': target, 'Set-Cookie': cookies})
                if path == f'{PREFIX}/admin/logout':
                    return self.send(303, None, extra={'Location': pgah_login.LOGIN, 'Set-Cookie': app.logout(cookie)})
                if not app.admin_ok(cookie):
                    return self.send(303, None, extra={'Location': pgah_login.LOGIN})
                home = lambda msg: self.send(303, None, extra={'Location': f'{PREFIX}/admin?' + urlencode({'msg': msg[:900]})})
                if path == f'{PREFIX}/admin/parse':
                    return self.send(200, pgah_paste.parse(form.get('text')))
                if path == f'{PREFIX}/admin/quote':
                    return self.send(200, app.quote_json(form))
            if path.startswith(f'{PREFIX}/admin/kol/'):
                error = app.admin_kol_action(path.rsplit('/', 1)[1], form)
                action = path.rsplit('/', 1)[1]
                target = {'msg': error or pgah_kol.DONE.get(action, 'Đã lưu.')}
                if form.get('back') == 'home':
                    return home(target['msg'])
                if form.get('id', '').isdigit():
                    target['open'] = form['id']
                elif error and action == 'add':
                    target['new'] = '1'
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin/kol?' + urlencode(target)})
            if path == pgah_errors.ERRORS + '/mark':
                target = {k: form['back_' + k][:100] for k in ('q', 'tab', 'page') if form.get('back_' + k)}
                target.update(open=form.get('code', '')[:7], msg=app.admin_errors_action(form))
                return self.send(303, None, extra={'Location': pgah_errors.ERRORS + '?' + urlencode(target)})
            if path.startswith(pgah_users.USERS + '/'):
                target = {k: form['back_' + k][:100] for k in ('q', 'tab', 'page') if form.get('back_' + k)}
                target.update(open=form.get('uid', '')[:128], msg=app.admin_users_action(path.rsplit('/', 1)[1], form))
                return self.send(303, None, extra={'Location': pgah_users.USERS + '?' + urlencode(target)})
            if path == f'{PREFIX}/admin/new' or path in pgah_ttorder.NEW.values():
                target, page = app.admin_manual_save(form) if path == f'{PREFIX}/admin/new' else app.admin_market_save(form, path.rsplit('/', 1)[1])
                if page:
                    return self.send(200, page, 'text/html; charset=utf-8')
                return self.send(303, None, extra={'Location': target})
            if path.startswith(pgah_channels.CHANNELS + '/'):
                action = path.rsplit('/', 1)[1]
                target = app.tiktok_connect() if action == 'connect' else None
                return self.send(303, None, extra={'Location': target or f'{pgah_channels.CHANNELS}?msg={quote(app.admin_channels_action(action, form))}'})
            if path.startswith(pgah_print.PRINTER + '/'):
                return self.send(303, None, extra={'Location': f'{pgah_print.PRINTER}?msg={quote(app.admin_printer_action(path.rsplit("/", 1)[1], form))}'})
            if path.startswith(pgah_ttorder.ACTION + '/'):
                code, msg = app.admin_market_action(path.rsplit('/', 1)[1], form)
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin?' + urlencode({**({'open': code} if code else {}), 'msg': msg})})
            if path.startswith(pgah_ttship.ACTION + '/'):
                msg = app.admin_tiktok_action(path.rsplit('/', 1)[1], form)
                if form.get('back') == 'home':
                    return home(msg)
                code = app.tiktok_code(form.get('ref', ''))
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin?' + urlencode({**({'open': code} if code else {}), 'msg': msg})})
            if path.startswith(f'{PREFIX}/admin/sales/'):
                back = {k: form[k][:20] for k in ('t', 'range', 'from', 'to') if form.get(k)}
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin/sales?{urlencode({**back, "msg": app.money_action(path.rsplit("/", 1)[1], form)})}'})
            if path == f'{PREFIX}/admin/telegram/test':
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin/telegram?msg={quote(app.telegram_test())}'})
            if path.startswith(f'{PREFIX}/admin/bank/'):
                msg = app.admin_bank_action(path.rsplit('/', 1)[1], form)
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin/bank?msg={quote(msg)}'})
            if path.startswith((f'{PREFIX}/admin/orders/', f'{PREFIX}/admin/ship/')):
                name = path.rsplit('/', 1)[1]
                if path.startswith(f'{PREFIX}/admin/ship/'):
                    msg, tab, code = app.admin_ship_action(name, form, lists)
                else:
                    msg, tab, code = app.admin_set_fulfilment(name, form.get('fulfilment', ''))
                if form.get('back') == 'home':
                    return home(msg)
                return self.send(303, None, extra={'Location': f'{PREFIX}/admin?' + urlencode(
                    {'tab': tab, 'open': code, 'msg': msg[:900]})})
            return self.send(404, {'error': 'not_found'})

    return Handler


def main():
    logging.basicConfig(level=logging.INFO, format='%(asctime)s %(levelname)s %(message)s')
    cfg = Config()
    app = App(cfg)
    app.start_polling()
    app.start_telegram()
    app.start_review()
    app.start_mail()
    app.start_channels()
    app.start_app_sales()
    app.start_ship()
    app.start_errors()
    server = ThreadingHTTPServer(('127.0.0.1', cfg.port), make_handler(app))
    log.info('pgah-shop on 127.0.0.1:%s open=%s methods=%s momo_endpoint=%s', cfg.port,
             cfg.accepting, ','.join(cfg.methods) or '-', cfg.momo_endpoint)
    server.serve_forever()


if __name__ == '__main__':
    main()
