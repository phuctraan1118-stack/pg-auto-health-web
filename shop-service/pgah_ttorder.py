"""Marketplace orders in the shop's own books: TikTok Shop, typed in or booked by pgah_ttship, and Shopee, typed in.

The marketplace books the courier and collects the money, so these orders never reach GHTK, the buyer's
mails, the address review or the bot. In `orders` they have method 'tiktok' or 'shopee', the
marketplace's order number in channel_ref (unique) and its courier in carrier/carrier_code; ship_label
stays empty.
Status is 'cod' until the delivery, which the owner marks or the connection reads. The payout is
unknown (NULL) until the owner types it in.

Stock: Shopee orders count from `orders` itself. A TikTok order has one row "<order number>:hand" in stock_holds. Once the connection reads the same order for a
product that follows the shared count, that row takes over, so no kit is counted twice.
"""
import html
import re
from urllib.parse import urlencode

from pgah_admin import ADMIN, MARKETS, bucket, money, now_iso, when
from pgah_channels import HAND, whole
from pgah_icons import icon
from pgah_address import WARDS, plain

NEW = {m: f'{ADMIN}/new/{m}' for m in MARKETS}
ACTION = ADMIN + '/market'
ORDER_URL = 'https://seller-vn.tiktok.com/order/detail?shop_region=VN&order_no='
SHOPEE_URL = 'https://banhang.shopee.vn/portal/sale/order'      # Shopee's order pages use an internal number, so only the list can be opened
REF_RE = {'tiktok': re.compile(r'^[0-9]{15,22}$'), 'shopee': re.compile(r'^[0-9]{6}[0-9A-Z]{6,8}$')}
REF_HINT = {'tiktok': ('Dãy số ở đầu trang đơn trên TikTok', 'Mã đơn TikTok là dãy số ở đầu trang đơn, từ 15 số trở lên.'),
            'shopee': ('Bắt đầu bằng 6 số, ví dụ 261228ABCD1234', 'Mã đơn Shopee bắt đầu bằng 6 số, sau đó là chữ và số.')}
INCOME_HINT = {'tiktok': 'Dòng Thu nhập ước tính', 'shopee': 'Dòng doanh thu ước tính của đơn, chưa biết thì để trống'}
CARRIER = {'tiktok': 'J&T Express', 'shopee': 'SPX Express'}
CARRIER_CODE_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._\-]{4,39}$')
MAX_QTY = 50
MAX_AMOUNT = 99_999_999
FIELDS = ('ref', 'carrier', 'carrier_code', 'name', 'province', 'qty', 'amount', 'income')
COLUMNS = {
    'channel_ref': 'TEXT',         # the marketplace's order number
    'channel_income': 'INTEGER',   # what it pays out of `amount`, by its own estimate
    'carrier': 'TEXT', 'carrier_code': 'TEXT',
}
INDEX = 'CREATE UNIQUE INDEX IF NOT EXISTS orders_channel_ref ON orders(channel_ref) WHERE channel_ref IS NOT NULL'


def kept(r):
    """What the marketplace keeps of the buyer's money."""
    return r['amount'] - r['channel_income'] if r['channel_income'] is not None else 0


