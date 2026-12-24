"""HTML + plain-text emails for PG Auto Health orders (buyer receipt, shop notice).

Table layout with inline styles so it renders in Gmail, Outlook and Apple Mail.
Images are served from the website (PUBLIC_BASE/assets/img/email/).
"""
from datetime import datetime
from html import escape

SELLER = {
    'company': 'Công ty Cổ phần Truyền thông Phạm Gia Media',
    'tax_id': '1102098797',
    'address': 'Số 14 đường số 7, KDC đường 10, xã Bến Lức, tỉnh Tây Ninh, Việt Nam',
    'phone': '0965 000 068',
    'hotline': '0965 000 068',   # gọi hỗ trợ (chủ shop 24/12)
    'hotline_href': '+84965000068',
    'zalo': '0845 646 648',
}
PLAY = 'https://play.google.com/store/apps/details?id=vn.phamgia.autohealth'
TRACK_URL = 'https://i.ghtk.vn/'   # GHTK public tracking page, + label
APPSTORE = 'https://apps.apple.com/vn/app/pg-auto-health/id6841978661'

INK = '#0b1220'
MUTE = '#5b6878'
LINE = '#e6eaef'
TEAL = '#12b886'
DARK = '#05080d'
FONT = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def money(n):
    return f'{int(n):,}'.replace(',', '.') + 'đ'


def when(iso):
    try:
        return datetime.fromisoformat(iso).strftime('%H:%M, %d/%m/%Y')
    except (TypeError, ValueError):
        return iso or ''


def method_label(row):
    return {'bank': 'Chuyển khoản ngân hàng (SePay)', 'cod': 'Thanh toán khi nhận hàng (COD)'}.get(row['method'], 'Ví MoMo')


def is_cod(row):
    """The buyer still has to pay the courier."""
    return row['status'] == 'cod'


def total_label(row):
    return 'Trả khi nhận hàng' if is_cod(row) else 'Tổng thanh toán'


def _label(row):
    return row['ship_label'] if 'ship_label' in row.keys() else None


def address(row):
    return ', '.join(x for x in (row['address'], row['ward'], row['district'], row['province']) if x)


def _row(label, value, strong=False, color=INK, size=15):
    weight = '700' if strong else '400'
    return (f'<tr><td style="padding:6px 0;font:400 14px/1.5 {FONT};color:{MUTE}">{label}</td>'
            f'<td align="right" style="padding:6px 0;font:{weight} {size}px/1.5 {FONT};color:{color}">{value}</td></tr>')


def _shell(preheader, body, base):
    e = escape
    return f"""<!DOCTYPE html>
<html lang="vi"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light"><meta name="supported-color-schemes" content="light">
<title>PG Auto Health</title></head>
<body style="margin:0;padding:0;background:#eef1f5;-webkit-text-size-adjust:100%">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;color:#eef1f5">{e(preheader)}&#8203;&#8203;&#8203;&#8203;&#8203;&#8203;&#8203;&#8203;</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#eef1f5">
<tr><td align="center" style="padding:28px 12px">
<table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:100%;max-width:600px">
<tr><td style="background:{DARK};border-radius:18px 18px 0 0;padding:26px 32px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
<td><a href="{base}/vi/" style="text-decoration:none"><img src="{base}/assets/img/email/wordmark-360.png" width="180" height="60" alt="PG Auto Health" style="display:block;border:0;width:180px;height:60px"></a></td>
<td align="right" style="font:500 12px/1.4 {FONT};color:#93a2b2;letter-spacing:.04em">pgautohealth.com</td>
</tr></table></td></tr>
<tr><td style="background:#ffffff;padding:36px 32px 8px">{body}</td></tr>
<tr><td style="background:#ffffff;border-radius:0 0 18px 18px;padding:8px 32px 32px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border-top:1px solid {LINE}"><tr>
<td style="padding-top:20px;font:400 14px/1.6 {FONT};color:{MUTE}">Cần hỗ trợ? Gọi <a href="tel:{SELLER['hotline_href']}" style="color:{INK};font-weight:600;text-decoration:none">{SELLER['hotline']}</a>, Zalo {SELLER['zalo']} hoặc trả lời email này.</td>
</tr></table></td></tr>
<tr><td style="padding:22px 24px 0;font:400 12px/1.7 {FONT};color:#7d8897;text-align:center">
<b style="color:#4a5565">{e(SELLER['company'])}</b><br>MST {SELLER['tax_id']} · {e(SELLER['address'])}<br>
<a href="{base}/vi/chinh-sach-ban-hang.html" style="color:#4a5565">Chính sách bán hàng</a> · <a href="{base}/vi/privacy.html" style="color:#4a5565">Quyền riêng tư</a> · <a href="{base}/vi/" style="color:#4a5565">pgautohealth.com</a>
</td></tr>
</table></td></tr></table></body></html>"""


