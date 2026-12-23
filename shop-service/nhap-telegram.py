#!/usr/bin/python3
"""Nối bot Telegram với shop. Mã bot không hiện trên màn hình và chỉ lưu trong /etc/pgah-shop.env."""
import getpass
import json
import os
import re
import secrets
import subprocess
import sys
import time
import urllib.error
import urllib.request

ENVF = '/etc/pgah-shop.env'
WAIT_SECONDS = 300
PAUSE_FILE = '/run/pgah-telegram-pause'   # dịch vụ shop tạm ngừng đọc tin của bot khi có tệp này


def call(base, token, method, **payload):
    req = urllib.request.Request(f'{base}/bot{token}/{method}', data=json.dumps(payload).encode(),
                                 headers={'Content-Type': 'application/json', 'User-Agent': 'pgah-shop/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return 200, json.loads(res.read()).get('result')
    except urllib.error.HTTPError as exc:
        return exc.code, None
    except (OSError, ValueError):
        return 0, None


def find_chat(base, token, code):
    """The chat where the owner sent the one-time code, so nobody else can take the notifications."""
    offset, end, busy_until = None, time.time() + WAIT_SECONDS, time.time() + 45
    while time.time() < end:
        status, updates = call(base, token, 'getUpdates', timeout=10, **({'offset': offset} if offset else {}))
        if status == 409 and time.time() > busy_until:     # lần đọc cuối của dịch vụ shop kéo dài tối đa 25 giây
            sys.exit('Bot này đang được một chương trình khác dùng. Tạo bot mới ở BotFather rồi chạy lại.')
        for u in updates or ():
            offset = u['update_id'] + 1
            m = u.get('message') or {}
            if code in (m.get('text') or ''):
                return m['chat']
        if status != 200:
            time.sleep(3)
    sys.exit('Chưa nhận được tin của anh, chưa lưu gì. Chạy lại khi sẵn sàng.')


def main():
    if os.geteuid() != 0:
        sys.exit('Cần chạy bằng sudo')
    token = getpass.getpass('Dán mã bot (token) rồi bấm Enter, màn hình sẽ không hiện gì. Bấm Enter luôn để bỏ qua: ').strip()
    if not token:
        print('Bỏ qua. Khi có mã, chạy: sudo python3 /opt/pgah-shop/nhap-telegram.py')
        return
    if not re.fullmatch(r'\d{5,15}:[A-Za-z0-9_-]{30,60}', token):
        sys.exit('Mã không đúng dạng, chưa lưu gì.')
    with open(ENVF, encoding='utf-8') as f:
        lines = f.read().splitlines()
    env = dict(l.split('=', 1) for l in lines if '=' in l and not l.startswith('#'))
    base = env.get('TELEGRAM_ENDPOINT', '').strip() or 'https://api.telegram.org'
    status, bot = call(base, token, 'getMe')
    if status != 200:
        sys.exit('Telegram không nhận mã này, chưa lưu gì.' if status in (401, 404) else 'Không gọi được Telegram, chưa lưu gì. Thử lại sau.')
    code = 'PG' + secrets.token_hex(4)
    print(f'\nĐã thấy bot @{bot["username"]}. Mở liên kết này rồi bấm Start (Bắt đầu):\n\n  https://t.me/{bot["username"]}?start={code}\n')
    print(f'Hoặc nhắn cho bot đúng chữ: {code}\nĐang chờ tin của anh, tối đa 5 phút...', flush=True)
    try:
        with open(PAUSE_FILE, 'w'):
            pass
        chat = find_chat(base, token, code)
    finally:
        if os.path.exists(PAUSE_FILE):
            os.unlink(PAUSE_FILE)
    status, _ = call(base, token, 'sendMessage', chat_id=chat['id'], text='Đã nối với shop PG Auto Health. Đơn đã thanh toán sẽ báo về đây.')
    if status != 200:
        sys.exit('Bot chưa gửi được tin cho anh, chưa lưu gì.')
    keep = [l for l in lines if not l.startswith(('TELEGRAM_BOT_TOKEN=', 'TELEGRAM_CHAT_ID='))]
    with open(ENVF, 'r+', encoding='utf-8') as f:      # giữ nguyên chủ sở hữu và quyền của tệp
        f.write('\n'.join(keep + ['TELEGRAM_BOT_TOKEN=' + token, f'TELEGRAM_CHAT_ID={chat["id"]}']) + '\n')
        f.truncate()
    subprocess.run(['systemctl', 'restart', 'pgah-shop'], check=True)
    for _ in range(30):
        try:
            urllib.request.urlopen('http://127.0.0.1:8790/api/shop/health', timeout=3).read()
            print(f'XONG: bot sẽ báo đơn cho {chat.get("title") or chat.get("first_name") or "anh"}.')
            return
        except OSError:
            time.sleep(0.3)
    sys.exit('Dịch vụ chưa chạy lại, xem: journalctl -u pgah-shop -n 20')


if __name__ == '__main__':
    main()
