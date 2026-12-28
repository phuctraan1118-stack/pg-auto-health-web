"""TikTok Shop Open API client for the shop service (one custom app, the owner's own shop).

Docs: https://partner.tiktokshop.com/docv2/ . Standard library only. App key and secret come from the
environment; the shop's tokens live in one file next to the database, readable by the service alone,
so copies of the database never hold them. Token addresses carry the secret and are never logged.
"""
import hashlib
import hmac
import json
import logging
import os
import threading
import time
import urllib.error
import urllib.request
from urllib.parse import quote, urlencode

log = logging.getLogger('pgah-shop.tiktok')
REFRESH_BEFORE = 86400            # access tokens last about seven days
TOKEN_EXPIRED = 105002
MAX_LABEL = 5_000_000
CALLBACK = '/api/shop/admin/channels/tiktok'
# Statuses in which TikTok accepts a stock change.
STOCK_OK = ('DRAFT', 'PENDING', 'FAILED', 'ACTIVATE', 'SELLER_DEACTIVATED')
ERRORS = {
    105001: 'Kết nối TikTok không còn hiệu lực, cần nối lại.', 105002: 'Kết nối TikTok đã hết hạn, cần nối lại.',
    105005: 'Ứng dụng TikTok chưa được bật quyền cho việc này (Manage API trong Partner Center).',
    12019045: 'Giá đang bị khóa trên TikTok.', 12052038: 'Sản phẩm đang có khuyến mãi trên TikTok nên chưa đổi giá được.',
    12019113: 'Trạng thái sản phẩm chưa cho đổi.', 12052901: 'Trạng thái sản phẩm chưa cho đổi.',
    12052073: 'TikTok không nhận giá này.', 12052570: 'Giá vượt mức TikTok cho phép.',
    12052393: 'Sản phẩm đang có khuyến mãi nên TikTok không cho giảm tồn kho.',
    12052165: 'Tồn kho mới không đủ cho chương trình khuyến mãi trên TikTok.',
    12052308: 'Sản phẩm đang khiếu nại, chưa sửa được.', 12052700: 'Cửa hàng TikTok chưa hoạt động.',
    12052535: 'Cửa hàng TikTok chưa cài kho nhận hàng trả lại.',
    11021009: 'TikTok không có hãng giao nào nhận gói này.', 11021012: 'TikTok báo địa chỉ khách không hợp lệ.',
    11021024: 'TikTok báo địa chỉ khách không hợp lệ.', 11021025: 'TikTok báo địa chỉ kho của shop không hợp lệ.',
    21011007: 'Khách đang yêu cầu hoàn hoặc hủy, xử lý trên TikTok trước.', 21011041: 'Đơn đã bị hủy trên TikTok.',
    21008025: 'Đơn này do kho TikTok giao, shop không xử lý.', 11034037: 'Hãng giao chưa tạo xong nhãn.',
    21042104: 'TikTok chưa đặt hãng nên chưa có nhãn.',
}


class TikTokError(Exception):
    """A clear refusal. Its text is safe to show."""

    def __init__(self, message, code=0):
        super().__init__(message)
        self.code = code


class TikTokUnknown(Exception):
    """No usable answer: the change may or may not have gone through."""


def sign(secret, path, query, body=b''):
    pairs = ''.join(f'{k}{query[k]}' for k in sorted(query) if k not in ('sign', 'access_token'))
    text = secret.encode() + path.encode() + pairs.encode() + body + secret.encode()
    return hmac.new(secret.encode(), text, hashlib.sha256).hexdigest()


def refusal(code, message):
    return TikTokError(ERRORS.get(code) or f'TikTok báo lỗi {code}: {str(message or "")[:200]}', code)


