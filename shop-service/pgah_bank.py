"""Receiving bank account (SePay) managed from the order admin.

The account in the database overrides SEPAY_BANK / SEPAY_ACCOUNT / SEPAY_HOLDER from the
environment. Every change needs a one-time code sent to NOTIFY_EMAIL, because it decides
where buyers' money goes. The SePay API key stays in the environment only.
"""
import hashlib
import hmac
import html
import json
import logging
import re
import secrets
import time
from urllib.parse import urlencode

from pgah_admin import ADMIN, now_iso, when

log = logging.getLogger('pgah-shop.bank')
CODE_SECONDS = 600
MAX_TRIES = 5
MAX_SENDS_PER_HOUR = 5
# Banks SePay supports with VietQR (https://qr.sepay.vn/banks.json, 2026-12-23)
BANKS = ('ABBANK', 'ACB', 'Agribank', 'BacABank', 'BIDV', 'Eximbank', 'HDBank', 'KienLongBank', 'LienVietPostBank',
         'MBBank', 'MSB', 'OCB', 'PublicBank', 'Sacombank', 'SeABank', 'ShinhanBank', 'Techcombank', 'TPBank',
         'VIB', 'Vietcombank', 'VietCapitalBank', 'VietinBank', 'VPBank')
ACCOUNT_RE = re.compile(r'^[A-Z0-9]{4,25}$')


def known_bank(name):
    return next((b for b in BANKS if b.casefold() == (name or '').casefold()), None)


def mask_email(value):
    user, _, host = value.partition('@')
    return f'{user[:2]}***@{host}'