def _stores(base):
    """The two store badges of the website, as pictures because mail apps drop SVG. They sit side by side, or stacked on a phone."""
    return ''.join(
        f'<a href="{link}" style="display:inline-block;margin:0 10px 8px 0;text-decoration:none"><img src="{base}/assets/img/email/{name}.png" width="168" height="48"'
        f' alt="{alt}" style="display:block;border:0;width:168px;height:48px;border-radius:11px;background:#000000;color:#ffffff;font:600 15px/48px {FONT};text-align:center"></a>'
        for link, name, alt in ((APPSTORE, 'store-apple', 'App Store'), (PLAY, 'store-google', 'Google Play')))


def _discount(row):
    keys = row.keys() if hasattr(row, 'keys') else ()
    return row['discount_amount'] if 'discount_amount' in keys and row['discount_amount'] else 0


def _vat_label(row):
    keys = row.keys() if hasattr(row, 'keys') else ()
    included = 'vat_included' in keys and row['vat_included']
    return ('Đã gồm VAT (' if included else 'VAT (') + format(row['vat_rate_bps'] / 100, 'g') + '%)'


def _discount_row(row):
    if not _discount(row):
        return ''
    label = 'Giảm giá mã ' + row['kol_code'] + ' (' + format(row['discount_bps'] / 100, 'g') + '%)'
    return _row(escape(label), '-' + money(row['discount_amount'])) + '\n'


def _order_block(row, cfg, base):
    e = escape
    qty = row['qty']
    subtotal = row['unit_price'] * qty
    ship = row['shipping_fee']
    item = f"""<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="border:1px solid {LINE};border-radius:14px">
<tr><td style="padding:16px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
<td width="84" valign="top"><img src="{base}/assets/img/email/elm327-240.jpg" width="72" height="72" alt="" style="display:block;border:0;border-radius:10px;width:72px;height:72px;background:#f4f6f8"></td>
<td valign="top" style="font:600 15px/1.45 {FONT};color:{INK}">{e(cfg.product_name)}<br>
<span style="font:400 13px/1.6 {FONT};color:{MUTE}">Số lượng: {qty} · Bảo hành 30 ngày tại shop</span></td>
<td valign="top" align="right" style="font:600 15px/1.45 {FONT};color:{INK};white-space:nowrap">{money(subtotal)}</td>
</tr></table>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:14px;border-top:1px solid {LINE}">
{_row('Tạm tính', money(subtotal))}
{_discount_row(row)}{_row(_vat_label(row), money(row['vat_amount']))}
{_row('Phí vận chuyển', 'Miễn phí' if not ship else money(ship))}
<tr><td colspan="2" style="border-top:1px solid {LINE};font-size:0;line-height:0;padding-top:6px">&nbsp;</td></tr>
{_row(total_label(row), money(row['amount']), strong=True, color=TEAL, size=20)}
</table></td></tr></table>"""
    details = f"""<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="margin-top:16px;background:#f7f9fb;border-radius:14px">
<tr><td style="padding:16px 18px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">
{_row('Mã đơn', f'<span style="font-family:ui-monospace,Menlo,Consolas,monospace;font-weight:700">{e(row["code"])}</span>')}
{_row('Thời gian đặt', e(when(row['created_at'])))}
{_row('Thanh toán', e(method_label(row)))}
{_row('Mã giao dịch', e(row['momo_trans_id'] or '-')) if row['method'] != 'cod' else ''}
{_row('Mã vận đơn GHTK', f'<a href="{TRACK_URL}{e(_label(row))}" style="color:#0a7d5a;font-weight:600">{e(_label(row))}</a>') if _label(row) else ''}
</table></td></tr></table>"""
    ship_to = f"""<p style="margin:26px 0 8px;font:700 13px/1 {FONT};color:{MUTE};letter-spacing:.06em;text-transform:uppercase">Giao đến</p>
<p style="margin:0;font:400 15px/1.65 {FONT};color:{INK}"><b>{e(row['name'])}</b> · {e(row['phone'])}<br>{e(address(row))}</p>""" + (
        f'<p style="margin:8px 0 0;font:400 14px/1.6 {FONT};color:{MUTE}">Ghi chú: {e(row["note"])}</p>' if row['note'] else '')
    return item + details + ship_to


