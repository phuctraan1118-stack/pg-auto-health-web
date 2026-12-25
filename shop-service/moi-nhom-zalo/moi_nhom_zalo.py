#!/usr/bin/python3
"""Mời khách đã mua vào nhóm Zalo, mỗi người một thư riêng.

Chạy trên máy chủ shop qua gui.sh. Trình tự: hiện danh sách, gửi một thư mẫu cho chủ shop, rồi chỉ gửi
cho khách khi chủ shop gõ GUI. Mỗi địa chỉ được ghi vào bảng events (kind zalo_invite), nên chạy lại chỉ
gửi cho khách chưa nhận. Link nhóm và mã QR nằm trong gói cài, không nằm trong kho mã công khai.
"""
import argparse
import re
import smtplib
import sqlite3
import sys
import time
from datetime import datetime, timedelta, timezone
from email.message import EmailMessage
from html import escape

import pgah_email as pe

VN = timezone(timedelta(hours=7))
EMAIL_RE = re.compile(r'^[^@\s,;<>"]+@[^@\s,;<>"]+\.[^@\s,;<>".]+$')
KIND = 'zalo_invite'
SUBJECT = 'Mời bạn vào nhóm Zalo Cộng đồng PG Auto Health'
POINTS = (('Được hỗ trợ', 'Hỏi về cách kết nối bộ OBD, cách dùng ứng dụng và các thông số trên xe của bạn.'),
          ('Góp ý cho PG Auto Health', 'Điều gì chưa ổn, tính năng nào bạn muốn có, cứ nhắn thẳng trong nhóm. Đội ngũ PG Auto Health đọc và lắng nghe.'),
          ('Trao đổi với người dùng khác', 'Chia sẻ kinh nghiệm với những người cũng đang dùng PG Auto Health.'))
PRIVACY = 'Thành viên trong nhóm có thể thấy tin nhắn của nhau, bạn đừng gửi số điện thoại, địa chỉ hay mã đơn hàng vào nhóm.'
WHY = 'Bạn nhận thư này vì đã mua bộ OBD của PG Auto Health. Vào nhóm là tùy bạn, không ảnh hưởng đến bảo hành và hỗ trợ.'


def read_env(path):
    """path là tên file, hoặc số của file mà gui.sh đã mở sẵn bằng quyền root."""
    out = {}
    with open(int(path) if path.isdigit() else path, encoding='utf-8') as f:
        for line in f:
            line = line.strip()
            if '=' in line and line[0] not in '#;':
                k, v = line.split('=', 1)
                v = v.strip()
                out[k.strip()] = v[1:-1].strip() if len(v) > 1 and v[0] == v[-1] and v[0] in '"\'' else v
    return out


