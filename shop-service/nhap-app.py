#!/usr/bin/python3
"""Nối doanh thu app với Google Play hoặc App Store. Khóa chỉ lưu trên máy chủ này, không hiện ra màn hình.

  sudo python3 /opt/pgah-shop/nhap-app.py google /đường/dẫn/tệp-khóa.json
  sudo python3 /opt/pgah-shop/nhap-app.py apple  /đường/dẫn/AuthKey_XXXXXXXXXX.p8
"""
import grp
import json
import os
import re
import subprocess
import sys
import time
import urllib.request

ENVF = '/etc/pgah-shop.env'
KEYS = '/etc/pgah-shop-keys'


def ask(text, pattern):
    value = input(text + ': ').strip()
    if not re.fullmatch(pattern, value):
        sys.exit('Giá trị trống hoặc không đúng dạng, chưa lưu gì.')
    return value


def keep_key(name, pem):
    """Tệp khóa: root ghi, dịch vụ chỉ đọc."""
    group = grp.getgrnam('pgah-shop').gr_gid
    os.makedirs(KEYS, mode=0o750, exist_ok=True)
    os.chown(KEYS, 0, group)
    os.chmod(KEYS, 0o750)
    path, part = f'{KEYS}/{name}', f'{KEYS}/.{name}.part'
    if os.path.exists(part):
        os.unlink(part)
    with open(os.open(part, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w', encoding='ascii') as f:
        f.write(pem)
    if subprocess.run(['openssl', 'pkey', '-in', part, '-noout'], capture_output=True).returncode:
        os.unlink(part)
        sys.exit('Tệp khóa không đọc được, chưa lưu gì.')
    os.chown(part, 0, group)
    os.chmod(part, 0o640)
    os.replace(part, path)
    return path


def google(file):
    try:
        with open(file, encoding='utf-8') as f:
            key = json.load(f)
        email, pem = key['client_email'], key['private_key']
        assert key['type'] == 'service_account' and re.fullmatch(r'[A-Za-z0-9_.-]+@[A-Za-z0-9_.-]+\.iam\.gserviceaccount\.com', email)
    except (OSError, ValueError, KeyError, TypeError, AssertionError):
        sys.exit('Đây không phải tệp khóa JSON của tài khoản dịch vụ Google, chưa lưu gì.')
    print('Tài khoản dịch vụ:', email)
    bucket = ask('Địa chỉ kho báo cáo (Play Console, Tải báo cáo xuống, Doanh thu, nút Sao chép URI, dạng gs://pubsite_prod_rev_...)',
                 r'(gs://)?pubsite_prod_[A-Za-z0-9_.-]+(/.*)?')
    return {'PLAY_SALES_EMAIL': email, 'PLAY_SALES_BUCKET': bucket.removeprefix('gs://').split('/')[0], 'PLAY_SALES_KEY': keep_key('play.pem', pem)}


def apple(file):
    name = re.fullmatch(r'AuthKey_([A-Z0-9]{8,20})\.p8', os.path.basename(file))
    try:
        with open(file, encoding='ascii') as f:
            pem = f.read(10000)
    except (OSError, ValueError):
        pem = ''
    if '-----BEGIN PRIVATE KEY-----' not in pem:
        sys.exit('Đây không phải tệp khóa .p8 của App Store Connect, chưa lưu gì.')
    key_id = name[1] if name else ask('Key ID', r'[A-Z0-9]{8,20}')
    issuer = ask('Issuer ID (trang Integrations, phía trên danh sách khóa)', r'[0-9a-fA-F]{8}(-[0-9a-fA-F]{4}){3}-[0-9a-fA-F]{12}')
    vendor = ask('Vendor number (trang Payments and Financial Reports, góc trên)', r'[0-9]{6,12}')
    return {'APPLE_SALES_KEY_ID': key_id, 'APPLE_SALES_ISSUER': issuer, 'APPLE_SALES_VENDOR': vendor, 'APPLE_SALES_KEY': keep_key('appstore.p8', pem)}


def main():
    if len(sys.argv) != 3 or sys.argv[1] not in ('google', 'apple'):
        sys.exit(__doc__)
    if os.geteuid() != 0:
        sys.exit('Cần chạy bằng sudo')
    values = {'google': google, 'apple': apple}[sys.argv[1]](sys.argv[2])
    with open(ENVF, 'r+', encoding='utf-8') as f:      # giữ nguyên chủ sở hữu và quyền của tệp
        keep = [l for l in f.read().splitlines() if not l.startswith(tuple(n + '=' for n in values))]
        f.seek(0)
        f.write('\n'.join(keep + [f'{n}={v}' for n, v in values.items()]) + '\n')
        f.truncate()
    os.unlink(sys.argv[2])
    print('Đã lưu khóa và xóa tệp đã chép lên.')
    subprocess.run(['systemctl', 'restart', 'pgah-shop'], check=True)
    for _ in range(30):
        try:
            urllib.request.urlopen('http://127.0.0.1:8790/api/shop/health', timeout=3).read()
            print('XONG. Mở trang quản trị, mục Doanh thu, thẻ App. Số liệu bắt đầu về sau khoảng một phút.')
            return
        except OSError:
            time.sleep(0.3)
    sys.exit('Dịch vụ chưa chạy lại, xem: journalctl -u pgah-shop -n 20')


if __name__ == '__main__':
    main()
