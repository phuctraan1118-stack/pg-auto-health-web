#!/bin/bash
# PG Auto Health: cài khung chat tư vấn trên web (cập nhật dịch vụ bot, mở /api/tu-van/, tạo bản web mới từ bản đang chạy).
# Giữ nguyên khóa, dữ liệu và dịch vụ đơn hàng. Lỗi ở bước nào cũng tự quay lại như cũ.
set -Eeuo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; STAMP="$(date +%Y%m%d-%H%M%S)"
APP=/opt/pgah-zalo; BK="$APP/ban-cu/$STAMP"; WEB=/var/www/pgautohealth; NEW="$WEB/releases/20261224-tu-van"
VHOST=/etc/nginx/sites-available/pgautohealth-web.conf; VBK="$VHOST.bak-tu-van-$STAMP"
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Gói bị lỗi"; exit 1; }
(cd "$APP" && sha256sum -c --quiet "$HERE/TRUOC") || { echo "Bot trên máy chủ khác với bản dự kiến, dừng lại, chưa đổi gì"; exit 1; }
OLD="$(readlink -f "$WEB/current")"
[ -d "$OLD/vi" ] && [ ! -e "$NEW" ] || { echo "Bản web khác với dự kiến, dừng lại, chưa đổi gì"; exit 1; }
! grep -q '/api/tu-van/' "$VHOST" || { echo "nginx đã có /api/tu-van/, dừng lại"; exit 1; }

echo "1/4 Chạy thử với Google và Zalo giả lập"
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp "$HERE"/app/* "$HERE/test_zalo.py" "$T/"; chown -R pgah-shop "$T"
(cd "$T" && runuser -u pgah-shop -- env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$T" TMPDIR="$T" "$APP/venv/bin/python" test_zalo.py >"$T/ket-qua.txt" 2>&1) || { tail -30 "$T/ket-qua.txt"; echo "Bài thử không đạt, chưa đổi gì"; exit 1; }
tail -3 "$T/ket-qua.txt"

mkdir -p -m 700 "$BK"
find "$APP" -maxdepth 1 -type f -exec cp -a {} "$BK/" \;
cp -a "$VHOST" "$VBK"
rollback() {
  trap - ERR INT TERM; set +e
  ln -sfn "$OLD" "$WEB/current.quay-lai" && mv -T "$WEB/current.quay-lai" "$WEB/current"
  rm -rf "$NEW"; cp -a "$VBK" "$VHOST"; nginx -t -q && systemctl reload nginx
  cp -a "$BK"/* "$APP/"; rm -f "$APP/zalo_web.py"; systemctl restart pgah-zalo
  echo "CÓ LỖI, đã quay lại như cũ"; exit 1
}
trap rollback ERR INT TERM
code() { curl -s -o /dev/null -m 10 -w '%{http_code}' "$@" || true; }
site() { code --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$1"; }

echo "2/4 Cập nhật dịch vụ bot"
install -m 644 -o root -g root "$HERE"/app/* "$APP/"
chmod 700 "$APP/nhap-zalo.py"
systemctl restart pgah-zalo
for i in $(seq 1 40); do [ "$(code http://127.0.0.1:8791/api/zalo/health)" = 200 ] && break; sleep 0.5; done
[ "$(code http://127.0.0.1:8791/api/tu-van/trang-thai)" = 200 ]

echo "3/4 Mở đường dẫn /api/tu-van/"
/usr/bin/python3 -I - "$VHOST" "$HERE/nginx-location.conf" <<'PY'
import re, sys
path, snippet = sys.argv[1:]
with open(path) as f: conf = f.read()
with open(snippet) as f: lines = f.read().splitlines()
found = list(re.finditer(r'^([ \t]*)location /api/zalo/ \{', conf, re.M))
assert len(found) == 1, 'location /api/zalo/ phải có đúng một chỗ'
m = found[0]
with open(path, 'w') as f: f.write(conf[:m.start()] + ''.join(f'{m.group(1)}{l}\n' for l in lines) + '\n' + conf[m.start():])
PY
nginx -t -q
systemctl reload nginx
sleep 1
[ "$(site /api/tu-van/trang-thai)" = 200 ]

echo "4/4 Đưa khung chat lên web"
cp -a "$OLD" "$NEW"
install -m 644 -o root -g root "$HERE"/assets/* "$NEW/assets/"
/usr/bin/python3 -I "$HERE/gan-web.py" "$NEW"
chown -R root:root "$NEW"; chmod -R go+rX,go-w "$NEW"
ln -sfn "$NEW" "$WEB/current.moi" && mv -T "$WEB/current.moi" "$WEB/current"
for p in / /vi/ /vi/mua/ /vi/thanh-toan/ /vi/chinh-sach/bao-mat.html /en/ /assets/tu-van.js /assets/tu-van.css /zalo_verifierFk2r0khIFrmpu8Lz-TqE8nl8gIxtlNjpC34n.html /api/shop/health /api/zalo/health /api/roads/health; do
  c="$(site "$p")"; [ "$c" = 200 ] || [ "$p$c" = /302 ] || { echo "$p trả về $c"; false; }
done
trap - ERR INT TERM
echo "CÀI XONG khung chat tư vấn. Web đang chạy: $NEW (bản trước: $OLD)"
