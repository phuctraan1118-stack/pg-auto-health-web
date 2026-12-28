"""A small TikTok Shop for the tests: signed calls, tokens, products, stock and orders in memory."""
import hashlib
import hmac
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qsl, urlsplit

KEY, SECRET, CIPHER = 'appkey', 'appsecret', 'cipher/VN+1=='


def product(pid, sku, title, status='ACTIVATE', price='349000', qty=50, warehouses=('W1',), reasons=()):
    return {'id': pid, 'title': title, 'status': status, 'reasons': list(reasons), 'sku': sku, 'price': price,
            'qty': qty, 'warehouses': list(warehouses)}


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def out(self, data=None, code=0, message='Success', http=200):
        raw = json.dumps({'code': code, 'message': message, 'data': data if data is not None else {}, 'request_id': 'x'}).encode()
        self.send_response(http)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def tokens(self, s):
        s.serial += 1
        s.access = f'access{s.serial}'
        return {'access_token': s.access, 'access_token_expire_in': int(time.time()) + s.life, 'refresh_token': f'refresh{s.serial}',
                'refresh_token_expire_in': int(time.time()) + 10 ** 7, 'open_id': 'o', 'seller_name': 'x', 'user_type': s.user_type}

    def handle_call(self, body):
        s, url = self.server.shop, urlsplit(self.path)
        q, path = dict(parse_qsl(url.query, keep_blank_values=True)), url.path
        s.calls.append((path, json.loads(body) if body else None, q))
        if s.down:
            return self.out(http=502)
        if path.startswith('/api/v2/token/'):
            good = q['app_key'] == KEY and q['app_secret'] == SECRET and (
                q == {**q, 'grant_type': 'authorized_code', 'auth_code': 'good'} if path.endswith('get')
                else q == {**q, 'grant_type': 'refresh_token', 'refresh_token': f'refresh{s.serial}'})
            return self.out(self.tokens(s)) if good else self.out(code=36004004, message='bad code')
        if path == '/label.pdf':
            self.send_response(200); self.end_headers(); self.wfile.write(s.pdf); return None
        pairs = ''.join(k + q[k] for k in sorted(q) if k != 'sign')
        want = hmac.new(SECRET.encode(), (SECRET + path + pairs).encode() + body + SECRET.encode(), hashlib.sha256).hexdigest()
        if q.get('sign') != want or abs(time.time() - int(q['timestamp'])) > 300:
            return self.out(code=106001, message='sign is invalid')
        if self.headers['x-tts-access-token'] != s.access:
            return self.out(code=105002, message='Expired credentials')
        if path == '/authorization/202309/shops':
            return self.out({'shops': [{'id': 'S0', 'name': 'Other', 'region': 'US', 'cipher': 'c0'},
                                       {'id': s.shop_id, 'name': 'PG Auto Health', 'region': s.region, 'cipher': CIPHER}]})
        if q.get('shop_cipher') != CIPHER:
            return self.out(code=105005, message='no shop')
        data = json.loads(body) if body else {}
        if path == '/product/202502/products/search':
            return self.page(q, s.products, 'products', lambda p: {'id': p['id'], 'status': p['status']})
        if path == '/order/202309/orders/search':
            rows = sorted((o for o in s.orders if o['update_time'] >= data['update_time_ge']), key=lambda o: o['update_time'])
            return self.page(q, rows, 'orders', lambda o: o)
        if path == '/order/202309/orders':
            return self.out({'orders': [o for o in s.orders if o['id'] in q['ids'].split(',')]})
        if path.startswith('/fulfillment/202309/packages/'):
            return self.fulfil(path.split('/')[4], path.split('/')[5], data)
        if path == '/product/202309/inventory/search':
            return self.out({'inventory': [{'product_id': p['id'], 'skus': [{
                'id': p['sku'], 'total_available_quantity': p['qty'], 'total_committed_quantity': 0,
                'warehouse_inventory': [{'warehouse_id': w, 'available_quantity': p['qty']} for w in p['warehouses']]}]}
                for p in s.products if p['sku'] in data['sku_ids']]})
        if path in ('/product/202309/products/activate', '/product/202309/products/deactivate'):
            for p in s.products:
                if p['id'] in data['product_ids']:
                    p['status'] = 'PENDING' if path.endswith('/activate') else 'SELLER_DEACTIVATED'
            return self.out()
        part = path.split('/')
        p = next((p for p in s.products if p['id'] == part[4]), None)
        if len(part) == 5 and p:
            return self.out({'id': p['id'], 'title': p['title'], 'status': p['status'], 'main_images': [],
                             'audit_failed_reasons': [{'reasons': p['reasons']}] if p['reasons'] else [],
                             'skus': [{'id': p['sku'], 'seller_sku': 'PG-OBD', 'price': {'currency': 'VND', 'sale_price': p['price']}}]})
        if path.endswith('/prices/update'):
            if s.promotion:
                return self.out(code=12052038, message='locked by promotion')
            p['price'] = data['skus'][0]['price']['amount']
            return self.out()
        if path.endswith('/inventory/update'):
            if s.stock_error:        # answers "success" with the refusal inside, as the real one may
                return self.out({'errors': [{'code': s.stock_error, 'message': 'x', 'detail': {'sku_id': p['sku']}}]})
            p['qty'] = data['skus'][0]['inventory'][0]['quantity']
            return self.out()
        return self.out(code=404, message='unknown path')

    def fulfil(self, package, what, data):
        s = self.server.shop
        o = next((o for o in s.orders if package in [p['id'] for p in o.get('packages', ())]), None)
        if o is None: return self.out(code=21011001, message='Package not found')
        if what == 'ship':
            if s.ship_error: return self.out(code=s.ship_error, message='refused')
            if o['status'] != 'AWAITING_SHIPMENT': return self.out(code=21011040, message='already shipped')
            s.shipped.append((package, data))
            o.update(status='AWAITING_COLLECTION', tracking_number='86' + package, shipping_provider='J&T Express')
            return self.out(http=502) if s.lost else self.out()
        if s.label_error: return self.out(code=s.label_error, message='no label')
        if o['status'] == 'AWAITING_SHIPMENT': return self.out(code=21042104, message='not shipped')
        self.out({'doc_url': s.url + '/label.pdf', 'tracking_number': o['tracking_number']})

    def page(self, q, rows, field, view):
        start = int(q.get('page_token') or 0)
        size = min(int(q['page_size']), self.server.shop.page)
        more = start + size < len(rows)
        self.out({field: [view(r) for r in rows[start:start + size]], 'next_page_token': str(start + size) if more else ''})

    def do_GET(self): self.handle_call(b'')
    def do_POST(self): self.handle_call(self.rfile.read(int(self.headers.get('Content-Length') or 0)))


