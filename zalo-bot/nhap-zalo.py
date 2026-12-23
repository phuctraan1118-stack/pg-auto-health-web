#!/usr/bin/python3
"""Nhập khóa AI và khóa Zalo OA cho bot. Khóa không hiện trên màn hình, chỉ lưu trong /etc/pgah-zalo.env (và token trong /var/lib/pgah-zalo)."""
import getpass
import json
import os
import pwd
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request

ENVF, SHOP_ENV = '/etc/pgah-zalo.env', '/etc/pgah-shop.env'
TOKEN_FILE = '/var/lib/pgah-zalo/refresh-moi'
HEALTH = 'http://127.0.0.1:8791/api/zalo/health'
FROM_SHOP = ('ADMIN_PASSWORD', 'TELEGRAM_ENDPOINT', 'TELEGRAM_BOT_TOKEN', 'TELEGRAM_CHAT_ID')
ZALO = (('ZALO_APP_ID', 'App ID (ID ứng dụng)', r'\d{5,30}'),
        ('ZALO_APP_SECRET', 'Khóa bí mật của ứng dụng (App Secret)', r'[\w-]{8,100}'),
        ('ZALO_OA_SECRET', 'OA Secret Key (trong mục Webhook)', r'[\w-]{8,100}'))


def read_env(path):
    with open(path, encoding='utf-8') as f:
        return dict(line.split('=', 1) for line in f.read().splitlines() if '=' in line and not line.startswith('#'))


def ask(label, pattern, kept):
    """A new value, or '' when Enter is pressed."""
    while True:
        value = getpass.getpass(f'{label}{" (đã có, Enter để giữ)" if kept else " (Enter để bỏ qua)"}: ').strip()
        if not value or re.fullmatch(pattern, value):
            return value
        print('  Không đúng dạng, dán lại hoặc bấm Enter để bỏ qua.')


def ai_key_works(key):
    req = urllib.request.Request('https://api.anthropic.com/v1/models', headers={'x-api-key': key, 'anthropic-version': '2023-06-01'})
    try:
        with urllib.request.urlopen(req, timeout=20):
            return True
    except urllib.error.HTTPError as exc:
        if exc.code in (401, 403):
            return False
        print(f'  Dịch vụ AI trả về lỗi {exc.code}, chưa kiểm tra được khóa. Vẫn lưu.')
    except OSError:
        print('  Không gọi được dịch vụ AI, chưa kiểm tra được khóa. Vẫn lưu.')
    return True


def save_token(token):
    try:
        os.unlink(TOKEN_FILE)
    except FileNotFoundError:
        pass
    owner = pwd.getpwnam('pgah-shop')
    fd = os.open(TOKEN_FILE, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600)
    with os.fdopen(fd, 'w') as f:
        os.fchown(fd, owner.pw_uid, owner.pw_gid)
        f.write(token)


def main():
    if os.geteuid() != 0:
        sys.exit('Cần chạy bằng sudo')
    env, shop = read_env(ENVF), read_env(SHOP_ENV)
    env.update({k: shop[k] for k in FROM_SHOP if shop.get(k)})     # follow password or Telegram changes in the shop
    print('Dán từng khóa rồi bấm Enter. Màn hình sẽ không hiện gì khi dán.\n')
    key = ask('Khóa AI (bắt đầu bằng sk-ant-)', r'sk-ant-[\w-]{20,200}', env.get('ANTHROPIC_API_KEY'))
    if key and not ai_key_works(key):
        sys.exit('Dịch vụ AI không nhận khóa này, chưa lưu gì. Kiểm tra lại rồi chạy lại lệnh.')
    if key:
        env['ANTHROPIC_API_KEY'] = key
    print('\nPhần Zalo: chưa có OA thì bấm Enter 4 lần để bỏ qua.')
    for name, label, pattern in ZALO:
        env[name] = ask(label, pattern, env.get(name)) or env.get(name, '')
    token = ask('Refresh token của OA', r'[\w.~+/=-]{20,3000}', os.path.exists('/var/lib/pgah-zalo/zalo.db') and health().get('zalo'))
    with open(ENVF, 'r+', encoding='utf-8') as f:                  # keeps owner and mode
        f.write(''.join(f'{k}={v}\n' for k, v in env.items()))
        f.truncate()
    if token:
        save_token(token)
    subprocess.run(['systemctl', 'restart', 'pgah-zalo'], check=True)
    state = {}
    for _ in range(40):
        state = health()
        if state.get('ok') and (state.get('zalo') or not env['ZALO_APP_ID']):
            break
        time.sleep(0.5)
    if not state.get('ok'):
        sys.exit('Bot chưa chạy lại, xem: journalctl -u pgah-zalo -n 20')
    print('\nKhóa AI:', 'đã có' if state.get('ai') else 'chưa có')
    print('Zalo OA:', 'đã nối' if state.get('zalo') else 'chưa nối (xem lý do trong trang quản trị)' if env['ZALO_APP_ID'] else 'chưa nhập')
    print('Trang quản trị: https://pgautohealth.com/api/zalo/admin')


def health():
    try:
        with urllib.request.urlopen(HEALTH, timeout=3) as res:
            return json.loads(res.read())
    except (OSError, ValueError):
        return {}


if __name__ == '__main__':
    main()