def _plain(row, cfg, intro, outro):
    lines = [intro, '',
             f'Mã đơn: {row["code"]}',
             f'Thời gian đặt: {when(row["created_at"])}',
             f'Sản phẩm: {cfg.product_name} x{row["qty"]}',
             f'Tạm tính: {money(row["unit_price"] * row["qty"])}',
             *([f'Giảm giá mã {row["kol_code"]} ({row["discount_bps"] / 100:g}%): -{money(row["discount_amount"])}']
               if _discount(row) else []),
             f'{_vat_label(row)}: {money(row["vat_amount"])}',
             f'Phí vận chuyển: {money(row["shipping_fee"]) if row["shipping_fee"] else "Miễn phí"}',
             f'{total_label(row)}: {money(row["amount"])}',
             f'Thanh toán: {method_label(row)}' + (f', mã giao dịch {row["momo_trans_id"] or "-"}' if row['method'] != 'cod' else ''),
             *([f'Mã vận đơn GHTK: {_label(row)}, theo dõi tại {TRACK_URL}{_label(row)}'] if _label(row) else []),
             '',
             f'Giao đến: {row["name"]} · {row["phone"]}',
             address(row)]
    if row['note']:
        lines.append(f'Ghi chú: {row["note"]}')
    lines += ['', outro, '',
              f'Hỗ trợ: gọi {SELLER["hotline"]}, Zalo {SELLER["zalo"]} · {cfg.public_base}/vi/chinh-sach-ban-hang.html',
              f'{SELLER["company"]} · MST {SELLER["tax_id"]}', SELLER['address']]
    return '\n'.join(lines) + '\n'


