#!/bin/bash
# PG Auto Health: cập nhật bot Zalo đã cài. Giữ nguyên khóa, dữ liệu và nginx. Tự quay lại bản cũ nếu lỗi.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
APP=/opt/pgah-zalo; BK="$APP/ban-cu/$(date +%Y%m%d-%H%M%S)"
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
[ -f "$APP/pgah_zalo.py" ] || { echo "Bot chưa được cài, dừng lại"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Gói bị lỗi"; exit 1; }
cmp -s "$HERE/app/requirements.txt" "$APP/requirements.txt" || { echo "Thư viện đã đổi, cần gói cài khác, dừng lại"; exit 1; }

T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp "$HERE"/app/* "$HERE/test_zalo.py" "$T/"; chown -R pgah-shop "$T"
(cd "$T" && runuser -u pgah-shop -- env -i PATH=/usr/bin:/bin LANG=C.UTF-8 HOME="$T" TMPDIR="$T" "$APP/venv/bin/python" test_zalo.py >"$T/ket-qua.txt" 2>&1) || { tail -30 "$T/ket-qua.txt"; echo "Bài thử không đạt, chưa đổi gì"; exit 1; }
tail -3 "$T/ket-qua.txt"

mkdir -p -m 700 "$BK"
find "$APP" -maxdepth 1 -type f -exec cp -a {} "$BK/" \;
rollback() { trap - ERR INT TERM; cp -a "$BK"/* "$APP/"; systemctl restart pgah-zalo || true; echo "CÓ LỖI, đã quay lại bản cũ"; exit 1; }
trap rollback ERR INT TERM
install -m 644 -o root -g root "$HERE"/app/* "$APP/"
chmod 700 "$APP/nhap-zalo.py"
systemctl restart pgah-zalo
code() { curl -s -o /dev/null -m 10 -w '%{http_code}' "$@" || true; }
for i in $(seq 1 40); do [ "$(code http://127.0.0.1:8791/api/zalo/health)" = 200 ] && break; sleep 0.5; done
[ "$(code http://127.0.0.1:8791/api/zalo/health)" = 200 ]
admin="$(code http://127.0.0.1:8791/api/zalo/admin)"      # 401: mật khẩu như cũ, 303: trang đăng nhập mới của shop
[ "$admin" = 401 ] || [ "$admin" = 303 ]
trap - ERR INT TERM
echo "CẬP NHẬT XONG bot Zalo (bản cũ ở $BK)"
