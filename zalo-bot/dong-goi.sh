#!/bin/bash
# Tạo thư mục cài đặt pgah-zalo1 cạnh $1 (mặc định /tmp). Cùng mã nguồn thì luôn ra cùng SHA256SUMS.
set -euo pipefail
cd "$(dirname "$0")"
OUT="${1:-/tmp}/pgah-zalo1"
[ ! -e "$OUT" ] || { echo "$OUT đã có, xóa hoặc đổi chỗ trước"; exit 1; }
mkdir -p "$OUT/app"
cp pgah_zalo.py zalo_admin.py zalo_ai.py zalo_car.py zalo_trial.py nhap-zalo.py kien-thuc.md cau-hoi-mau.json xe-ho-tro.json requirements.txt "$OUT/app/"
cp test_zalo.py update.sh pgah-zalo.service nginx-location.conf "$OUT/"
cd "$OUT"
SUM="sha256sum"; command -v sha256sum >/dev/null || SUM="shasum -a 256"
find . -type f ! -name SHA256SUMS | LC_ALL=C sort | while read -r f; do $SUM "$f"; done > SHA256SUMS
$SUM SHA256SUMS
