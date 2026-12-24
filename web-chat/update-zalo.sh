#!/bin/bash
# PG Auto Health: thêm nút Zalo gặp nhân viên vào cụm nút nổi và khung chat. Cập nhật cách viết của bot. Tự quay lại nếu lỗi.
set -Eeuo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"; APP=/opt/pgah-zalo; BK="$APP/ban-cu/$(date +%Y%m%d-%H%M%S)"
WEB=/var/www/pgautohealth; NEW="$WEB/releases/20261224-zalo-nhan-vien"
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Gói bị lỗi"; exit 1; }
OLD="$(readlink -f "$WEB/current")"
[ -d "$OLD/vi" ] && [ ! -e "$NEW" ] || { echo "Bản web khác với dự kiến, dừng lại, chưa đổi gì"; exit 1; }
(cd "$OLD/assets" && sha256sum -c --quiet "$HERE/TRUOC-web") || { echo "Nút nổi hoặc khung chat trên web khác bản dự kiến, dừng lại, chưa đổi gì"; exit 1; }
(cd "$APP" && sha256sum -c --quiet "$HERE/TRUOC-bot") || { echo "Bot trên máy chủ khác bản dự kiến, dừng lại, chưa đổi gì"; exit 1; }
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp "$HERE"/app/* "$HERE/test_zalo.py" "$T/"; chown -R pgah-shop "$T"
(cd "$T" && runuser -u pgah-shop -- env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$T" TMPDIR="$T" "$APP/venv/bin/python" test_zalo.py >"$T/ket-qua.txt" 2>&1) || { tail -30 "$T/ket-qua.txt"; echo "Bài thử không đạt, chưa đổi gì"; exit 1; }
tail -3 "$T/ket-qua.txt"
mkdir -p -m 700 "$BK"
find "$APP" -maxdepth 1 -type f -exec cp -a {} "$BK/" \;
rollback() {
  trap - ERR INT TERM; set +e
  ln -sfn "$OLD" "$WEB/current.quay-lai" && mv -T "$WEB/current.quay-lai" "$WEB/current"; rm -rf "$NEW"
  cp -a "$BK"/* "$APP/"; systemctl restart pgah-zalo
  echo "CÓ LỖI, đã quay lại như cũ"; exit 1
}
trap rollback ERR INT TERM
install -m 644 -o root -g root "$HERE"/app/* "$APP/"
chmod 700 "$APP/nhap-zalo.py"
systemctl restart pgah-zalo
for i in $(seq 1 40); do [ "$(curl -s -o /dev/null -m 10 -w '%{http_code}' http://127.0.0.1:8791/api/tu-van/trang-thai || true)" = 200 ] && break; sleep 0.5; done
cp -a "$OLD" "$NEW"
install -m 644 -o root -g root "$HERE"/assets/* "$NEW/assets/"
find "$NEW" -name '*.html' -exec sed -i 's/lien-he\.js?v=20261224c/lien-he.js?v=20261224d/; s/tu-van\.js?v=20261224a/tu-van.js?v=20261224b/' {} +
grep -q 'lien-he\.js?v=20261224d' "$NEW/vi/index.html"; grep -q 'tu-van\.js?v=20261224b' "$NEW/vi/index.html"
ln -sfn "$NEW" "$WEB/current.moi" && mv -T "$WEB/current.moi" "$WEB/current"
for p in /vi/ /vi/mua/ /vi/thanh-toan/ /en/ /assets/lien-he.js /assets/lien-he.css /assets/tu-van.js /assets/tu-van.css /zalo_verifierFk2r0khIFrmpu8Lz-TqE8nl8gIxtlNjpC34n.html /api/tu-van/trang-thai /api/shop/health; do
  c="$(curl -s -o /dev/null -m 10 -w '%{http_code}' --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$p" || true)"
  [ "$c" = 200 ] || { echo "$p trả về $c"; false; }
done
trap - ERR INT TERM
echo "CÀI XONG nút Zalo gặp nhân viên. Web đang chạy: $NEW (bản trước: $OLD)"
