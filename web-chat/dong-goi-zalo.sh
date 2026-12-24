#!/bin/bash
# dong-goi-zalo.sh [nơi đặt]: gói pgah-tuvan2. TRUOC-web và TRUOC-bot là mã băm các tệp đang chạy trước khi cài.
set -euo pipefail
cd "$(dirname "$0")"; OUT="${1:-/tmp}/pgah-tuvan2"
[ ! -e "$OUT" ] || { echo "$OUT đã có, xóa hoặc đổi chỗ trước"; exit 1; }
SUM="sha256sum"; command -v sha256sum >/dev/null || SUM="shasum -a 256"
T="$(mktemp -d)"; ../zalo-bot/dong-goi.sh "$T" cap-nhat goi >/dev/null
mkdir -p "$OUT/assets"; cp -R "$T/goi/app" "$T/goi/test_zalo.py" "$OUT/"; rm -rf "$T"; cp assets/* "$OUT/assets/"; cp TRUOC-web TRUOC-bot "$OUT/"; cp update-zalo.sh "$OUT/update.sh"
cd "$OUT"; find . -type f ! -name SHA256SUMS | LC_ALL=C sort | while read -r f; do $SUM "$f"; done > SHA256SUMS
$SUM SHA256SUMS
