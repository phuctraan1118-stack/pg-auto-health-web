#!/bin/bash
# PG Auto Health: cài bot Zalo thành một dịch vụ riêng. Không đổi dịch vụ đơn hàng hay trang web, chỉ thêm đường dẫn /api/zalo/ vào nginx.
# Tự gỡ sạch nếu lỗi. Bước cuối (nhập khóa) có thể bỏ qua và chạy lại sau.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP=/opt/pgah-zalo; ENVF=/etc/pgah-zalo.env; SHOP_ENV=/etc/pgah-shop.env; UNIT=/etc/systemd/system/pgah-zalo.service
VHOST=/etc/nginx/sites-available/pgautohealth-web.conf; VBK="$VHOST.bak-zalo-$(date +%Y%m%d-%H%M%S)"
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
[ ! -e "$APP" ] && [ ! -e "$UNIT" ] || { echo "Bot đã được cài rồi, dừng lại"; exit 1; }
id pgah-shop >/dev/null || { echo "Không thấy dịch vụ shop, dừng lại"; exit 1; }
grep -q 'location /api/shop/' "$VHOST" || { echo "Cấu hình nginx khác với dự kiến, dừng lại"; exit 1; }
! grep -q '/api/zalo/' "$VHOST" || { echo "nginx đã có /api/zalo/, dừng lại"; exit 1; }
! ss -ltnH 'sport = :8791' | grep -q . || { echo "Cổng 8791 đang có chương trình khác dùng, dừng lại"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Gói bị lỗi"; exit 1; }
/usr/bin/python3 -c 'import sys; sys.exit(sys.version_info < (3, 10))' || { echo "Cần Python 3.10 trở lên, dừng lại"; exit 1; }
/usr/bin/python3 -c 'import ensurepip, venv' 2>/dev/null || { echo "Cài thêm gói python3-venv của hệ điều hành..."; apt-get install -y -q python3-venv; }

nginx_changed=0
rollback() {
  trap - ERR INT TERM
  systemctl disable --now pgah-zalo 2>/dev/null || true
  if [ $nginx_changed = 1 ]; then cp -a "$VBK" "$VHOST"; nginx -t && systemctl reload nginx; fi
  rm -rf "$APP" "$UNIT" "$ENVF" /var/lib/pgah-zalo; systemctl daemon-reload
  echo "CÓ LỖI, đã gỡ bot. Shop và trang web vẫn như cũ."; exit 1
}
trap rollback ERR INT TERM

echo "1/4 Cài chương trình và thư viện"
install -d -m 755 -o root -g root "$APP"
install -m 644 -o root -g root "$HERE"/app/* "$APP/"
chmod 700 "$APP/nhap-zalo.py"
/usr/bin/python3 -m venv "$APP/venv"
"$APP/venv/bin/pip" install -q --disable-pip-version-check --no-cache-dir --only-binary :all: --require-hashes -r "$APP/requirements.txt"
chmod -R go+rX,go-w "$APP/venv"

echo "2/4 Chạy thử với Zalo giả lập"
T="$(mktemp -d)"; cp "$APP"/*.py "$APP"/*.json "$APP"/*.md "$HERE/test_zalo.py" "$T/"; chown -R pgah-shop "$T"
(cd "$T" && runuser -u pgah-shop -- env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$T" TMPDIR="$T" "$APP/venv/bin/python" test_zalo.py >"$T/ket-qua.txt" 2>&1) || { tail -30 "$T/ket-qua.txt"; rm -rf "$T"; false; }
tail -3 "$T/ket-qua.txt"; rm -rf "$T"

echo "3/4 Bật dịch vụ"
# Mật khẩu quản trị và bot Telegram dùng chung với shop, chép thẳng trên máy chủ, không in ra
install -m 640 -o root -g pgah-shop /dev/null "$ENVF"
grep -E '^(ADMIN_PASSWORD|TELEGRAM_ENDPOINT|TELEGRAM_BOT_TOKEN|TELEGRAM_CHAT_ID)=.' "$SHOP_ENV" >"$ENVF"
grep -q '^ADMIN_PASSWORD=' "$ENVF"
printf 'AI_EFFORT=medium\nANTHROPIC_API_KEY=\nZALO_APP_ID=\nZALO_APP_SECRET=\nZALO_OA_SECRET=\n' >>"$ENVF"
install -m 644 -o root -g root "$HERE/pgah-zalo.service" "$UNIT"
systemctl daemon-reload
systemctl enable -q --now pgah-zalo
code() { curl -s -o /dev/null -m 10 -w '%{http_code}' "$@" || true; }
for i in $(seq 1 40); do [ "$(code http://127.0.0.1:8791/api/zalo/health)" = 200 ] && break; sleep 0.5; done
[ "$(code http://127.0.0.1:8791/api/zalo/health)" = 200 ]
[ "$(code http://127.0.0.1:8791/api/zalo/admin)" = 401 ]

echo "4/4 Mở đường dẫn /api/zalo/"
cp -a "$VHOST" "$VBK"
nginx_changed=1
/usr/bin/python3 - "$VHOST" "$HERE/nginx-location.conf" <<'PY'
import re, sys
path, snippet = sys.argv[1:]
with open(path) as f: conf = f.read()
with open(snippet) as f: lines = [l for l in f.read().splitlines() if not l.startswith('#')]
found = list(re.finditer(r'^([ \t]*)location /api/shop/ \{', conf, re.M))
assert len(found) == 1, 'location /api/shop/ phải có đúng một chỗ'
m = found[0]
block = ''.join(f'{m.group(1)}{l}\n' for l in lines)
with open(path, 'w') as f: f.write(conf[:m.start()] + block + '\n' + conf[m.start():])
PY
nginx -t
systemctl reload nginx
sleep 1
site() { code --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$1"; }
[ "$(site /api/zalo/health)" = 200 ]
[ "$(site /api/zalo/admin)" = 401 ]
[ "$(site /api/shop/health)" = 200 ]
[ "$(site /api/roads/health)" = 200 ]
[ "$(site /vi/)" = 200 ]
trap - ERR INT TERM
echo "CÀI XONG. Bot đang ở chế độ chạy thử, chưa trả lời khách nào."
echo
/usr/bin/python3 "$APP/nhap-zalo.py" || echo "Khi có khóa, chạy lại: sudo python3 $APP/nhap-zalo.py"