def buyer_email(row, cfg):
    """Receipt for the buyer: (subject, text, html)."""
    base = cfg.public_base
    e = escape
    first, cod = row['name'], is_cod(row)
    tag, title = ('THANH TOÁN KHI NHẬN HÀNG', 'shop đã nhận đơn hàng của bạn') if cod else ('ĐÃ THANH TOÁN', 'đơn hàng đã được xác nhận')
    lead = (f'Đơn <b style="color:{INK}">{e(row["code"])}</b> sẽ được giao qua Giao Hàng Tiết Kiệm. Bạn được mở xem hàng trước, rồi trả '
            f'<b style="color:{INK}">{money(row["amount"])}</b> khi nhận. Không phải trả thêm phí giao hàng.' if cod else
            f'PG Auto Health đã nhận đủ thanh toán cho đơn <b style="color:{INK}">{e(row["code"])}</b>. Shop sẽ liên hệ qua số điện thoại của bạn trước khi giao hàng.')
    subject = f'Xác nhận đơn hàng {row["code"]} · PG Auto Health'
    steps = ''.join(
        f'<tr><td width="34" valign="top" style="padding:0 0 14px"><div style="width:24px;height:24px;border-radius:12px;background:{bg};color:{fg};font:700 12px/24px {FONT};text-align:center">{n}</div></td>'
        f'<td valign="top" style="padding:2px 0 14px;font:400 14px/1.55 {FONT};color:{MUTE}"><b style="color:{INK}">{t}</b><br>{d}</td></tr>'
        for n, t, d, bg, fg in (
            ('✓', 'Đã nhận đơn hàng' if cod else 'Đã nhận thanh toán', 'Đơn của bạn đã được xác nhận.', TEAL, '#ffffff'),
            ('2', 'Nhận hàng và thanh toán', f'Mở xem hàng rồi trả {money(row["amount"])} tiền mặt cho nhân viên Giao Hàng Tiết Kiệm.', '#e9eef3', INK) if cod else
            ('2', 'Đóng gói và giao hàng', 'Shop gọi điện xác nhận và báo thời gian giao dự kiến.', '#e9eef3', INK),
            ('3', 'Cài ứng dụng PG Auto Health', 'Tải sẵn app để kết nối ngay khi nhận bộ OBD.', '#e9eef3', INK),
        ))
    body = f"""<p style="margin:0 0 10px"><span style="display:inline-block;padding:6px 12px;border-radius:999px;background:#e7f8f1;color:#0a7d5a;font:600 12px/1 {FONT};letter-spacing:.03em">{tag}</span></p>
<h1 style="margin:0 0 10px;font:700 26px/1.25 {FONT};color:{INK};letter-spacing:-.01em">Cảm ơn {e(first)}, {title}</h1>
<p style="margin:0 0 26px;font:400 15px/1.65 {FONT};color:{MUTE}">{lead}</p>
{_order_block(row, cfg, base)}
<p style="margin:30px 0 14px;font:700 13px/1 {FONT};color:{MUTE};letter-spacing:.06em;text-transform:uppercase">Tiếp theo</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{steps}</table>
<p style="margin:4px 0 18px;font-size:0">{_stores(base)}</p>"""
    preview = (f'Đơn {row["code"]}, trả {money(row["amount"])} khi nhận hàng.' if cod else
               f'Đơn {row["code"]} đã thanh toán {money(row["amount"])}. Shop sẽ liên hệ khi giao hàng.')
    html = _shell(preview, body, base)
    text = _plain(row, cfg, f'Cảm ơn {first}, PG Auto Health đã nhận ' + ('đơn hàng của bạn.' if cod else 'thanh toán cho đơn hàng của bạn.'),
                  (f'Bạn được mở xem hàng trước, rồi trả {money(row["amount"])} tiền mặt khi nhận.' if cod else
                   'Shop sẽ gọi điện xác nhận và báo thời gian giao dự kiến.') + ' Tải app PG Auto Health: '
                  f'{APPSTORE} · {PLAY}')
    return subject, text, html


def shop_email(row, cfg):
    """Notice for the shop: (subject, text, html)."""
    base = cfg.public_base
    e = escape
    subject = f'Đơn mới {row["code"]} · {money(row["amount"])} · {row["name"]}'
    body = f"""<p style="margin:0 0 10px"><span style="display:inline-block;padding:6px 12px;border-radius:999px;background:#e7f8f1;color:#0a7d5a;font:600 12px/1 {FONT}">ĐƠN MỚI · ĐÃ THANH TOÁN</span></p>
<h1 style="margin:0 0 20px;font:700 24px/1.3 {FONT};color:{INK}">{e(row['name'])} vừa đặt {row['qty']} bộ ELM327</h1>
{_order_block(row, cfg, base)}
<p style="margin:26px 0 26px"><a href="{base}/api/shop/admin" style="display:inline-block;padding:13px 22px;border-radius:999px;background:{TEAL};color:#ffffff;font:600 15px/1 {FONT};text-decoration:none">Mở danh sách đơn</a>
<a href="tel:{e(row['phone'])}" style="display:inline-block;margin-left:8px;padding:12px 20px;border-radius:999px;border:1px solid {LINE};color:{INK};font:600 15px/1 {FONT};text-decoration:none">Gọi khách</a></p>"""
    html = _shell(f'{row["name"]} · {money(row["amount"])} · {address(row)}', body, base)
    text = _plain(row, cfg, 'Có đơn mới đã thanh toán.', f'Danh sách đơn: {base}/api/shop/admin')
    return subject, text, html