class TikTokOrderMixin:
    """Needs cfg, store, stock_left and _shell from App."""

    def tiktok_hold(self, db, code):
        """Kits of a hand-recorded order follow its state: a cancelled one gives them back."""
        r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
        if r['method'] == 'tiktok':
            db.execute('UPDATE stock_holds SET qty=? WHERE ref=?', (0 if r['fulfilment'] == 'cancelled' else r['qty'], f'{r["channel_ref"]}:{HAND}'))

    def market_order(self, form, market='tiktok'):
        """Record one typed order. Shopee's may still lack the courier, the province and the payout. Returns (code, message), or (None, {field: error})."""
        import pgah_shop as shop
        f = {k: shop.clean(form.get(k), 80) for k in FIELDS}
        f['ref'] = re.sub(r'\s', '', f['ref']).upper()
        site, later = MARKETS[market], market == 'shopee'
        qty = whole(f['qty'], 1, MAX_QTY)
        amount, income = (whole(f[k].replace('₫', 'đ'), 0, MAX_AMOUNT) for k in ('amount', 'income'))
        errors = {}
        if not REF_RE[market].match(f['ref']):
            errors['ref'] = REF_HINT[market][1]
        if not CARRIER_CODE_RE.match(f['carrier_code']) and (f['carrier_code'] or not later):
            errors['carrier_code'] = 'Mã vận đơn chưa đúng.'
        if len(f['carrier']) < 2:
            errors['carrier'] = 'Nhập tên hãng vận chuyển.'
        if f['province'] not in WARDS and (f['province'] or not later):
            errors['province'] = 'Chọn tỉnh, thành phố.'
        if qty is None:
            errors['qty'] = f'Số lượng từ 1 đến {MAX_QTY}.'
        if not amount:
            errors['amount'] = 'Nhập số tiền, ví dụ 349.000.'
        if income is None and (f['income'] or not later):
            errors['income'] = 'Số tiền chưa đúng, ví dụ 300.000.' if later else 'Nhập số tiền TikTok ghi ở mục Thu nhập ước tính.'
        elif income is not None and amount and income > amount:
            errors['income'] = 'Số này không thể lớn hơn tiền khách trả.'
        if errors:
            return None, errors
        code, old = self._market_insert(qty, amount, f['ref'], f['name'], f['province'], f['carrier'], f['carrier_code'], income, 'created_by_hand', market)
        if old:
            return code, f'Đơn {site} này đã được nhập trước đó, mã {code}.'
        with self.store.connect() as db:
            left = self.stock_left(db)
        return code, f'Đã lưu đơn {code}.' + (f' Lưu ý: đơn đã nhận nhiều hơn số hàng có {-left} bộ.' if left is not None and left < 0 else '')

    def tiktok_record(self, o, track):
        """Record an order as TikTok gave it. Returns its code, also when it was recorded before."""
        import pgah_shop as shop
        from pgah_ttship import amount_of, province_of, units_of
        units = units_of(o)
        carrier = o.get('shipping_provider') or next((i['shipping_provider_name'] for i in units if i.get('shipping_provider_name')), '')
        name = (o.get('recipient_address') or {}).get('name')
        return self._market_insert(max(len(units), 1), amount_of(o), str(o['id']), shop.clean(name, 80), province_of(o), shop.clean(carrier, 80) or 'hãng của TikTok',
                                   shop.clean(track, 40), None, 'created_by_tiktok')[0]

    def _market_insert(self, qty, amount, ref, name, province, carrier, track, income, kind, market='tiktok'):
        """(code, was it there already)"""
        import pgah_shop as shop
        bps, now = self.cfg.vat_rate_bps, now_iso()
        row = dict(created_at=now, updated_at=now, status='cod', sku=self.cfg.sku, qty=qty, unit_price=amount // qty, shipping_fee=0,
                   amount=amount, vat_rate_bps=bps, vat_amount=(amount * bps + (10000 + bps) // 2) // (10000 + bps), vat_included=1,
                   name=name or f'Khách {MARKETS[market]}', phone='', email='', address='', ward='', province=province, method=market,
                   notified=2, channel_ref=ref, channel_income=income, carrier=carrier, carrier_code=track)
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            old = db.execute('SELECT code FROM orders WHERE channel_ref=?', (ref,)).fetchone()
            if old:
                return old['code'], True
            code = shop.new_code()
            while db.execute('SELECT 1 FROM orders WHERE code=?', (code,)).fetchone():
                code = shop.new_code()
            row['code'] = code
            db.execute(f'INSERT INTO orders({",".join(row)}) VALUES({",".join("?" * len(row))})', list(row.values()))
            if market == 'tiktok' and not self.tiktok_counted(db, ref):
                db.execute('INSERT INTO stock_holds(ref,sku_id,qty) VALUES(?,?,?)', (f'{ref}:{HAND}', HAND, qty))
            self.store.event(db, code, kind, {'amount': amount, 'qty': qty, 'method': market, 'ref': ref})
        self.channels_wake.set()
        return code, False

    def market_income(self, code, text):
        r, income = self.order_row(code), whole((text or '').replace('₫', 'đ'), 0, MAX_AMOUNT)
        if income is None or income > r['amount']:
            return f'Số tiền {MARKETS[r["method"]]} trả về chưa đúng.'
        with self.store.connect() as db:
            db.execute('UPDATE orders SET channel_income=?, updated_at=? WHERE code=?', (income, now_iso(), code))
            self.store.event(db, code, 'market_income', {'from': r['channel_income'], 'to': income})
        return f'Đã lưu số tiền {MARKETS[r["method"]]} trả về.'

    def market_carrier(self, code, carrier, track):
        import pgah_shop as shop
        carrier, track = shop.clean(carrier, 80), shop.clean(track, 40)
        if len(carrier) < 2 or not CARRIER_CODE_RE.match(track):
            return 'Hãng giao hoặc mã vận đơn chưa đúng.'
        with self.store.connect() as db:
            db.execute('UPDATE orders SET carrier=?, carrier_code=?, updated_at=? WHERE code=?', (carrier, track, now_iso(), code))
            self.store.event(db, code, 'market_carrier', {'carrier': carrier, 'code': track})
        return 'Đã lưu mã vận đơn.'

    def admin_market_action(self, action, form):
        """Returns (order code or None, message)."""
        r = self.order_row(form.get('code', ''))
        if r is None or r['method'] not in MARKETS:
            return None, 'Không tìm thấy đơn này.'
        if action == 'income':
            return r['code'], self.market_income(r['code'], form.get('income'))
        if action == 'carrier' and r['method'] == 'shopee':
            return r['code'], self.market_carrier(r['code'], form.get('carrier'), form.get('carrier_code'))
        return r['code'], 'Thao tác không hợp lệ.'

    # ------------------------------------------------------------ pages
    @staticmethod
    def new_order_tabs(on):
        return '<nav class="seg" aria-label="Loại đơn">' + ''.join(
            f'<a href="{href}"{" aria-current=page" if key == on else ""}>{text}</a>'
            for key, href, text in (('zalo', f'{ADMIN}/new', 'Zalo, điện thoại'), ('tiktok', NEW['tiktok'], 'TikTok Shop'), ('shopee', NEW['shopee'], 'Shopee'))) + '</nav>'

    def admin_market_page(self, market='tiktok', form=None, errors=None):
        site, later = MARKETS[market], market == 'shopee'
        e, errors = html.escape, errors or {}
        f = {k: (form or {}).get(k, '') for k in FIELDS}
        if not form:
            f.update(carrier=CARRIER[market], qty='1', amount=money(self.cfg.price)[:-1])

        def field(k, title, hint='', extra=' required', control=''):
            control = control or f'<input id="t-{k}" name="{k}" value="{e(f[k])}" maxlength="80" autocomplete="off"{extra}>'
            note = f'<small class="bad" role="alert">{e(errors[k])}</small>' if k in errors else f'<small>{hint}</small>' if hint else ''
            return f'<div><label for="t-{k}">{title}</label>{control}{note}</div>'

        digits = ' required inputmode="numeric"'
        province = ('<select id="t-province" name="province"' + ('' if later else ' required') + '><option value="">Chọn</option>' + ''.join(
            f'<option{" selected" if p == f["province"] else ""}>{e(p)}</option>' for p in sorted(WARDS, key=plain)) + '</select>')
        main = ('<header><div><h1>Thêm đơn</h1><p>' + ('Shopee đặt hãng giao và thu tiền.' if later else 'TikTok đã đặt hãng giao và thu tiền.') + ' Trang này chỉ ghi lại đơn, không gửi GHTK.</p></div></header>'
                + self.new_order_tabs(market)
                + ('<div class="msg note" role="alert">Chưa lưu đơn. Xem lại ô có dòng chữ đỏ.</div>' if errors else '')
                + f'<section class="card"><form method="post" action="{NEW[market]}"><div class="grid">'
                + field('ref', f'Mã đơn {site}', REF_HINT[market][0], ' required' if later else digits)
                + field('carrier_code', 'Mã vận đơn', 'Chưa có thì để trống, điền sau' if later else 'Bấm Thông tin kho vận trên trang đơn', '' if later else ' required')
                + field('carrier', 'Hãng vận chuyển') + field('qty', 'Số bộ ELM327', extra=f' required type="number" min="1" max="{MAX_QTY}"')
                + field('amount', 'Khách trả (đồng)', 'Tiền hàng khách trả, không tính phí giao' if later else 'Dòng Tổng cộng', digits)
                + field('income', f'{site} trả về shop (đồng)', INCOME_HINT[market], ' inputmode="numeric"' if later else digits)
                + field('name', 'Tên khách', 'Để trống cũng được', '') + field('province', 'Tỉnh/Thành phố', 'Chưa rõ thì để trống' if later else '', control=province)
                + '</div><button class="main">Lưu đơn ' + site + '</button></form></section>')
        return self._shell(f'Thêm đơn {site}', f'<div class="narrow">{main}</div>', '')

    def admin_market_save(self, form, market='tiktok'):
        """Returns (address to open, None) or (None, page with the errors)."""
        code, result = self.market_order(form, market)
        if code is None:
            return None, self.admin_market_page(market, form, result)
        return f'{ADMIN}?' + urlencode({'tab': bucket(self.order_row(code)), 'open': code, 'msg': result}), None

    def market_step(self, r, value, button, cls='', confirm='', back=''):
        ask = f' data-confirm="{html.escape(confirm)}"' if confirm else ''
        return (f'<form method="post" action="{ADMIN}/orders/{html.escape(r["code"])}"{ask}><input type="hidden" name="fulfilment" value="{value}">'
                + (f'<input type="hidden" name="back" value="{back}">' if back else '') + f'<button class="{cls}">{button}</button></form>')

    def market_panel(self, r, back):
        e = html.escape
        b, carrier = bucket(r), e(r['carrier'])
        site, shopee = MARKETS[r['method']], r['method'] == 'shopee'
        fold = lambda action, inner: f'<form method="post" action="{ACTION}/{action}"><input type="hidden" name="code" value="{e(r["code"])}">{inner}<button class="soft">Lưu</button></form>'
        known = r['channel_income'] is not None
        done, gone = r['fulfilment'] == 'done', r['fulfilment'] in ('shipped', 'done', 'returned')
        out = [f'<aside><div class="head"><div><h2>{e(r["code"])}</h2>{self._tag(r)}</div><a href="{e(back)}" aria-label="Đóng">{icon("close", 22)}</a></div>'
               f'<div class="who"><strong>{e(r["name"])}</strong><div>{icon("pin", 17)}<span>{e(r["province"]) or "Chưa rõ tỉnh, thành"}</span></div>'
               f'<div class="acts"><a class="btn soft" target="_blank" rel="noopener" href="{SHOPEE_URL if shopee else ORDER_URL + e(r["channel_ref"])}">{icon("store")}{"Mở Kênh Người Bán" if shopee else "Mở đơn trên TikTok"}</a>'
               + (f'<button type="button" class="soft" data-copy="{e(r["channel_ref"])}">{icon("copy")}Chép mã đơn</button>' if shopee else '') + '</div></div>'
               f'<dl class="box"><dt>Mã đơn {site}</dt><dd>{e(r["channel_ref"])}</dd><dt>Hãng giao</dt><dd>{carrier}</dd><dt>Mã vận đơn</dt><dd>{e(r["carrier_code"]) or "Chưa nhập"}</dd>'
               f'<dt>Hàng</dt><dd>{r["qty"]} bộ ELM327</dd></dl>'
               f'<dl class="box"><dt>Khách trả</dt><dd>{money(r["amount"])}</dd><dt>{site} giữ</dt><dd>{money(kept(r)) if known else "Chưa nhập"}</dd><dt>{site} trả về shop</dt><dd><b>{money(r["channel_income"]) if known else "Chưa nhập"}</b></dd></dl>',
               '' if shopee else self.label_box(r),
               '<h3>Hành trình đơn</h3><ol class="steps">' + ''.join(
                   f'<li class="{"ok" if ok else ""}">{text}{f"<small>{e(note)}</small>" if note else ""}</li>' for text, note, ok in (
                       ('Ghi đơn vào hệ thống', when(r['created_at']), True), (f'Giao cho {carrier}', '', gone),
                       ('Khách đã nhận hàng', when(r['done_at']) if done else '', done))) + '</ol>']
        options = ''.join(f'<option value="{k}"{" selected" if r["fulfilment"] == k else ""}>{t}</option>' for k, t in (
            ('new', 'Chưa giao cho hãng'), ('shipped', 'Đang giao'), ('done', 'Khách đã nhận'), ('cancelled', 'Đã hủy'), ('returned', 'Khách trả hàng')))
        out.append(f'<div class="folds"><details><summary>Đổi trạng thái bằng tay</summary><form method="post" action="{ADMIN}/orders/{e(r["code"])}">'
                   f'<label for="ff">Trạng thái</label><select id="ff" name="fulfilment">{options}</select><button class="soft">Lưu</button></form></details>'
                   + ('<details><summary>' + ('Sửa' if r['carrier_code'] else 'Nhập') + ' mã vận đơn</summary>' + fold('carrier', f'<label for="cr">Hãng vận chuyển</label><input id="cr" name="carrier" value="{e(r["carrier"])}" maxlength="80" required>'
                      f'<label for="cc">Mã vận đơn</label><input id="cc" name="carrier_code" value="{e(r["carrier_code"])}" maxlength="40" autocomplete="off" required>') + '</details>' if shopee else '')
                   + f'<details><summary>{"Sửa" if known else "Nhập"} tiền {site} trả về</summary>'
                   + fold('income', f'<label for="inc">{"Dòng doanh thu ước tính của đơn trên Shopee" if shopee else "Dòng Thu nhập ước tính trên trang đơn TikTok"}</label><input id="inc" name="income" inputmode="numeric" autocomplete="off" required>')
                   + '</details></div>')
        if b == 'hand':
            out.append('<div class="foot">' + self.market_step(r, 'shipped', f'{icon("truck", 20)}Đã giao cho {carrier}', 'main')
                       + f'<small>{"TikTok tự cập nhật khi hãng quét gói hàng, không cần bấm." if self.tiktok.ready and not shopee else "Bấm sau khi hãng lấy gói hàng. Nhãn in trên " + site + "."}</small></div>')
        elif b == 'moving':
            out.append('<div class="foot">' + self.market_step(r, 'done', 'Khách đã nhận hàng', 'main')
                       + '<small>Xem trạng thái trên ' + site + ' rồi bấm. Tiền vào Doanh thu từ lúc này.</small></div>')
        return ''.join(out) + '</aside>'
