#!/usr/bin/python3
"""Lưu khóa ứng dụng TikTok Shop. Khóa bí mật không hiện trên màn hình và chỉ lưu trong /etc/pgah-shop.env."""
import getpass
import os
import re
import subprocess
import sys
import time
import urllib.request

ENVF = '/etc/pgah-shop.env'
NAMES = ('TIKTOK_APP_KEY', 'TIKTOK_APP_SECRET', 'TIKTOK_SERVICE_ID')


def main():
    if os.geteuid() != 0:
        sys.exit('Cần chạy bằng sudo')
    print('Mở ứng dụng trong TikTok Shop Partner Center, mục App & Service, để lấy ba giá trị sau.')
    values = (input('App key: ').strip(), getpass.getpass('App secret (màn hình sẽ không hiện gì): ').strip(), input('Service ID: ').strip())
    if not all(re.fullmatch(r'[A-Za-z0-9_-]{4,200}', v) for v in values):
        sys.exit('Có giá trị trống hoặc không đúng dạng, chưa lưu gì.')
    with open(ENVF, 'r+', encoding='utf-8') as f:      # giữ nguyên chủ sở hữu và quyền của tệp
        keep = [l for l in f.read().splitlines() if not l.startswith(tuple(n + '=' for n in NAMES))]
        f.seek(0)
        f.write('\n'.join(keep + [f'{n}={v}' for n, v in zip(NAMES, values)]) + '\n')
        f.truncate()
    subprocess.run(['systemctl', 'restart', 'pgah-shop'], check=True)
    for _ in range(30):
        try:
            urllib.request.urlopen('http://127.0.0.1:8790/api/shop/health', timeout=3).read()
            print('XONG. Mở trang quản trị, mục Sàn bán hàng, rồi bấm Nối TikTok Shop.')
            return
        except OSError:
            time.sleep(0.3)
    sys.exit('Dịch vụ chưa chạy lại, xem: journalctl -u pgah-shop -n 20')


if __name__ == '__main__':
    main()