def shipped_email(row, cfg):
    """Tracking code for the buyer: (subject, text, html)."""
    from urllib.parse import quote
    e = escape
    label = row['ship_label']
    link = TRACK_URL + quote(label, safe='')
    pay = f'Bạn trả {money(row["amount"])} khi nhận hàng' if is_cod(row) else 'Bạn không phải trả thêm tiền khi nhận hàng'
    subject = f'Mã vận đơn của đơn {row["code"]} · PG Auto Health'
    body = f"""<h1 style="margin:0 0 10px;font:700 26px/1.25 {FONT};color:{INK};letter-spacing:-.01em">{e(row['name'])}, đơn hàng của bạn đã có mã vận đơn</h1>
<p style="margin:0 0 22px;font:400 15px/1.65 {FONT};color:{MUTE}">Đơn <b style="color:{INK}">{e(row['code'])}</b> được giao qua Giao Hàng Tiết Kiệm. Trạng thái sẽ hiện sau khi đơn vị giao hàng lấy hàng tại shop. {pay} và được mở xem trước khi nhận.</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f9fb;border-radius:14px"><tr><td style="padding:16px 18px">
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">
{_row('Mã vận đơn', e(label), strong=True)}
{_row('Sản phẩm', f'{e(cfg.product_name)} x{row["qty"]}')}
{_row('Giao đến', e(address(row)))}
</table></td></tr></table>
<p style="margin:26px 0"><a href="{link}" style="display:inline-block;padding:13px 22px;border-radius:999px;background:{TEAL};color:#ffffff;font:600 15px/1 {FONT};text-decoration:none">Theo dõi đơn hàng</a></p>"""
    html = _shell(f'Mã vận đơn {label}', body, cfg.public_base)
    text = (f'{row["name"]}, đơn hàng {row["code"]} được giao qua Giao Hàng Tiết Kiệm.\n\n'
            f'Mã vận đơn: {label}\nTheo dõi: {link}\nGiao đến: {address(row)}\n\n'
            f'{pay} và được mở xem trước khi nhận.\n\n'
            f'Hỗ trợ: gọi {SELLER["hotline"]}, Zalo {SELLER["zalo"]}\n{SELLER["company"]}\n')
    return subject, text, html


