"""GHTK (Giao Hàng Tiết Kiệm) open API client for the shop service.

Docs: https://api.ghtk.vn/docs/ . Standard library only. The API token comes from
the environment (GHTK_TOKEN) and is never logged or shown.
"""
import json
import logging
import re
import urllib.error
import unicodedata
import urllib.request
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode

log = logging.getLogger('pgah-shop.ghtk')
VN = timezone(timedelta(hours=7))

STATUS = {
    -1: 'Đã hủy vận đơn', 1: 'Chưa tiếp nhận', 2: 'Đã tiếp nhận', 3: 'Đã lấy hàng', 4: 'Đang giao hàng',
    5: 'Đã giao hàng', 6: 'Đã giao, đã đối soát', 7: 'Không lấy được hàng', 8: 'Hoãn lấy hàng',
    9: 'Không giao được hàng', 10: 'Hoãn giao hàng', 11: 'Đã đối soát trả hàng', 12: 'Đang đến lấy hàng',
    13: 'Đơn bồi hoàn', 20: 'Đang trả hàng về shop', 21: 'Đã trả hàng về shop',
}
WAITING = (1, 2, 8, 12)          # created, parcel still at the shop; also the only states GHTK lets us cancel
MOVING = (3, 4, 10)
DELIVERED = (5, 6)
FAILED = (-1, 7, 9, 11, 13, 20, 21)
# Delivery-delay reasons the shop has to act on: unreachable, moved, wrong address, wrong phone.
ACTION_REASONS = ('122', '124', '125', '1200')


class GhtkError(Exception):
    """A clear refusal by GHTK: nothing was created or changed."""

    def __init__(self, message, code='', data=None):
        super().__init__(message)
        self.code = code
        self.data = data or {}


class GhtkUnknown(Exception):
    """No usable answer (timeout, network, 5xx): the request may or may not have gone through."""


def parse_time(value):
    """GHTK time -> aware ISO string in Vietnam time, or None."""
    try:
        t = datetime.fromisoformat(str(value).strip().replace('Z', '+00:00'))
    except (TypeError, ValueError):
        return None
    if t.tzinfo is None:
        t = t.replace(tzinfo=VN)
    return t.astimezone(VN).isoformat(timespec='seconds')


def to_int(value, default=None):
    try:
        return int(float(value))
    except (TypeError, ValueError, OverflowError):
        return default


WARD_TYPE_RE = re.compile(r'(phường|xã|thị trấn|đặc khu)\b', re.I)
WARD_SHORT_RE = re.compile(r'(p|x|tt)(?:\.\s*|\s+)(?=\S)', re.I)
WARD_FULL = {'p': 'Phường', 'x': 'Xã', 'tt': 'Thị trấn'}


def clean_order(order):
    """Copy of the order as it is sent to GHTK: tidy commas and spaces, Vietnamese phone starting with 0."""
    o = dict(order)
    for k in ('address', 'ward', 'province'):
        text = re.sub(r'\s+', ' ', unicodedata.normalize('NFC', o[k] or ''))
        o[k] = re.sub(r'\s*,(?:\s*,)*\s*', ', ', text).strip(' ,')
    digits = re.sub(r'\D', '', o['phone'] or '')
    m = re.fullmatch(r'840?([1-9]\d{8,9})', digits)
    if m:
        o['phone'] = '0' + m[1]
    return o


def ward_guesses(ward):
    """Full names to try for a ward typed without its type ("Phú Mỹ", "P. Phú Mỹ")."""
    if not ward or WARD_TYPE_RE.match(ward):
        return []
    m = WARD_SHORT_RE.match(ward)
    if m:
        return [f'{WARD_FULL[m[1].lower()]} {ward[m.end():]}']
    return [f'{t} {ward}' for t in ('Phường', 'Xã', 'Đặc khu')]