def invite(name, link, base, qr_src):
    """(subject, text, html)"""
    f, ink, mute = pe.FONT, pe.INK, pe.MUTE
    points = ''.join(f'<p style="margin:0 0 12px;font:400 15px/1.6 {f};color:{mute}"><b style="color:{ink}">{t}</b><br>{d}</p>' for t, d in POINTS)
    body = f"""<h1 style="margin:0 0 12px;font:700 26px/1.25 {f};color:{ink};letter-spacing:-.01em">{escape(name)}, mời bạn vào nhóm Zalo của PG Auto Health</h1>
<p style="margin:0 0 22px;font:400 15px/1.65 {f};color:{mute}">Cảm ơn bạn đã mua bộ OBD của PG Auto Health. Chúng tôi vừa mở nhóm Zalo <b style="color:{ink}">Cộng đồng PG Auto Health</b> để hỗ trợ khách hàng và lắng nghe góp ý của mọi người.</p>
{points}
<p style="margin:24px 0 26px"><a href="{escape(link)}" style="display:inline-block;padding:15px 26px;border-radius:999px;background:#0068ff;color:#ffffff;font:600 16px/1 {f};text-decoration:none">Vào nhóm Zalo</a></p>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f7f9fb;border-radius:14px"><tr>
<td width="148" style="padding:16px 0 16px 16px"><img src="{qr_src}" width="132" height="132" alt="Mã QR nhóm Zalo" style="display:block;border:0;width:132px;height:132px"></td>
<td style="padding:16px 18px;font:400 14px/1.6 {f};color:{mute}"><b style="color:{ink}">Đang đọc thư trên máy tính?</b><br>Mở Zalo trên điện thoại và quét mã này để vào nhóm.</td>
</tr></table>
<p style="margin:22px 0 8px;font:400 13px/1.6 {f};color:{mute}">{PRIVACY}</p>
<p style="margin:0 0 22px;font:400 13px/1.6 {f};color:{mute}">{WHY}</p>"""
    text = '\n'.join([f'{name}, mời bạn vào nhóm Zalo của PG Auto Health.', '',
                      'Cảm ơn bạn đã mua bộ OBD của PG Auto Health. Chúng tôi vừa mở nhóm Zalo "Cộng đồng PG Auto Health" để hỗ trợ khách hàng và lắng nghe góp ý của mọi người.', '',
                      f'Vào nhóm: {link}', '', *(f'- {t}: {d}' for t, d in POINTS), '', PRIVACY, WHY, '',
                      f'Hỗ trợ: gọi {pe.SELLER["hotline"]}, Zalo {pe.SELLER["zalo"]}', pe.SELLER['company'], pe.SELLER['address'], ''])
    return SUBJECT, text, pe._shell('Nhóm để hỗ trợ khách hàng và lắng nghe góp ý của bạn.', body, base)


def build(env, to, name, link, qr):
    base = env.get('PUBLIC_BASE', '').rstrip('/') or 'https://pgautohealth.com'
    subject, text, html = invite(name, link, base, 'cid:nhom-zalo-qr')
    msg = EmailMessage()
    msg['Subject'], msg['To'], msg['From'] = subject, to, env.get('SMTP_FROM') or env['SMTP_USER']
    if env.get('NOTIFY_EMAIL'):
        msg['Reply-To'] = env['NOTIFY_EMAIL']
    msg.set_content(text)
    msg.add_alternative(html, subtype='html')
    msg.get_payload()[1].add_related(qr, 'image', 'png', cid='<nhom-zalo-qr>', filename='nhom-zalo.png', disposition='inline')
    return msg


def send(env, msg):
    port = int(env.get('SMTP_PORT') or 465)
    cls = smtplib.SMTP_SSL if port == 465 else smtplib.SMTP
    with cls(env['SMTP_HOST'], port, timeout=30) as smtp:
        if cls is smtplib.SMTP and env.get('SMTP_TLS') != '0':
            smtp.starttls()
        if env.get('SMTP_USER'):
            smtp.login(env['SMTP_USER'], env.get('SMTP_PASSWORD', ''))
        smtp.send_message(msg)


def connect(path):
    db = sqlite3.connect(f'file:{path}?mode=rw', uri=True, timeout=15)
    db.row_factory = sqlite3.Row
    return db


def recipients(db, own=''):
    """Đơn đã trả tiền hoặc COD, chưa hủy hay hoàn. Trả về (chưa mời, đơn không có email, số đã mời)."""
    done = {r['detail'].lower() for r in db.execute('SELECT detail FROM events WHERE kind=? AND detail IS NOT NULL', (KIND,))}
    people, missing, invited = {}, [], set()
    for r in db.execute("SELECT code,name,phone,email,status,fulfilment,created_at FROM orders WHERE status IN ('paid','cod')"
                        " AND fulfilment NOT IN ('cancelled','returned') ORDER BY created_at DESC"):
        email = (r['email'] or '').strip()
        if not EMAIL_RE.match(email):
            missing.append(r)
        elif email.lower() == own.lower():
            continue
        elif email.lower() in done:
            invited.add(email.lower())
        else:
            people.setdefault(email.lower(), r)       # đơn mới nhất của mỗi địa chỉ
    return list(people.values()), missing, len(invited)


