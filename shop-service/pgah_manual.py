"""Orders the owner types in (Zalo, phone), with cash on delivery.

A COD order has status 'cod' until the parcel is delivered. Delivery turns it into 'paid' with the
delivery time as paid_at, so revenue never counts money that GHTK has not collected yet.
"""
import html

from pgah_admin import ADMIN, EMAIL_RE, LABEL_RE, bucket, money, now_iso
from pgah_review import WARDS, plain

MAX_QTY = 50
FIELDS = ('code', 'name', 'phone', 'email', 'address', 'ward', 'province', 'qty', 'pay', 'label', 'note', 'mail', 'force')


class ManualMixin:
    """Needs cfg, store, totals, mail_queue, mail_once, _label_lookup, _set_label and _shell from App."""

    def cod_sync(self, db, code, at=None):
        """Money of a COD order follows its delivery, also when GHTK takes a delivery back."""
        r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
        if r['status'] == 'cod' and r['fulfilment'] == 'done':
            db.execute("UPDATE orders SET status='paid', paid_at=?, momo_pay_type='cod' WHERE code=?", (at or now_iso(), code))
            self.store.event(db, code, 'cod_collected', {'amount': r['amount']})
        elif r['status'] == 'paid' and r['momo_pay_type'] == 'cod' and r['fulfilment'] in ('new', 'shipped'):
            db.execute("UPDATE orders SET status='cod', paid_at=NULL, momo_pay_type=NULL WHERE code=?", (code,))
            self.store.event(db, code, 'cod_reopened')

    def manual_order(self, form, send=False):
        """Save a typed order and, with `send`, create its shipment. Returns (code, message), or (None, {field: error})."""
        import pgah_shop as shop
        email = shop.clean(form.get('email'), 254)
        errors, o = shop.validate_order({**form, 'agree': '1'}, self.cfg)
        for k in ('method', 'qty') + (() if email else ('email',)):
            errors.pop(k, None)
        if not 1 <= o['qty'] <= MAX_QTY:
            errors['qty'] = f'Số lượng từ 1 đến {MAX_QTY}.'
        cod = form.get('pay') != 'bank'
        code = form.get('code', '')
        if not shop.CODE_RE.match(code):
            errors['code'] = 'Trang đã cũ, mở lại trang Thêm đơn.'
        if self.cfg.shipping_fee is None:
            errors['code'] = 'Shop chưa cài phí giao hàng.'
        if errors:
            return None, errors
        # The page carries its order code, so pressing the button twice cannot save two orders.
        if self.order_row(code) is not None:
            return code, f'{code} đã được lưu trước đó.'
        t = self.totals(o['qty'])
        label, status, fee, collect = shop.clean(form.get('label'), 60), 1, None, t['amount'] if cod else 0
        if label:
            if not LABEL_RE.match(label):
                return None, {'label': 'Mã vận đơn chưa đúng.'}
            error, label, status, fee, collect = self._label_lookup(code, o, label, collect, form.get('force') == '1')
            if error:
                return None, {'label': error}
        mail = bool(form.get('mail') == '1' and email and self.mail_ready)
        now = now_iso()
        row = dict(code=code, created_at=now, updated_at=now, status='cod' if cod else 'paid', paid_at=None if cod else now,
                   sku=self.cfg.sku, unit_price=self.cfg.price, shipping_fee=t['shipping_fee'], amount=t['amount'],
                   vat_rate_bps=t['vat_rate_bps'], vat_amount=t['vat_amount'], vat_included=int(t['vat_included']),
                   momo_request_id=code, notified=1 if mail else 2,      # 2: the owner chose not to mail
                   **{k: o[k] for k in ('qty', 'name', 'phone', 'email', 'address', 'ward', 'district', 'province', 'note')},
                   method='cod' if cod else 'bank')
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if db.execute('SELECT 1 FROM orders WHERE code=?', (code,)).fetchone():
                return code, f'{code} đã được lưu trước đó.'
            used = label and db.execute('SELECT code FROM orders WHERE ship_label=?', (label,)).fetchone()
            if used:
                return None, {'label': f'Vận đơn này đã gắn với đơn {used["code"]}.'}
            db.execute(f'INSERT INTO orders({",".join(row)}) VALUES({",".join("?" * len(row))})', list(row.values()))
            self.store.event(db, code, 'created_by_hand', {'amount': t['amount'], 'qty': o['qty'], 'method': row['method']})
            if label:
                self._set_label(db, code, label, status, fee, collect, 'ghtk_linked')
            if mail:
                self.mail_queue(db, code, 'paid', 60)       # sent below; the wait is for a service that stops in between
                db.execute('UPDATE orders SET ship_mailed=ship_label WHERE code=?', (code,))     # the order mail has it
        self.telegram_wake.set()
        message = f'Đã lưu đơn {code}' + (f', gắn vận đơn {label}' if label else '') + '.'
        if send and not label:
            message += ' ' + self.ship_create(code)[1]
        if mail:
            with self.store.connect() as db:
                db.execute("UPDATE mail_log SET next_at=0 WHERE code=? AND kind='paid' AND sent_at IS NULL", (code,))
            self.mail_once(code)
            with self.store.connect() as db:
                sent = db.execute("SELECT sent_at FROM mail_log WHERE code=? AND kind='paid'", (code,)).fetchone()['sent_at']
            message += f' Đã gửi mail đặt hàng tới {email}.' if sent else ' Chưa gửi được mail, hệ thống sẽ tự gửi lại.'
        with self.store.connect() as db:
            left = self.stock_left(db)
        if left is not None and left < 0:
            message += f' Lưu ý: đơn đã nhận nhiều hơn số hàng có {-left} bộ.'
        return code, message

    def admin_manual_page(self, form=None, errors=None):
        import pgah_shop as shop
        e, errors = html.escape, errors or {}
        f = {k: (form or {}).get(k, '') for k in FIELDS}
        if not form:
            f.update(qty='1', pay='cod', mail='1')
            with self.store.connect() as db:
                while not f['code'] or db.execute('SELECT 1 FROM orders WHERE code=?', (f['code'],)).fetchone():
                    f['code'] = shop.new_code()

        def field(k, title, control='', hint=''):
            control = control or f'<input id="n-{k}" name="{k}" value="{e(f[k])}" maxlength="200"{EXTRA.get(k, "")}>'
            note = f'<small class="bad" role="alert">{e(errors[k])}</small>' if k in errors else f'<small>{hint}</small>' if hint else ''
            return f'<div class="f-{k}"><label for="n-{k}">{title}</label>{control}{note}</div>'

        places = sorted(WARDS, key=plain)
        chosen = f['province'] if f['province'] in places else ''
        province = ('<select id="n-province" name="province" required><option value="">Chọn</option>' + ''.join(
            f'<option{" selected" if p == chosen else ""}>{e(p)}</option>' for p in places) + '</select>')
        pay = ''.join(f'<label><input type="radio" name="pay" value="{v}"{" checked" if (f["pay"] == "bank") == (v == "bank") else ""}>{t}</label>'
                      for v, t in (('cod', 'Thu COD'), ('bank', 'Đã chuyển khoản')))
        force = ('<label class="check"><input type="checkbox" name="force" value="1"><span>Gắn dù GHTK ghi khác</span></label>'
                 if 'label' in errors else '')
        ready = self.cfg.ghtk_ready
        t = self.totals(1)
        more = {'label', 'note'} & (set(errors) | {k for k in ('label', 'note') if f[k]})
        main = ('<header><div><h1>Thêm đơn</h1><p>Dán tin nhắn Zalo của khách, hệ thống tự điền.</p></div></header>'
                + self.new_order_tabs('zalo')
                + ('<div class="msg note" role="alert">' + e(errors.get('code') or 'Chưa lưu đơn. Xem lại ô có dòng chữ đỏ.') + '</div>' if errors else '')
                + f'<form class="new" method="post" action="{ADMIN}/new" data-price="{self.cfg.price}" data-ship="{t["shipping_fee"] or 0}"><input type="hidden" name="code" value="{e(f["code"])}">'
                '<section class="card"><div class="grid"><div class="f-note"><label for="n-paste">Tin nhắn của khách</label>'
                '<textarea id="n-paste" maxlength="2000" rows="4" autocomplete="off" placeholder="Tên, số điện thoại, email, địa chỉ, số bộ"></textarea></div>'
                + field('name', 'Người nhận') + field('phone', 'Số điện thoại')
                + field('email', 'Email', hint='Để trống nếu khách không có') + field('address', 'Số nhà, đường, khóm/ấp')
                + field('ward', 'Phường/Xã') + field('province', 'Tỉnh/Thành phố', province) + '</div></section>'
                f'<section class="card"><h2>Đơn hàng</h2><div class="bar"><div><label for="n-qty">Số bộ ELM327</label><small>{money(self.cfg.price)} một bộ, đã gồm VAT</small></div>'
                f'<div class="step"><button type="button" data-d="-1" aria-label="Bớt một bộ">−</button><input id="n-qty" name="qty" value="{e(f["qty"])}"{EXTRA["qty"]}>'
                '<button type="button" data-d="1" aria-label="Thêm một bộ">+</button></div></div>'
                + (f'<small class="bad" role="alert">{e(errors["qty"])}</small>' if 'qty' in errors else '')
                + f'<fieldset class="seg" aria-label="Thanh toán">{pay}</fieldset>'
                '<dl class="sum"><dt id="n-what">Khách trả</dt><dd><b id="n-sum"></b></dd>' + ('<dt>Phí GHTK, shop trả</dt><dd id="n-fee">Xem khi gửi hàng</dd>' if ready else '') + '</dl>'
                + (f'<label class="check"><input type="checkbox" name="mail" value="1"{" checked" if f["mail"] == "1" else ""}>'
                   '<span>Gửi mail đặt hàng cho khách</span></label>' if self.mail_ready else '')
                + f'<details{" open" if more else ""}><summary>Ghi chú, vận đơn đã tạo sẵn</summary><div class="links">'
                + field('note', 'Ghi chú cho bưu tá') + field('label', 'Mã vận đơn GHTK đã tạo', hint='Chỉ điền khi đã đăng đơn này trên GHTK') + force + '</div></details>'
                # Enter in a field presses the first button of the form, so that one must not cost anything.
                + ('<div class="save"><button class="soft">Chỉ lưu, gửi sau</button><button name="send" value="1">Lưu và gửi GHTK</button></div>'
                   '<small>Gửi GHTK là đăng đơn thật, shop trả phí.</small>' if ready else '<div class="save"><button>Lưu đơn</button></div>')
                + '</section></form>')
        return self._shell('Thêm đơn', main, '')

    def admin_manual_save(self, form):
        """Returns (address to open, None) or (None, page with the errors)."""
        from urllib.parse import urlencode
        code, result = self.manual_order(form, form.get('send') == '1')
        if code is None:
            return None, self.admin_manual_page(form, result)
        return f'{ADMIN}?' + urlencode({'tab': bucket(self.order_row(code)), 'open': code, 'msg': result}), None


EXTRA = {'name': ' required autocomplete="off"', 'phone': ' required type="tel" autocomplete="off"', 'email': ' type="email" autocomplete="off"',
         'address': ' required', 'ward': ' required',
         'qty': f' type="number" min="1" max="{MAX_QTY}" required', 'label': ' autocomplete="off"'}
