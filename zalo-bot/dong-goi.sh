#!/bin/bash
# dong-goi.sh [nơi đặt] [cai|cap-nhat] [tên]: tạo gói cài mới hoặc gói cập nhật. Cùng mã nguồn thì luôn ra cùng SHA256SUMS.
set -euo pipefail
cd "$(dirname "$0")"
KIND="${2:-cai}"; OUT="${1:-/tmp}/${3:-pgah-zalo-$KIND}"
[ ! -e "$OUT" ] || { echo "$OUT đã có, xóa hoặc đổi chỗ trước"; exit 1; }
mkdir -p "$OUT/app"
cp pgah_zalo.py zalo_admin.py zalo_ai.py zalo_car.py zalo_gemini.py zalo_trial.py zalo_web.py pgah_ui.py pgah_icons.py nhap-zalo.py kien-thuc.md cau-hoi-mau.json xe-ho-tro.json "$OUT/app/"
cp test_zalo.py "$OUT/"
if [ "$KIND" = cap-nhat ]; then cp cap-nhat.sh "$OUT/update.sh"; else cp update.sh pgah-zalo.service nginx-location.conf "$OUT/"; fi
cd "$OUT"
SUM="sha256sum"; command -v sha256sum >/dev/null || SUM="shasum -a 256"
find . -type f ! -name SHA256SUMS | LC_ALL=C sort | while read -r f; do $SUM "$f"; done > SHA256SUMS
$SUM SHA256SUMS
