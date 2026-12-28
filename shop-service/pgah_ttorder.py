"""TikTok Shop orders in the shop's own books, typed in by the owner or booked by pgah_ttship.

TikTok books the courier and collects the money, so these orders never reach GHTK, the buyer's mails,
the address review or the bot. In `orders` they have method 'tiktok', TikTok's order number in
channel_ref (unique) and TikTok's courier in carrier/carrier_code; ship_label stays empty.
Status is 'cod' until the delivery, which the owner marks or the connection reads. TikTok's payout is
unknown (NULL) for orders the connection recorded, until the owner types it in.

Stock: one row "<order number>:hand" in stock_holds. Once the connection reads the same order for a
product that follows the shared count, that row takes over, so no kit is counted twice.
"""
import html
import re
from urllib.parse import urlencode

from pgah_admin import ADMIN, bucket, money, now_iso, when
from pgah_channels import HAND, whole
from pgah_icons import icon
from pgah_review import WARDS, plain

NEW = ADMIN + '/new/tiktok'
ORDER_URL = 'https://seller-vn.tiktok.com/order/detail?shop_region=VN&order_no='
REF_RE = re.compile(r'^[0-9]{15,22}$')
CARRIER_CODE_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._\-]{4,39}$')
MAX_QTY = 50
MAX_AMOUNT = 99_999_999
FIELDS = ('ref', 'carrier', 'carrier_code', 'name', 'province', 'qty', 'amount', 'income')
COLUMNS = {
    'channel_ref': 'TEXT',         # TikTok's order number
    'channel_income': 'INTEGER',   # what TikTok pays out of `amount`, by its own estimate
    'carrier': 'TEXT', 'carrier_code': 'TEXT',
}
INDEX = 'CREATE UNIQUE INDEX IF NOT EXISTS orders_channel_ref ON orders(channel_ref) WHERE channel_ref IS NOT NULL'


def kept(r):
    """What TikTok keeps of the buyer's money."""
    return r['amount'] - r['channel_income'] if r['channel_income'] is not None else 0