def state(r):
    return {'new': 'chờ giao', 'shipped': 'đang giao', 'done': 'đã giao'}.get(r['fulfilment'], r['fulfilment'])


def main(argv=None, ask=input, pause=1.0):
    p = argparse.ArgumentParser()
    for name in ('--env', '--link', '--qr'):
        p.add_argument(name, required=True)
    a = p.parse_args(argv)
    env = read_env(a.env)
    if not (env.get('SMTP_HOST') and (env.get('SMTP_FROM') or env.get('SMTP_USER'))):
        sys.exit('Shop chưa cài gửi mail, dừng lại.')
    with open(a.qr, 'rb') as f:
        qr = f.read()
    own = env.get('NOTIFY_EMAIL', '')
    db = connect(env.get('DB_PATH') or '/var/lib/pgah-shop/orders.db')
    people, missing, invited = recipients(db, own)

    print(f'\nKHÁCH SẼ NHẬN THƯ: {len(people)} người')
    for n, r in enumerate(people, 1):
        print(f'{n:>4}. {r["name"]} · {r["email"].strip()} · {r["code"]} · {state(r)}')
    if invited:
        print(f'\nĐã mời từ trước, không gửi lại: {invited} người')
    if missing:
        print(f'\nKHÔNG CÓ EMAIL, anh nhắn qua Zalo: {len(missing)} đơn')
        for r in missing:
            print(f'      {r["name"]} · {r["phone"]} · {r["code"]} · {state(r)}')
    if not people:
        print('\nKhông còn ai để gửi.')
        return 0

    if own:
        try:
            send(env, build(env, own, people[0]['name'], a.link, qr))
        except Exception as exc:
            sys.exit(f'\nKhông gửi được thư mẫu ({type(exc).__name__}: {exc}). Chưa gửi cho khách nào.')
        print(f'\nĐã gửi thư mẫu tới {own}. Anh mở xem trước (kiểm tra cả mục Spam).')
    drop = ask('\nBỏ ai ra (đơn thử, người nhà)? Gõ số thứ tự cách nhau bằng dấu phẩy, hoặc Enter để giữ hết: ')
    numbers = [x for x in re.split(r'[,\s]+', drop.strip()) if x]
    if not all(x.isdigit() and 1 <= int(x) <= len(people) for x in numbers):
        sys.exit('Số thứ tự chưa đúng. Chưa gửi cho khách nào, anh chạy lại lệnh.')
    skip = {int(x) for x in numbers}
    people = [r for n, r in enumerate(people, 1) if n not in skip]
    if not people:
        print('Không còn ai để gửi.')
        return 0
    if ask(f'Gửi cho {len(people)} khách? Gõ GUI rồi Enter để gửi, gõ gì khác để dừng: ').strip().upper() not in ('GUI', 'GỬI'):
        print('Đã dừng. Chưa gửi cho khách nào.')
        return 0

    failed = []
    for r in people:
        to = r['email'].strip()
        try:
            send(env, build(env, to, r['name'], a.link, qr))
        except Exception as exc:
            failed.append(to)
            print(f'  LỖI  {to} ({type(exc).__name__})')
        else:
            with db:
                db.execute('INSERT INTO events(at,code,kind,detail) VALUES(?,?,?,?)',
                           (datetime.now(VN).isoformat(timespec='seconds'), r['code'], KIND, to))
            print(f'  Đã gửi  {to}')
        time.sleep(pause)            # Resend giới hạn số thư mỗi giây
    print(f'\nXONG: đã gửi {len(people) - len(failed)}/{len(people)} thư.' + (' Chạy lại lệnh để gửi lại các thư lỗi.' if failed else ''))
    return 1 if failed else 0


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (KeyboardInterrupt, EOFError):
        sys.exit('\nĐã dừng.')