class FakeTikTok:
    def __init__(self):
        self.calls, self.products, self.orders = [], [], []
        self.serial, self.access, self.life, self.user_type = 0, '', 7 * 86400, 0
        self.region, self.shop_id, self.page = 'VN', 'S1', 50
        self.down, self.promotion, self.stock_error = False, False, 0
        self.shipped, self.ship_error, self.label_error, self.lost, self.pdf = [], 0, 0, False, b'%PDF-1.4 label'
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
        self.server.shop = self
        threading.Thread(target=self.server.serve_forever, args=(.02,), daemon=True).start()
        self.url = f'http://127.0.0.1:{self.server.server_port}'

    def buy(self, sku, units=1, status='AWAITING_SHIPMENT', at=None, take=True):
        """A buyer orders: TikTok takes the units off its own number at once."""
        at = at or time.time()
        order = {'id': f'O{len(self.orders) + 1}', 'status': status, 'create_time': int(at), 'update_time': int(at),
                 'line_items': [{'id': f'L{i}', 'sku_id': sku, 'display_status': status} for i in range(units)]}
        self.orders.append(order)
        for p in self.products:
            if take and p['sku'] == sku:
                p['qty'] -= units
        return order

    def order(self, ref, sku='K1', units=1, **kw):
        """An order as the real one looks when TikTok ships it."""
        o = self.buy(sku, units, **{k: kw.pop(k) for k in ('status', 'at') if k in kw})
        o.update({'id': ref, 'shipping_type': 'TIKTOK', 'fulfillment_type': 'FULFILLMENT_BY_SELLER', 'is_cod': True, 'packages': [{'id': '55' + ref[-6:]}],
                  'payment': {'currency': 'VND', 'total_amount': str(349000 * units)}, 'rts_sla_time': int(time.time()) + 86400,
                  'recipient_address': {'name': 'V** Bi Mat', 'phone_number': '(+84)912***678', 'full_address': '12 Pho Kin', 'district_info': [
                      {'address_level': 'L0', 'address_name': 'Việt Nam'}, {'address_level': 'L1', 'address_name': 'Thành phố Hải Phòng'}]}}, **kw)
        for i in o['line_items']: i['product_name'] = 'Bộ ELM327'
        return o

    def set(self, order, status):
        order.update(status=status, update_time=int(time.time()))
        for i in order['line_items']: i['display_status'] = status

    def pushes(self):
        return [b['skus'][0]['inventory'][0]['quantity'] for p, b, _ in self.calls if p.endswith('/inventory/update')]

    def close(self):
        self.server.shutdown()
        self.server.server_close()