def delivered_email(row, cfg):
    """Sent after GHTK reports the delivery: how to connect, warranty and returns. The facts repeat
    /vi/mua/ and /vi/chinh-sach-ban-hang.html; change them together."""
    e, base = escape, cfg.public_base
    code = row['code']
    subject = f'Đơn {code} đã giao thành công · PG Auto Health'
    steps = (('Cắm bộ đọc', 'Đỗ xe an toàn, cắm bộ đọc vào cổng OBD-II 16 chân của xe, thường nằm dưới vô lăng.'),
             ('Bật khóa điện và Bluetooth', 'Bật khóa điện, bật Bluetooth trên điện thoại rồi mở ứng dụng PG Auto Health.'),
             ('Chọn thiết bị trong ứng dụng', 'Chọn Kết nối OBD, chọn thiết bị và để giao thức Tự động. Trên iPhone, chọn bộ OBD ngay trong ứng dụng.'))
    step_rows = ''.join(
        f'<tr><td width="34" valign="top" style="padding:0 0 14px"><div style="width:24px;height:24px;border-radius:12px;background:{TEAL};color:#ffffff;font:700 12px/24px {FONT};text-align:center">{n}</div></td>'
        f'<td valign="top" style="padding:2px 0 14px;font:400 14px/1.55 {FONT};color:{MUTE}"><b style="color:{INK}">{t}</b><br>{d}</td></tr>'
        for n, (t, d) in enumerate(steps, 1))
    policies = (('Bảo hành 30 ngày', 'kể từ ngày nhận hàng, cho lỗi phần cứng khi dùng đúng hướng dẫn.'),
                ('Đổi trả trong 7 ngày', 'kể từ ngày nhận hàng nếu giao sai, thiếu hoặc sản phẩm lỗi do nhà sản xuất. Shop chịu phí gửi. Giữ lại hộp và phụ kiện.'))
    policy_rows = ''.join(f'<p style="margin:0 0 8px;font:400 14px/1.6 {FONT};color:{MUTE}"><b style="color:{INK}">{t}</b> {d}</p>'
                          for t, d in policies)
    head = f'margin:26px 0 14px;font:700 13px/1 {FONT};color:{MUTE};letter-spacing:.06em;text-transform:uppercase'
    body = f"""<p style="margin:0 0 10px"><span style="display:inline-block;padding:6px 12px;border-radius:999px;background:#e7f8f1;color:#0a7d5a;font:600 12px/1 {FONT};letter-spacing:.03em">ĐÃ GIAO HÀNG</span></p>
<h1 style="margin:0 0 10px;font:700 26px/1.25 {FONT};color:{INK};letter-spacing:-.01em">{e(row['name'])}, đơn hàng đã giao thành công</h1>
<p style="margin:0;font:400 15px/1.65 {FONT};color:{MUTE}">Giao Hàng Tiết Kiệm báo đơn <b style="color:{INK}">{e(code)}</b> ({e(cfg.product_name)} x{row['qty']}) đã đến tay bạn. Cảm ơn bạn đã chọn PG Auto Health. Nếu bạn chưa nhận được hàng, gọi ngay <a href="tel:{SELLER['hotline_href']}" style="color:{INK};font-weight:600;text-decoration:none">{SELLER['hotline']}</a> để shop kiểm tra.</p>
<p style="{head}">Kết nối trong 3 bước</p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0">{step_rows}</table>
<p style="margin:0 0 16px;font:400 13px/1.6 {FONT};color:{MUTE}">Không thao tác ứng dụng khi đang lái xe. Các thông số hiển thị tùy theo xe.</p>
<p style="margin:0;font-size:0">{_stores(base)}</p>
<p style="{head}">Bảo hành và đổi trả</p>
{policy_rows}
<p style="margin:0 0 26px;font:400 14px/1.6 {FONT}"><a href="{base}/vi/chinh-sach-ban-hang.html" style="color:#0a7d5a">Xem chính sách đầy đủ</a></p>"""
    html = _shell('Hướng dẫn kết nối trong 3 bước, bảo hành 30 ngày và đổi trả 7 ngày.', body, base)
    text = '\n'.join([
        f'{row["name"]}, Giao Hàng Tiết Kiệm báo đơn {code} ({cfg.product_name} x{row["qty"]}) đã giao thành công.',
        f'Nếu bạn chưa nhận được hàng, gọi ngay {SELLER["hotline"]} để shop kiểm tra.', '', 'Kết nối trong 3 bước:',
        *(f'{n}. {t}: {d}' for n, (t, d) in enumerate(steps, 1)),
        'Không thao tác ứng dụng khi đang lái xe. Các thông số hiển thị tùy theo xe.',
        f'Tải ứng dụng: {APPSTORE} · {PLAY}', '', *(f'{t} {d}' for t, d in policies),
        f'Chính sách đầy đủ: {base}/vi/chinh-sach-ban-hang.html', '',
        f'Hỗ trợ: gọi {SELLER["hotline"]}, Zalo {SELLER["zalo"]}', SELLER['company'], ''])
    return subject, text, html