class TikTokOrderMixin:
    """Needs cfg, store, stock_left and _shell from App."""

    def tiktok_hold(self, db, code):
        """Kits of a hand-recorded order follow its state: a cancelled one gives them back."""
        r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
        if r['method'] == 'tiktok':
            db.execute('UPDATE stock_holds SET qty=? WHERE ref=?', (0 if r['fulfilment'] == 'cancelled' else r['qty'], f'{r["channel_ref"]}:{HAND}'))

    def tiktok_order(self, form):
        """Record one order. Returns (code, message), or (None, {field: error})."""
        import pgah_shop as shop
        f = {k: shop.clean(form.get(k), 80) for k in FIELDS}
        f['ref'] = re.sub(r'\s', '', f['ref'])
        qty = whole(f['qty'], 1, MAX_QTY)
        amount, income = (whole(f[k].replace('₫', 'đ'), 0, MAX_AMOUNT) for k in ('amount', 'income'))
        errors = {}
        if not REF_RE.match(f['ref']):
            errors['ref'] = 'Mã đơn TikTok là dãy số ở đầu trang đơn, từ 15 số trở lên.'
        if not CARRIER_CODE_RE.match(f['carrier_code']):
            errors['carrier_code'] = 'Mã vận đơn chưa đúng.'
        if len(f['carrier']) < 2:
            errors['carrier'] = 'Nhập tên hãng vận chuyển.'
        if f['province'] not in WARDS:
            errors['province'] = 'Chọn tỉnh, thành phố.'
        if qty is None:
            errors['qty'] = f'Số lượng từ 1 đến {MAX_QTY}.'
        if not amount:
            errors['amount'] = 'Nhập số tiền, ví dụ 349.000.'
        if income is None:
            errors['income'] = 'Nhập số tiền TikTok ghi ở mục Thu nhập ước tính.'
        elif amount and income > amount:
            errors['income'] = 'Số này không thể lớn hơn tiền khách trả.'
        if errors:
            return None, errors
        code, old = self._tiktok_insert(qty, amount, f['ref'], f['name'], f['province'], f['carrier'], f['carrier_code'], income, 'created_by_hand')
        if old:
            return code, f'Đơn TikTok này đã được nhập trước đó, mã {code}.'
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
        return self._tiktok_insert(max(len(units), 1), amount_of(o), str(o['id']), shop.clean(name, 80), province_of(o), shop.clean(carrier, 80) or 'hãng của TikTok',
                                   shop.clean(track, 40), None, 'created_by_tiktok')[0]

    def _tiktok_insert(self, qty, amount, ref, name, province, carrier, track, income, kind):
        """(code, was it there already)"""
        import pgah_shop as shop
        bps, now = self.cfg.vat_rate_bps, now_iso()
        row = dict(created_at=now, updated_at=now, status='cod', sku=self.cfg.sku, qty=qty, unit_price=amount // qty, shipping_fee=0,
                   amount=amount, vat_rate_bps=bps, vat_amount=(amount * bps + (10000 + bps) // 2) // (10000 + bps), vat_included=1,
                   name=name or 'Khách TikTok', phone='', email='', address='', ward='', province=province, method='tiktok',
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
            if not self.tiktok_counted(db, ref):
                db.execute('INSERT INTO stock_holds(ref,sku_id,qty) VALUES(?,?,?)', (f'{ref}:{HAND}', HAND, qty))
            self.store.event(db, code, kind, {'amount': amount, 'qty': qty, 'method': 'tiktok', 'ref': ref})
        self.channels_wake.set()
        return code, False

    def tiktok_income(self, code, text):
        r, income = self.order_row(code), whole((text or '').replace('₫', 'đ'), 0, MAX_AMOUNT)
        if income is None or income > r['amount']:
            return 'Số tiền TikTok trả về chưa đúng.'
        with self.store.connect() as db:
            db.execute('UPDATE orders SET channel_income=?, updated_at=? WHERE code=?', (income, now_iso(), code))
            self.store.event(db, code, 'tiktok_income', {'from': r['channel_income'], 'to': income})
        return 'Đã lưu số tiền TikTok trả về.'

    # ------------------------------------------------------------ pages
    @staticmethod
    def new_order_tabs(on):
        return '<nav class="seg" aria-label="Loại đơn">' + ''.join(
            f'<a href="{href}"{" aria-current=page" if key == on else ""}>{text}</a>'
            for key, href, text in (('zalo', f'{ADMIN}/new', 'Zalo, điện thoại'), ('tiktok', NEW, 'TikTok Shop'))) + '</nav>'

    def admin_tiktok_order_page(self, form=None, errors=None):
        e, errors = html.escape, errors or {}
        f = {k: (form or {}).get(k, '') for k in FIELDS}
        if not form:
            f.update(carrier='J&T Express', qty='1', amount=money(self.cfg.price)[:-1])

        def field(k, title, hint='', extra=' required', control=''):
            control = control or f'<input id="t-{k}" name="{k}" value="{e(f[k])}" maxlength="80" autocomplete="off"{extra}>'
            note = f'<small class="bad" role="alert">{e(errors[k])}</small>' if k in errors else f'<small>{hint}</small>' if hint else ''
            return f'<div><label for="t-{k}">{title}</label>{control}{note}</div>'

        digits = ' required inputmode="numeric"'
        province = ('<select id="t-province" name="province" required><option value="">Chọn</option>' + ''.join(
            f'<option{" selected" if p == f["province"] else ""}>{e(p)}</option>' for p in sorted(WARDS, key=plain)) + '</select>')
        main = ('<header><div><h1>Thêm đơn</h1><p>TikTok đã đặt hãng giao và thu tiền. Trang này chỉ ghi lại đơn, không gửi GHTK.</p></div></header>'
                + self.new_order_tabs('tiktok')
                + ('<div class="msg note" role="alert">Chưa lưu đơn. Xem lại ô có dòng chữ đỏ.</div>' if errors else '')
                + f'<section class="card"><form method="post" action="{NEW}"><div class="grid">'
                + field('ref', 'Mã đơn TikTok', 'Dãy số ở đầu trang đơn trên TikTok', digits)
                + field('carrier_code', 'Mã vận đơn', 'Bấm Thông tin kho vận trên trang đơn')
                + field('carrier', 'Hãng vận chuyển') + field('qty', 'Số bộ ELM327', extra=f' required type="number" min="1" max="{MAX_QTY}"')
                + field('amount', 'Khách trả (đồng)', 'Dòng Tổng cộng', digits)
                + field('income', 'TikTok trả về shop (đồng)', 'Dòng Thu nhập ước tính', digits)
                + field('name', 'Tên khách', 'TikTok che tên, để trống cũng được', '') + field('province', 'Tỉnh/Thành phố', control=province)
                + '</div><button class="main">Lưu đơn TikTok</button></form></section>')
        return self._shell('Thêm đơn TikTok', f'<div class="narrow">{main}</div>', '')

    def admin_tiktok_order_save(self, form):
        """Returns (address to open, None) or (None, page with the errors)."""
        code, result = self.tiktok_order(form)
        if code is None:
            return None, self.admin_tiktok_order_page(form, result)
        return f'{ADMIN}?' + urlencode({'tab': bucket(self.order_row(code)), 'open': code, 'msg': result}), None

    def tiktok_step(self, r, value, button, cls='', confirm='', back=''):
        ask = f' data-confirm="{html.escape(confirm)}"' if confirm else ''
        return (f'<form method="post" action="{ADMIN}/orders/{html.escape(r["code"])}"{ask}><input type="hidden" name="fulfilment" value="{value}">'
                + (f'<input type="hidden" name="back" value="{back}">' if back else '') + f'<button class="{cls}">{button}</button></form>')

    def tiktok_panel(self, r, back):
        e = html.escape
        b, carrier = bucket(r), e(r['carrier'])
        known = r['channel_income'] is not None
        done, gone = r['fulfilment'] == 'done', r['fulfilment'] in ('shipped', 'done', 'returned')
        out = [f'<aside><div class="head"><div><h2>{e(r["code"])}</h2>{self._tag(r)}</div><a href="{e(back)}" aria-label="Đóng">{icon("close", 22)}</a></div>'
               f'<div class="who"><strong>{e(r["name"])}</strong><div>{icon("pin", 17)}<span>{e(r["province"])}</span></div>'
               f'<div class="acts"><a class="btn soft" target="_blank" rel="noopener" href="{ORDER_URL}{e(r["channel_ref"])}">{icon("store")}Mở đơn trên TikTok</a></div></div>'
               f'<dl class="box"><dt>Mã đơn TikTok</dt><dd>{e(r["channel_ref"])}</dd><dt>Hãng giao</dt><dd>{carrier}</dd><dt>Mã vận đơn</dt><dd>{e(r["carrier_code"])}</dd>'
               f'<dt>Hàng</dt><dd>{r["qty"]} bộ ELM327</dd></dl>'
               f'<dl class="box"><dt>Khách trả</dt><dd>{money(r["amount"])}</dd><dt>TikTok giữ</dt><dd>{money(kept(r)) if known else "Chưa nhập"}</dd><dt>TikTok trả về shop</dt><dd><b>{money(r["channel_income"]) if known else "Chưa nhập"}</b></dd></dl>',
               self.label_box(r),
               '<h3>Hành trình đơn</h3><ol class="steps">' + ''.join(
                   f'<li class="{"ok" if ok else ""}">{text}{f"<small>{e(note)}</small>" if note else ""}</li>' for text, note, ok in (
                       ('Ghi đơn vào hệ thống', when(r['created_at']), True), (f'Giao cho {carrier}', '', gone),
                       ('Khách đã nhận hàng', when(r['done_at']) if done else '', done))) + '</ol>']
        options = ''.join(f'<option value="{k}"{" selected" if r["fulfilment"] == k else ""}>{t}</option>' for k, t in (
            ('new', 'Chưa giao cho hãng'), ('shipped', 'Đang giao'), ('done', 'Khách đã nhận'), ('cancelled', 'Đã hủy'), ('returned', 'Khách trả hàng')))
        out.append(f'<div class="folds"><details><summary>Đổi trạng thái bằng tay</summary><form method="post" action="{ADMIN}/orders/{e(r["code"])}">'
                   f'<label for="ff">Trạng thái</label><select id="ff" name="fulfilment">{options}</select><button class="soft">Lưu</button></form></details><details><summary>{"Sửa" if known else "Nhập"} tiền TikTok trả về</summary>'
                   + self.tiktok_form('income', r['channel_ref'], 'Lưu', 'soft', '<label for="inc">Dòng Thu nhập ước tính trên trang đơn TikTok</label><input id="inc" name="income" inputmode="numeric" autocomplete="off" required>')
                   + '</details></div>')
        if b == 'hand':
            out.append('<div class="foot">' + self.tiktok_step(r, 'shipped', f'{icon("truck", 20)}Đã giao cho {carrier}', 'main')
                       + f'<small>{"TikTok tự cập nhật khi hãng quét gói hàng, không cần bấm." if self.tiktok.ready else "Bấm sau khi hãng lấy gói hàng. Nhãn in trên TikTok."}</small></div>')
        elif b == 'moving':
            out.append('<div class="foot">' + self.tiktok_step(r, 'done', 'Khách đã nhận hàng', 'main')
                       + '<small>Xem trạng thái trên TikTok rồi bấm. Tiền vào Doanh thu từ lúc này.</small></div>')
        return ''.join(out) + '</aside>'
