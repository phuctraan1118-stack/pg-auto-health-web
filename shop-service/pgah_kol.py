"""KOL management page of the shop admin: approvals, monthly payouts with a transfer QR, settings.

Commission rules live in pgah_shop.App.kol_ledger; this module only presents them.
"""
import html
import re
from datetime import datetime
from urllib.parse import urlencode

import pgah_pages
from pgah_admin import ADMIN, VN, money, when
from pgah_icons import icon
from pgah_bank import ACCOUNT_RE, BANKS, known_bank

PAY_DAY = 22
KOL_COLUMNS = ('bank_code', 'bank_account', 'bank_holder')   # payout account; `bank` keeps the readable text
TABS = (('pending', 'Chờ duyệt'), ('due', 'Cần trả'), ('active', 'Đang hoạt động'), ('paused', 'Tạm ngưng'))
STATE = {'pending': 'Chờ duyệt', 'active': 'Đang hoạt động', 'paused': 'Tạm ngưng', 'rejected': 'Đã từ chối'}
DONE = {'add': 'Đã thêm KOL.', 'approve': 'Đã duyệt.', 'status': 'Đã đổi trạng thái.',
        'link': 'Đã đổi link theo dõi, link cũ không mở được nữa. Gửi link mới cho KOL.', 'bank': 'Đã lưu tài khoản nhận tiền.',
        'payout': 'Đã ghi nhận tiền chuyển. KOL thấy ngay trên trang theo dõi.'}


def next_pay_day(today):
    """The 22nd of this month, or of the next one once it has passed."""
    if today.day <= PAY_DAY:
        return today.replace(day=PAY_DAY)
    return today.replace(year=today.year + today.month // 12, month=today.month % 12 + 1, day=PAY_DAY)


def parse_bank(form):
    """(bank, account, holder) from the form, or None when something is missing."""
    bank = known_bank(form.get('bank'))
    account = re.sub(r'[\s.\-]', '', form.get('account', '')).upper()
    holder = re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f]', ' ', form.get('holder', ''))).strip().upper()[:80]
    return (bank, account, holder) if bank and ACCOUNT_RE.match(account) and len(holder) >= 2 else None


def stages(ledger):
    """Commission and units still being delivered, and inside the return window."""
    out = {'moving': [0, 0], 'window': [0, 0]}
    for i in ledger:
        if i['state'] == 'waiting':
            s = out['window' if i.get('eligible_on') else 'moving']
            s[0] += i['commission']
            s[1] += i['qty']
    return out


def dashboard_stages(summary):
    """Where the KOL's commission is: [amount, units] per stage. Payouts cover the oldest orders first."""
    left, paid, codes = summary['paid_out'], 0, set()
    eligible = [i for i in summary['ledger'] if i['state'] == 'eligible']
    for i in sorted(eligible, key=lambda i: (i['done_at'], i['code'])):
        if i['commission'] > left:
            break
        left -= i['commission']
        paid += i['qty']
        codes.add(i['code'])
    return {**stages(summary['ledger']), 'due': [max(summary['balance'], 0), sum(i['qty'] for i in eligible) - paid],
            'paid': [summary['paid_out'], paid], 'paid_codes': codes}


