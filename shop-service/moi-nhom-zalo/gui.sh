#!/bin/bash
# Mời khách đã mua vào nhóm Zalo. Không đổi trang web, dịch vụ đơn hàng hay file cấu hình.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
[ "$(id -u)" = 0 ] || { echo "Cần chạy bằng sudo"; exit 1; }
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || { echo "Gói bị lỗi, dừng lại"; exit 1; }
# File cấu hình chỉ root đọc được: mở sẵn ở đây (số 3) rồi đưa cho công cụ, không đổi quyền của file
exec 3< /etc/pgah-shop.env
# Chạy bằng tài khoản của shop, không phải root, để không đổi chủ của file dữ liệu
exec runuser -u pgah-shop -- env PYTHONDONTWRITEBYTECODE=1 PYTHONIOENCODING=utf-8 /usr/bin/python3 "$HERE/moi_nhom_zalo.py" \
  --env 3 --link "$(cat "$HERE/link.txt")" --qr "$HERE/nhom-zalo.png"
