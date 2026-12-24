#!/usr/bin/python3
"""Nhập các khóa Google (Gemini) và khóa Zalo OA cho bot. Khóa không hiện trên màn hình, chỉ lưu trong /etc/pgah-zalo.env (và token trong /var/lib/pgah-zalo)."""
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
    req = urllib.request.Request('https://generativelanguage.googleapis.com/v1beta/models?pageSize=1', headers={'x-goog-api-key': key})
    try:
        with urllib.request.urlopen(req, timeout=20):
            return True
    except urllib.error.HTTPError as exc:
        if exc.code in (400, 401, 403):
            return False
        print(f'  Google trả về lỗi {exc.code}, chưa kiểm tra được khóa này. Vẫn lưu.')
    except OSError:
        print('  Không gọi được Google, chưa kiểm tra được khóa này. Vẫn lưu.')
    return True


def ask_google_keys(old):
    """All keys to use: the ones already saved, unless the owner starts over, plus the new ones."""
    keys = list(old)
    if keys:
        print(f'Đang có {len(keys)} khóa Google: ' + ', '.join('…' + k[-4:] for k in keys))
        if input('Bấm Enter để giữ và thêm khóa, gõ "xoa" để bỏ hết và nhập lại: ').strip().lower() in ('xoa', 'xóa'):
            keys = []
    while True:
        key = getpass.getpass(f'Khóa Google thứ {len(keys) + 1} (Enter khi đã nhập hết): ').strip()
        if not key:
            return keys or list(old)
        if not re.fullmatch(r'[\w.-]{20,300}', key):
            print('  Không đúng dạng. Mỗi lần chỉ dán một khóa.')
        elif key in keys:
            print('  Khóa này đã có rồi.')
        elif not ai_key_works(key):
            print('  Google không nhận khóa này, bỏ qua. Khóa mới tạo có thể cần chờ một phút rồi dán lại.')
        else:
            keys.append(key)
            print(f'  Đã nhận khóa …{key[-4:]}')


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
    print('Google tính hạn mức theo project. Muốn thêm lượt thì mỗi khóa phải thuộc một project khác nhau.')
    keys = ask_google_keys([k for k in env.get('GOOGLE_API_KEYS', '').split(',') if k])
    env['GOOGLE_API_KEYS'] = ','.join(keys)
    env.pop('ANTHROPIC_API_KEY', None)                             # the bot no longer uses it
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
    print('\nKhóa Google:', f'{len(keys)} khóa' if state.get('ai') else 'chưa có')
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