class Ghtk:
    def __init__(self, cfg):
        self.cfg = cfg

    def _open(self, method, path, query=None, body=None, timeout=20):
        url = self.cfg.ghtk_endpoint + path + ('?' + urlencode(query, doseq=True) if query else '')
        headers = {'Token': self.cfg.ghtk_token, 'X-Client-Source': self.cfg.ghtk_partner,
                   'Accept': '*/*', 'User-Agent': 'pgah-shop/1.0'}
        data = None
        if body is not None:
            data = json.dumps(body, ensure_ascii=False).encode()
            headers['Content-Type'] = 'application/json'
        elif method == 'POST':
            data = b''
        req = urllib.request.Request(url, data=data, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as res:
                return res.headers.get('Content-Type', ''), res.read()
        except urllib.error.HTTPError as exc:
            raw = exc.read()
            if exc.code in (401, 403):
                raise GhtkError('GHTK từ chối mã kết nối. Kiểm tra lại mã và quyền của mã trên GHTK.', 'AUTH')
            if exc.code >= 500:
                raise GhtkUnknown(f'HTTP {exc.code}')
            return exc.headers.get('Content-Type', ''), raw
        except (OSError, ValueError) as exc:   # URLError, timeout, reset, broken HTTP
            raise GhtkUnknown(type(exc).__name__)

    def _json(self, *args, **kw):
        _, raw = self._open(*args, **kw)
        try:
            data = json.loads(raw.decode())
            assert isinstance(data, dict)
        except Exception:
            raise GhtkUnknown('bad response')
        if data.get('success') is not True:
            err = data.get('error') if isinstance(data.get('error'), dict) else {}
            raise GhtkError(str(data.get('message') or 'GHTK báo lỗi.')[:300],
                            str(err.get('code') or data.get('error_code') or ''), err)
        return data

    def fee(self, order, weight_g, value):
        c = self.cfg
        query = {'pick_province': c.ghtk_pick_province, 'pick_ward': c.ghtk_pick_ward,
                 'pick_address': c.ghtk_pick_address, 'address': order['address'], 'ward': order['ward'] or '',
                 'province': order['province'], 'weight': weight_g, 'value': value,
                 'transport': c.ghtk_transport, 'tags[]': c.ghtk_tags}
        if c.ghtk_pick_address_id:
            query['pick_address_id'] = c.ghtk_pick_address_id
        fee = self._json('GET', '/services/shipment/fee', query=query, timeout=12).get('fee') or {}
        if fee.get('delivery') is False:
            raise GhtkError('GHTK chưa giao đến địa chỉ này.', 'NO_DELIVERY')
        amount = to_int(fee.get('fee'))
        if amount is None:
            raise GhtkUnknown('no fee')
        return amount

    def resolve(self, order, weight_g, value):
        """(ward name GHTK delivers to, fee). GHTK's API refuses a ward without its type, so when the
        typed name is refused try the full names, and accept only an unambiguous match."""
        try:
            return order['ward'], self.fee(order, weight_g, value)
        except GhtkError as exc:
            if exc.code != 'NO_DELIVERY':
                raise
        found = []
        for ward in ward_guesses(order['ward']):
            try:
                found.append((ward, self.fee({**order, 'ward': ward}, weight_g, value)))
            except GhtkError as exc:
                if exc.code != 'NO_DELIVERY':
                    raise
        if len(found) == 1:
            return found[0]
        if found:
            raise GhtkError('GHTK có ' + ' và '.join(w for w, _ in found)
                            + '. Hỏi khách rồi ghi đúng ở "Sửa người nhận".', 'NO_DELIVERY')
        raise GhtkError('GHTK chưa giao đến địa chỉ này. Xem lại Phường/Xã ở "Sửa người nhận".', 'NO_DELIVERY')

    def create(self, partner_id, order, weight_g, value, product_name):
        """Create the shipment. The shop pays shipping and nothing is collected from the buyer."""
        c = self.cfg
        payload = {
            'products': [{'name': product_name, 'weight': round(weight_g / 1000 / order['qty'], 4),
                          'quantity': order['qty'], 'price': order['unit_price']}],
            'order': {
                'id': partner_id,
                'pick_name': c.ghtk_pick_name, 'pick_address': c.ghtk_pick_address,
                'pick_ward': c.ghtk_pick_ward, 'pick_province': c.ghtk_pick_province, 'pick_tel': c.ghtk_pick_tel,
                'name': order['name'], 'tel': order['phone'], 'address': order['address'],
                'ward': order['ward'] or '', 'province': order['province'], 'hamlet': 'Khác',
                'is_freeship': 1, 'pick_money': 0, 'value': value, 'total_weight': weight_g / 1000,
                'transport': c.ghtk_transport, 'pick_option': 'cod', 'tags': c.ghtk_tags,
                'note': (order['note'] or '')[:120],
            },
        }
        if c.ghtk_pick_address_id:
            payload['order']['pick_address_id'] = c.ghtk_pick_address_id
        if order['district']:
            payload['order']['district'] = order['district']
        res = self._json('POST', '/services/shipment/order', body=payload, timeout=30).get('order') or {}
        if not res.get('label'):
            raise GhtkUnknown('no label')
        return res

    def track(self, label):
        return self._json('GET', '/services/shipment/v2/' + quote(label, safe=''), timeout=12).get('order') or {}

    def cancel(self, label):
        self._json('POST', '/services/shipment/cancel/' + quote(label, safe=''), timeout=20)

    def label_pdf(self, label):
        ctype, raw = self._open('GET', '/services/label/' + quote(label, safe=''),
                                query={'original': 'portrait', 'page_size': 'A6'}, timeout=30)
        if raw[:5] == b'%PDF-':
            return raw
        try:
            message = json.loads(raw.decode()).get('message')
        except Exception:
            message = None
        raise GhtkError(str(message or 'GHTK chưa trả về nhãn.')[:300])