class BankMixin:
    """Needs cfg, store, lock, deliver_message, mail_ready and _shell from App."""

    def load_bank(self):
        """Apply the saved account, if the owner has set one here."""
        self.bank_pending, self.bank_sends = None, []
        with self.store.connect() as db:
            row = db.execute("SELECT value FROM settings WHERE key='sepay'").fetchone()
        if row:
            self.cfg.sepay_dest = tuple(json.loads(row['value']))

    def bank_start(self, form):
        """Check a change and email the code. Nothing is applied yet. Returns (ok, message)."""
        c = self.cfg
        if not (self.mail_ready and c.notify_email):
            return False, 'Máy chủ chưa cấu hình email nhận đơn nên chưa đổi tài khoản được.'
        bank = known_bank(form.get('bank'))
        account = re.sub(r'[\s.\-]', '', form.get('account', '')).upper()
        holder = re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f]', ' ', form.get('holder', ''))).strip().upper()
        if not bank:
            return False, 'Chọn ngân hàng trong danh sách.'
        if not ACCOUNT_RE.match(account):
            return False, 'Số tài khoản chưa đúng, chỉ gồm chữ không dấu và số.'
        if not 2 <= len(holder) <= 80:
            return False, 'Nhập tên chủ tài khoản.'
        new = (bank, account, holder, form.get('enabled') == '1')
        if new == c.sepay_dest:
            return False, 'Thông tin không có gì thay đổi.'
        code = f'{secrets.randbelow(10 ** 6):06d}'
        with self.lock:
            self.bank_sends = [t for t in self.bank_sends if time.time() - t < 3600]
            if len(self.bank_sends) >= MAX_SENDS_PER_HOUR:
                return False, 'Đã gửi quá nhiều mã trong một giờ. Thử lại sau.'
            self.bank_sends.append(time.time())
            self.bank_pending = None
        state = 'bật' if new[3] else 'tắt'
        lines = [f'Ngân hàng: {bank}', f'Số tài khoản: {account}', f'Chủ tài khoản: {holder}', f'Nhận chuyển khoản: {state}']
        text = ('Có yêu cầu đổi tài khoản nhận tiền của shop PG Auto Health thành:\n\n' + '\n'.join(lines)
                + f'\n\nMã xác nhận: {code}\nMã có hiệu lực 10 phút.\n\n'
                'Nếu không phải bạn yêu cầu: không đưa mã này cho ai và đổi mật khẩu quản trị ngay.\n')
        try:
            self._bank_mail('Mã xác nhận đổi tài khoản nhận tiền', text)
        except Exception:
            log.exception('bank code email failed')
            return False, 'Chưa gửi được email mã xác nhận. Tài khoản chưa thay đổi.'
        with self.lock:
            self.bank_pending = {'new': new, 'hash': hashlib.sha256(code.encode()).digest(),
                                 'until': time.time() + CODE_SECONDS, 'tries': 0}
        with self.store.connect() as db:
            self.store.event(db, None, 'bank_change_requested', list(new))
        return True, f'Đã gửi mã xác nhận tới {mask_email(c.notify_email)}.'

    def _bank_mail(self, subject, text):
        body = '<div style="font:15px/1.6 system-ui,Arial,sans-serif">' + html.escape(text).replace('\n', '<br>') + '</div>'
        self.deliver_message(subject, text, body, to=self.cfg.notify_email)

    def bank_waiting(self):
        with self.lock:
            p = self.bank_pending
            if p and time.time() > p['until']:
                p = self.bank_pending = None
            return p

    def bank_confirm(self, code):
        if not self.bank_waiting():
            return False, 'Mã đã hết hạn. Nhập lại thông tin để nhận mã mới.'
        digest = hashlib.sha256(re.sub(r'\D', '', code or '').encode()).digest()
        with self.lock:
            p = self.bank_pending
            if not p:
                return False, 'Yêu cầu này đã xong hoặc đã hủy.'
            p['tries'] += 1
            if not hmac.compare_digest(digest, p['hash']):
                if p['tries'] >= MAX_TRIES:
                    self.bank_pending = None
                    return False, 'Sai mã quá nhiều lần. Tài khoản chưa thay đổi, làm lại từ đầu.'
                return False, f'Mã chưa đúng, còn {MAX_TRIES - p["tries"]} lần thử.'
            self.bank_pending = None
            old, new = self.cfg.sepay_dest, p['new']
            with self.store.connect() as db:
                db.execute('INSERT INTO settings(key,value,at) VALUES(?,?,?)'
                           ' ON CONFLICT(key) DO UPDATE SET value=excluded.value, at=excluded.at',
                           ('sepay', json.dumps(new, ensure_ascii=False), now_iso()))
                self.store.event(db, None, 'bank_changed', {'old': list(old), 'new': list(new)})
            self.cfg.sepay_dest = new
        try:
            self._bank_mail('Đã đổi tài khoản nhận tiền của shop',
                            f'Từ {when(now_iso())}, đơn mới dùng tài khoản:\n\n{new[0]}\n{new[1]}\n{new[2]}\n'
                            f'Nhận chuyển khoản: {"bật" if new[3] else "tắt"}\n\nTài khoản trước đó: {old[0]} {old[1]} {old[2]}\n\n'
                            'Nếu không phải bạn đổi, kiểm tra trang quản trị ngay.\n')
        except Exception:
            log.exception('bank change notice failed')
        return True, 'Đã lưu. Đơn mới dùng thông tin này ngay.'

    def bank_cancel(self):
        with self.lock:
            self.bank_pending = None
        return True, 'Đã hủy, tài khoản giữ nguyên.'

    def admin_bank_action(self, action, form):
        handlers = {'start': lambda: self.bank_start(form), 'confirm': lambda: self.bank_confirm(form.get('otp')),
                    'cancel': self.bank_cancel}
        return handlers[action]()[1] if action in handlers else 'Thao tác không hợp lệ.'

    def _bank_seen(self, account):
        """Time SePay last reported money into this account, or None."""
        with self.store.connect() as db:
            for r in db.execute('SELECT at, payload FROM bank_tx ORDER BY at DESC LIMIT 500'):
                try:
                    data = json.loads(r['payload'])
                    numbers = {str(data.get(k) or '').upper() for k in ('accountNumber', 'subAccount')}
                except (TypeError, ValueError, AttributeError):
                    continue
                if account.upper() in numbers:
                    return r['at']
        return None

    def _bank_card(self, dest, title):
        e = html.escape
        bank, account, holder, enabled = dest
        qr = self.cfg.sepay_qr_base + '?' + urlencode({'acc': account, 'bank': bank, 'template': 'compact'})
        return (f'<section class="card"><h2>{title}</h2><div class="qr"><img src="{e(qr)}" width="200" height="200" '
                f'alt="Mã QR của tài khoản {e(account)}"><dl><dt>Ngân hàng</dt><dd>{e(bank)}</dd><dt>Số tài khoản</dt>'
                f'<dd>{e(account)}</dd><dt>Chủ tài khoản</dt><dd>{e(holder or "chưa ghi")}</dd><dt>Nhận chuyển khoản</dt>'
                f'<dd>{"Đang bật" if enabled else "Đang tắt"}</dd></dl></div></section>')

    def admin_bank_page(self, msg=''):
        e, c = html.escape, self.cfg
        dest = c.sepay_dest
        bank, account, holder, enabled = dest
        out = ['<header><div><h1>Tài khoản nhận tiền</h1><p>Khách chuyển khoản vào tài khoản này. SePay báo về để đơn tự '
               'chuyển sang đã thanh toán.</p></div></header>']
        if msg:
            out.append(f'<div class="msg" role="status">{e(msg)}</div>')
        waiting = self.bank_waiting()
        if waiting:
            only_momo = '' if waiting['new'][3] else (
                '<div class="msg note">Sau khi lưu, khách không chuyển khoản được nữa'
                + (', chỉ còn trả qua MoMo.' if c.momo_ready else ' và shop sẽ ngừng nhận đơn, vì chưa có cách trả tiền khác.') + '</div>')
            out.append(only_momo + self._bank_card(waiting['new'], 'Thông tin mới, chưa áp dụng')
                       + '<section class="card"><h2>Xác nhận thay đổi</h2><p>Dùng app ngân hàng quét mã QR ở trên, xem đúng tên '
                       f'người nhận chưa. Sau đó nhập mã 6 số đã gửi tới {e(mask_email(c.notify_email))}, có hiệu lực 10 phút.</p>'
                       f'<form method="post" action="{ADMIN}/bank/confirm"><label for="otp">Mã xác nhận</label><input id="otp" name="otp" '
                       'inputmode="numeric" autocomplete="one-time-code" maxlength="6" required><button class="main">Xác nhận đổi</button></form>'
                       f'<form method="post" action="{ADMIN}/bank/cancel"><button class="soft">Hủy, giữ tài khoản cũ</button></form></section>')
        else:
            if account:
                seen = self._bank_seen(account)
                out.append(self._bank_card(dest, 'Đang dùng'))
                out.append('<div class="msg">SePay báo tiền vào tài khoản này gần nhất lúc ' + e(when(seen)) + '.</div>' if seen else
                           '<div class="msg note">SePay chưa từng báo tiền vào tài khoản này. Thêm tài khoản vào SePay rồi chuyển thử '
                           'một đơn nhỏ để chắc chắn đơn tự xác nhận.</div>')
            if not c.sepay_api_key:
                out.append('<div class="msg note">Máy chủ chưa có khóa SePay (API key), nên chuyển khoản chưa hoạt động.</div>')
            current = known_bank(bank)
            options = ('' if current else '<option value="">Chọn ngân hàng</option>') + ''.join(
                f'<option{" selected" if b == current else ""}>{b}</option>' for b in BANKS)
            out.append('<section class="card"><h2>Đổi thông tin</h2><p>Thêm tài khoản mới vào SePay trước khi đổi. Giữ tài khoản cũ '
                       'trên SePay thêm vài ngày, vì có khách đã lưu mã QR cũ.</p>'
                       f'<form method="post" action="{ADMIN}/bank/start"><label for="bank">Ngân hàng</label><select id="bank" name="bank" required>{options}</select>'
                       f'<label for="account">Số tài khoản</label><input id="account" name="account" value="{e(account)}" autocomplete="off" required>'
                       f'<label for="holder">Tên chủ tài khoản</label><input id="holder" name="holder" value="{e(holder)}" autocomplete="off" required>'
                       f'<label class="check"><input type="checkbox" name="enabled" value="1"{" checked" if enabled else ""}> Cho khách trả bằng chuyển khoản</label>'
                       '<button class="main">Xem trước và gửi mã xác nhận</button></form></section>')
        with self.store.connect() as db:
            rows = db.execute("SELECT at, detail FROM events WHERE kind='bank_changed' ORDER BY id DESC LIMIT 20").fetchall()
        if rows:
            items = []
            for r in rows:
                d = json.loads(r['detail'])
                line = lambda x: e(f'{x[0]} {x[1]} {x[2]}, {"bật" if x[3] else "tắt"}')
                items.append(f'<li>{e(when(r["at"]))}<small>Từ {line(d["old"])}<br>Sang {line(d["new"])}</small></li>')
            out.append('<section class="card"><h2>Lịch sử thay đổi</h2><ul class="log">' + ''.join(items) + '</ul></section>')
        return self._shell('Tài khoản nhận tiền', '<div class="narrow">' + ''.join(out) + '</div>', 0, 'bank')