class KolAdminMixin:
    """Needs cfg, store, kol_summary and _shell from App."""

    def admin_kol_page(self, query=None):
        query = query or {}
        e = html.escape
        today = datetime.now(VN).date()
        with self.store.connect() as db:
            kols = [(k, self.kol_summary(db, k)) for k in db.execute('SELECT * FROM kols ORDER BY id DESC')]
            opened = next((x for x in kols if str(x[0]['id']) == query.get('open')), None)
            payouts = db.execute('SELECT * FROM kol_payouts WHERE kol_id=? ORDER BY at DESC, id DESC',
                                 (opened[0]['id'],)).fetchall() if opened else []
        due = lambda x: x[0]['status'] in ('active', 'paused') and x[1]['balance'] > 0
        groups = {'due': [x for x in kols if due(x)]}
        for key in STATE:
            groups[key] = [x for x in kols if x[0]['status'] == key]
        tab = query.get('tab')
        if tab not in groups:
            tab = next((k for k in ('pending', 'due') if groups[k]), 'active')
        total = sum(x[1]['balance'] for x in groups['due'])
        pay_day = next_pay_day(today).strftime('%d/%m')
        head = f'Cần trả {money(total)} hoa hồng vào {pay_day}' if total else 'Chưa có hoa hồng nào cần trả'
        out = [f'<header><div><h1>{head}</h1><p>Chỉ tính đơn đã giao và qua {self.cfg.kol_hold_days} ngày đổi trả. '
               f'Shop trả vào ngày {PAY_DAY} hằng tháng.</p></div><a class="btn" href="{ADMIN}/kol?new=1">{icon("plus")}Thêm KOL</a></header>',
               '<div class="tabs">' + ''.join(
                   f'<a class="{"on" if k == tab else ""}{" warn" if k == "pending" and groups[k] else ""}" '
                   f'href="{ADMIN}/kol?tab={k}"><b>{len(groups[k])}</b>{label}</a>' for k, label in TABS) + '</div>']
        if query.get('msg'):
            out.append(f'<div class="msg" role="status">{e(query["msg"][:300])}</div>')
        shown, page = pgah_pages.cut(groups[tab], query, opened and (lambda x: x[0]['id'] == opened[0]['id']))
        rows = ''.join(self._kol_row(k, s, tab, page, opened is not None and k['id'] == opened[0]['id']) for k, s in shown)
        table = ('<table><thead><tr><th>KOL</th><th class="num">Đã bán</th><th class="num">Đang chờ</th><th class="num">Cần trả</th><th class="end"></th></tr>'
                 f'</thead><tbody>{rows}</tbody></table>' if rows else '<p class="empty">Không có KOL nào ở mục này.</p>')
        table += pgah_pages.bar(page, len(groups[tab]), 'KOL', lambda n: f'{ADMIN}/kol?tab={tab}&page={n}')
        side = self._kol_panel(*opened, payouts, tab, page, today) if opened else self._kol_add() if query.get('new') else ''
        out.append(f'<div class="split"><section class="list">{table}</section>{side}</div>')
        if groups['rejected']:
            out.append(f'<p class="more"><a href="{ADMIN}/kol?tab=rejected">Đã từ chối ({len(groups["rejected"])})</a></p>')
        c = self.cfg
        out.append(f'<details class="conn"><summary>Cách tính hoa hồng</summary><p>Người mua giảm {c.kol_discount_bps / 100:g}%. '
                   f'KOL nhận {c.kol_rate_bps / 100:g}% cho bộ thứ 1 đến {c.kol_tier_unit - 1} trong năm và '
                   f'{c.kol_rate2_bps / 100:g}% từ bộ thứ {c.kol_tier_unit}, tính trên số tiền khách trả sau giảm. '
                   'Đơn hủy hoặc trả hàng không tính.</p></details>')
        return self._shell('KOL và hoa hồng', ''.join(out), 0, 'kol')

    def _kol_row(self, k, s, tab, page, on):
        e = html.escape
        url = f'{ADMIN}/kol?tab={tab}&amp;page={page}&amp;open={k["id"]}'
        if k['status'] == 'pending':
            step, note = 'Xem và duyệt', 'Đăng ký ' + when(k['created_at'])
        elif s['balance'] > 0:
            step, note = 'Trả hoa hồng', '' if k['bank_account'] else 'Chưa có tài khoản nhận tiền'
        else:
            step, note = '', '' if k['status'] == 'active' else STATE[k['status']]
        button = f'<a class="btn" href="{url}">{step}</a>' if step else f'<a href="{url}">Xem chi tiết</a>'
        sub = 'Mã ' + k['code'] if k['code'] else k['phone']
        return (f'<tr{" class=on" if on else ""}><td><a href="{url}">{e(k["name"])}</a><small>{e(sub)}</small></td>'
                f'<td class="num">{s["units_year"]} bộ<small>năm {s["year"]}</small></td><td class="num">{money(s["waiting"])}<small class="m">đang chờ</small></td>'
                f'<td class="num"><b>{money(max(s["balance"], 0))}</b><small class="m">cần trả</small></td><td class="end">{button}'
                + (f'<small>{e(note)}</small>' if note else '') + '</td></tr>')

    def _kol_panel(self, k, s, payouts, tab, page, today):
        from pgah_shop import suggest_kol_code
        e, c = html.escape, self.cfg

        def form(action, inner, confirm=''):
            ask = f' data-confirm="{e(confirm)}"' if confirm else ''
            return (f'<form method="post" action="{ADMIN}/kol/{action}"{ask}><input type="hidden" name="id" value="{k["id"]}">'
                    f'<input type="hidden" name="tab" value="{e(tab)}">{inner}</form>')
        channel = e(k['channel'] or 'chưa có')
        if re.match(r'https?://[^\s]+$', k['channel'] or ''):
            channel = f'<a href="{channel}" target="_blank" rel="noopener noreferrer nofollow">{channel}</a>'
        out = [f'<div class="top"><h2>{e(k["name"])}</h2><a href="{ADMIN}/kol?tab={e(tab)}&amp;page={page}" aria-label="Đóng">{icon("close")}</a></div>',
               f'<dl class="box"><dt>Trạng thái</dt><dd>{STATE[k["status"]]}</dd>'
               + (f'<dt>Mã</dt><dd><b>{e(k["code"])}</b></dd>' if k['code'] else '')
               + f'<dt>Điện thoại</dt><dd><a href="tel:{e(k["phone"])}">{e(k["phone"])}</a></dd><dt>Email</dt><dd>{e(k["email"] or "chưa có")}</dd>'
               f'<dt>Kênh</dt><dd>{channel}</dd>' + (f'<dt>Giới thiệu</dt><dd>{e(k["note"])}</dd>' if k['note'] else '') + '</dl>']
        if k['status'] == 'pending':
            out.append(form('approve', f'<label for="kc">Mã giới thiệu cho KOL này</label><input id="kc" name="code" maxlength="16" '
                            f'value="{e(suggest_kol_code(k["name"]))}" required><button class="main">Duyệt và gửi email mã</button>'))
            out.append(form('status', '<input type="hidden" name="status" value="rejected"><button class="soft">Từ chối</button>',
                            f'Từ chối đăng ký của {k["name"]}?'))
        if k['status'] not in ('active', 'paused'):
            return '<aside>' + ''.join(out) + '</aside>'
        g = stages(s['ledger'])
        balance = max(s['balance'], 0)
        out.append('<h3>Hoa hồng</h3><dl class="box">'
                   f'<dt>Chờ giao xong</dt><dd>{money(g["moving"][0])}, {g["moving"][1]} bộ</dd>'
                   f'<dt>Chờ {c.kol_hold_days} ngày đổi trả</dt><dd>{money(g["window"][0])}, {g["window"][1]} bộ</dd>'
                   f'<dt>Cần trả</dt><dd><b>{money(balance)}</b></dd><dt>Đã trả</dt><dd>{money(s["paid_out"])}</dd></dl>')
        if s['balance'] < 0:
            out.append(f'<div class="msg note">Đã trả dư {money(-s["balance"])}, thường do đơn bị trả hàng sau khi đã trả hoa hồng. '
                       'Kỳ sau tự trừ.</div>')
        if balance:
            if k['bank_account']:
                memo = 'Hoa hong KOL ' + k['code']
                qr = c.sepay_qr_base + '?' + urlencode({'acc': k['bank_account'], 'bank': k['bank_code'], 'amount': balance,
                                                       'des': memo, 'template': 'compact'})
                out.append(f'<div class="qr"><img src="{e(qr)}" width="180" height="180" alt="Mã QR chuyển {money(balance)} cho {e(k["name"])}">'
                           f'<p>Quét bằng app ngân hàng, số tiền có sẵn.<small>{e(k["bank_code"])} {e(k["bank_account"])}<br>{e(k["bank_holder"])}</small></p></div>')
            else:
                out.append('<div class="msg note">Nhập tài khoản nhận tiền ở dưới để có mã QR chuyển khoản.</div>')
            out.append(form('payout', f'<label for="pa">Số tiền đã chuyển</label><input id="pa" name="amount" inputmode="numeric" value="{money(balance)[:-1]}" required>'
                            f'<label for="pn">Ghi chú</label><input id="pn" name="note" maxlength="200" value="Hoa hồng tháng {today.month}">'
                            '<button class="main">Ghi nhận đã trả</button>', f'Bạn đã chuyển khoản cho {k["name"]} rồi chứ? Trang này chỉ ghi nhận, không tự chuyển tiền.'))
        options = ''.join(f'<option{" selected" if b == k["bank_code"] else ""}>{b}</option>' for b in BANKS)
        old = f'<small>Đã ghi trước đây: {e(k["bank"])}</small>' if k['bank'] and not k['bank_account'] else ''
        out.append(f'<details{"" if k["bank_account"] else " open"}><summary>Tài khoản nhận tiền của KOL</summary>{old}' + form(
            'bank', f'<label for="kb">Ngân hàng</label><select id="kb" name="bank" required><option value="">Chọn ngân hàng</option>{options}</select>'
            f'<label for="ka">Số tài khoản</label><input id="ka" name="account" value="{e(k["bank_account"] or "")}" required>'
            f'<label for="kh">Tên chủ tài khoản</label><input id="kh" name="holder" value="{e(k["bank_holder"] or "")}" required><button class="soft">Lưu tài khoản</button>') + '</details>')
        sell, watch = f'{c.public_base}/vi/mua/?ref={k["code"]}', f'{c.public_base}/vi/kol/tai-khoan/#t={k["token"]}'
        out.append('<details><summary>Link của KOL</summary><div class="links">'
                   f'<label for="l1">Link bán hàng</label><input id="l1" readonly value="{e(sell)}">'
                   f'<label for="l2">Link theo dõi, chỉ gửi cho KOL này</label><input id="l2" readonly value="{e(watch)}"></div>'
                   + form('link', '<button class="soft">Đổi link theo dõi</button>', 'Đổi link? Link cũ sẽ không mở được nữa.') + '</details>')
        if payouts:
            out.append('<details><summary>Lịch sử đã trả</summary><ul class="log">' + ''.join(
                f'<li>{money(p["amount"])}<small>{e(when(p["at"]))}{", " + e(p["note"]) if p["note"] else ""}</small></li>' for p in payouts) + '</ul></details>')
        if s['ledger']:
            label = {'eligible': 'Đã đủ điều kiện', 'void': 'Hủy hoặc trả hàng'}
            out.append('<details><summary>Đơn dùng mã</summary><ul class="log">' + ''.join(
                f'<li><a href="{ADMIN}?open={e(i["code"])}">{e(i["code"])}</a>, {i["qty"]} bộ, {money(i["commission"])}<small>'
                + (label.get(i['state']) or ('Đủ điều kiện ngày ' + '/'.join(reversed(i['eligible_on'].split('-'))) if i.get('eligible_on') else 'Chờ giao xong'))
                + '</small></li>' for i in list(reversed(s['ledger']))[:30])
                + (f'<li><small>30 đơn gần nhất trong {len(s["ledger"])} đơn.</small></li>' if len(s['ledger']) > 30 else '') + '</ul></details>')
        pause = k['status'] == 'active'
        out.append(form('status', f'<input type="hidden" name="status" value="{"paused" if pause else "active"}">'
                        f'<button class="soft">{"Tạm ngưng mã" if pause else "Mở lại mã"}</button>',
                        f'Tạm ngưng mã {k["code"]}? Khách sẽ không dùng được mã này.' if pause else ''))
        return '<aside>' + ''.join(out) + '</aside>'

    def _kol_add(self):
        return (f'<aside><div class="top"><h2>Thêm KOL</h2><a href="{ADMIN}/kol" aria-label="Đóng">{icon("close")}</a></div>'
                f'<form method="post" action="{ADMIN}/kol/add"><label for="n1">Họ tên</label><input id="n1" name="name" required>'
                '<label for="n2">Số điện thoại</label><input id="n2" name="phone" type="tel" required>'
                '<label for="n3">Email, để tự gửi mã và link</label><input id="n3" name="email" type="email">'
                '<label for="n4">Link kênh</label><input id="n4" name="channel">'
                '<label for="n5">Mã giới thiệu, để trống sẽ tự tạo</label><input id="n5" name="code" maxlength="16">'
                '<button class="main">Thêm KOL</button></form></aside>')