class TikTok:
    def __init__(self, cfg):
        self.cfg = cfg
        self.path = os.path.join(os.path.dirname(cfg.db_path), 'tiktok.json')
        self.lock = threading.RLock()
        self.tokens = {}
        try:
            with open(self.path, encoding='utf-8') as f:
                self.tokens = json.load(f)
        except FileNotFoundError:
            pass
        except (OSError, ValueError) as exc:
            log.error('cannot read the TikTok connection: %s', type(exc).__name__)

    @property
    def app_ready(self):
        return bool(self.cfg.tiktok_app_key and self.cfg.tiktok_app_secret and self.cfg.tiktok_service_id)

    @property
    def ready(self):
        # Tokens belong to the app that got them.
        return bool(self.app_ready and self.tokens.get('cipher') and self.tokens.get('app_key') == self.cfg.tiktok_app_key)

    @property
    def shop_name(self):
        return self.tokens.get('shop_name', '')

    def _save(self, tokens):
        part = self.path + '.part'
        with open(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), 'w', encoding='utf-8') as f:
            json.dump(tokens, f)
            f.flush()
            os.fsync(f.fileno())
        os.replace(part, self.path)
        self.tokens = tokens

    def forget(self):
        with self.lock:
            self.tokens = {}
            if os.path.exists(self.path):
                os.unlink(self.path)

    # ------------------------------------------------------------ connection
    def authorize_url(self, state):
        return self.cfg.tiktok_authorize_url + '?' + urlencode({'service_id': self.cfg.tiktok_service_id, 'state': state})

    @staticmethod
    def _read(req, timeout=20):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                raw = res.read()
        except urllib.error.HTTPError as exc:
            if exc.code >= 500:
                raise TikTokUnknown(f'HTTP {exc.code}') from None
            raw = exc.read()
        except (OSError, ValueError) as exc:
            raise TikTokUnknown(type(exc).__name__) from None
        try:
            data = json.loads(raw)
            code = data['code']
        except (ValueError, KeyError, TypeError):
            raise TikTokUnknown('bad response') from None
        if code != 0:
            raise refusal(code, data.get('message'))
        return data.get('data') or {}

    def _token(self, kind, **grant):
        c = self.cfg
        query = urlencode({'app_key': c.tiktok_app_key, 'app_secret': c.tiktok_app_secret, **grant})
        d = self._read(urllib.request.Request(f'{c.tiktok_auth_endpoint}/api/v2/token/{kind}?{query}'))
        try:
            return {'app_key': c.tiktok_app_key, 'access': d['access_token'], 'access_until': int(d['access_token_expire_in']),
                    'refresh': d['refresh_token'], 'refresh_until': int(d['refresh_token_expire_in']), 'user_type': d.get('user_type')}
        except (KeyError, TypeError, ValueError):
            raise TikTokUnknown('bad token response') from None

    def connect(self, auth_code):
        """Exchange the code TikTok sent back and pick the Vietnamese shop. Returns its name."""
        with self.lock:
            # "authorized_code" is TikTok's own spelling, not the usual OAuth word.
            t = self._token('get', auth_code=auth_code, grant_type='authorized_code')
            if t['user_type'] != 0:
                raise TikTokError('Tài khoản vừa đồng ý không phải tài khoản người bán.')
            shops = self._call('GET', '/authorization/202309/shops', token=t['access']).get('shops') or []
            shop = next((s for s in shops if s.get('region') == 'VN' and s.get('cipher')), None)
            if shop is None:
                raise TikTokError('Tài khoản này chưa có cửa hàng TikTok Shop Việt Nam.')
            self._save({**t, 'cipher': shop['cipher'], 'shop_id': shop['id'], 'shop_name': shop.get('name') or ''})
            return self.shop_name

    def _access(self, force=False):
        with self.lock:
            t = self.tokens
            if not self.ready:
                raise TikTokError('Chưa nối TikTok Shop.')
            left = t['access_until'] - time.time()
            if force or left < REFRESH_BEFORE:
                try:
                    self._save({**t, **self._token('refresh', refresh_token=t['refresh'], grant_type='refresh_token')})
                except (TikTokError, TikTokUnknown):
                    if force or left < 60:       # otherwise the present token still works
                        raise
            return self.tokens['access']

    # ------------------------------------------------------------ calls
    def _call(self, method, path, query=None, body=None, token=None):
        c = self.cfg
        q = {**(query or {}), 'app_key': c.tiktok_app_key, 'timestamp': int(time.time())}
        raw = b'' if body is None else json.dumps(body, separators=(',', ':')).encode()
        q['sign'] = sign(c.tiktok_app_secret, path, q, raw)
        return self._read(urllib.request.Request(
            c.tiktok_endpoint + path + '?' + urlencode(q), data=raw if method == 'POST' else None, method=method,
            headers={'Content-Type': 'application/json', 'x-tts-access-token': token, 'User-Agent': 'pgah-shop/1.0'}))

    def call(self, method, path, query=None, body=None):
        access = self._access()
        query = {**(query or {}), 'shop_cipher': self.tokens['cipher']}
        try:
            return self._call(method, path, query, body, access)
        except TikTokError as exc:
            if exc.code != TOKEN_EXPIRED:
                raise
        return self._call(method, path, query, body, self._access(force=True))

    def _pages(self, path, field, query, body):
        query, seen = {**query, 'page_size': 50}, set()
        while True:
            data = self.call('POST', path, query, body)
            yield from data.get(field) or ()
            token = data.get('next_page_token')
            if not token:
                return
            if token in seen:
                raise TikTokUnknown('repeated page')
            seen.add(token)
            query['page_token'] = token

    def products(self):
        """Full details of every product that still exists."""
        ids = [p['id'] for p in self._pages('/product/202502/products/search', 'products', {}, {'status': 'ALL'})
               if p.get('status') != 'DELETED']
        return [self.call('GET', '/product/202309/products/' + quote(i, safe='')) for i in ids]

    def stock(self, sku_ids):
        """{sku id: (available, held by TikTok orders, [warehouse ids])}"""
        out = {}
        for i in range(0, len(sku_ids), 50):
            data = self.call('POST', '/product/202309/inventory/search', body={'sku_ids': sku_ids[i:i + 50]})
            for p in data.get('inventory') or ():
                for s in p.get('skus') or ():
                    out[s['id']] = (int(s.get('total_available_quantity') or 0), int(s.get('total_committed_quantity') or 0),
                                    [w['warehouse_id'] for w in s.get('warehouse_inventory') or ()])
        return out

    def orders(self, since):
        """Orders changed since a unix time, oldest change first."""
        return self._pages('/order/202309/orders/search', 'orders',
                           {'sort_field': 'update_time', 'sort_order': 'ASC'}, {'update_time_ge': int(since)})

    def order(self, order_id):
        """One order as it is now."""
        found = self.call('GET', '/order/202309/orders', {'ids': order_id}).get('orders') or ()
        o = next((o for o in found if str(o.get('id')) == order_id), None)
        if o is None:
            raise TikTokError('TikTok không tìm thấy đơn này.')
        return o

    def ship(self, package_id):
        """Ask TikTok's courier to take the parcel. In Vietnam pickup or drop-off is set in Seller Center."""
        self._checked(self.call('POST', f'/fulfillment/202309/packages/{quote(package_id, safe="")}/ship', body={}))

    def label(self, package_id):
        """(address of the label's PDF, tracking number or ''). Only between booking and pickup."""
        d = self.call('GET', f'/fulfillment/202309/packages/{quote(package_id, safe="")}/shipping_documents',
                      {'document_type': 'SHIPPING_LABEL', 'document_size': 'A6'})
        if not d.get('doc_url'):
            raise TikTokUnknown('no label address')
        return d['doc_url'], str(d.get('tracking_number') or '')

    def download(self, url):
        if not url.startswith(('https://', self.cfg.tiktok_endpoint + '/')):
            raise TikTokUnknown('strange label address')
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'pgah-shop/1.0'}), timeout=30) as res:
                pdf = res.read(MAX_LABEL + 1)
        except (OSError, ValueError) as exc:
            raise TikTokUnknown(type(exc).__name__) from None
        if not pdf.startswith(b'%PDF') or len(pdf) > MAX_LABEL:
            raise TikTokUnknown('the label is not a PDF')
        return pdf

    @staticmethod
    def _checked(data):
        """Some calls answer "success" and list the refusals inside."""
        for err in data.get('errors') or ():
            inner = ((err.get('detail') or {}).get('extra_errors') or [err])[0]
            code = inner.get('code') or err.get('code')
            raise refusal(code, inner.get('message') or err.get('message'))

    def set_stock(self, product_id, sku_id, warehouse_id, quantity):
        self._checked(self.call('POST', f'/product/202309/products/{quote(product_id, safe="")}/inventory/update', body={
            'skus': [{'id': sku_id, 'inventory': [{'warehouse_id': warehouse_id, 'quantity': quantity}]}]}))

    def set_price(self, product_id, sku_id, amount):
        self._checked(self.call('POST', f'/product/202309/products/{quote(product_id, safe="")}/prices/update', body={
            'skus': [{'id': sku_id, 'price': {'amount': str(amount), 'currency': 'VND'}}]}))

    def set_selling(self, product_id, on):
        self._checked(self.call('POST', '/product/202309/products/' + ('activate' if on else 'deactivate'),
                                body={'product_ids': [product_id]}))
