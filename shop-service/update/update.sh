#!/bin/bash
# PG Auto Health: trang quản trị gọn và đủ chi tiết hơn, thống kê theo kênh thanh toán, ô địa chỉ hiểu tên xã cũ và mới
# trong trang quản trị và ở trang đặt hàng. Cần bản 35, 36 hoặc 37 (gói này gồm sẵn bản 36 và 37).
# Không đổi đơn cũ hay file cấu hình. Tự quay lại nếu lỗi.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SVC=/opt/pgah-shop; DB=/var/lib/pgah-shop/orders.db; ROOT=/var/www/pgautohealth
NEWREL="$ROOT/releases/20261228-o-dia-chi"
BK="$SVC/backups/20261228-o-dia-chi"
stop() { echo "$1"; exit 1; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ "$(id -u)" = 0 ] || stop "Cần chạy bằng sudo"
[ ! -e "$BK" ] || stop "Bản này đã cài rồi, dừng lại"
live="$(for f in admin bank channels email ghtk home icons kol login mail manual pages paste print review sales shop telegram tiktok ttorder ttship ui users wards; do if [ -e $SVC/pgah_$f.py ]; then sum $SVC/pgah_$f.py; else echo -; fi; done | tr '\n' ' ')"
case "$live" in
  "6e9964f8ee0d8f02cd1a995b7890e972c93019137cd31bd7a82935733ba4c5e0 e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 32ceefef7093f39127a9df8b0aa76b06f7ec35fd9b0de9e014035b24289b7291 c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 1fa2eb7412ff929d129da074f3781c83184f835b57e94f3f6456718f48ca43a3 a384bef09fdfd0f701b5160c03fdf6c6a52d9e99881e547b48019f809c8cbf10 07ae2efc88bd9b9bec14094d7092fbb6b2bf6e1d42ce4aac1bdad0fbd2c926bc 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 33eff3076de492a7deaa2ff9eeee8d124cc7de4833f948189249d450338eef29 a4bc21e17a81c9892505bdfebae5959099f8876c8d696efa070c7f748183cf65 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 ab7cb5dd2cc2e5855b929e866a2a47b8bf6b64fb9961ae3d948b05afa169a7f1 bc72805dbc69f1657557cb78260e83e1c1b9fd368101f1593ea3aec69e0e0a4e f2d27cf0a20a53df5779c71cdd8344ce72b88843bae1b3037517aa9b4f89028f e1d10696a80c2cedaf8bdcd3d68e4d6ba5b62cfde6cf387fb7105a678d0cef38 cd4cb18b805ae6e2296d3379030b3b24690afe88f93918b2a6c7296db2c37a6b cdf684175b9e71bb12171b31f9da26ff79ffd692bf7614bb0516db78886a97b7 8e55119bab5d164392d275ce9c5ab595596ac115fde22e674a9adc019286868a 7f885338310a782faaff2588cb876c8d9277449b88dcead0f96f459ed17f67f1 ff04b59fad642526a790bf7bff436183b052e04429621398a861361aa00d419d 2c6ff828b02d4935edfc8799ee1a78ad291490eef9b3c38e713e0c33d22f1438 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 2fb6db48ff6cd9fe3a10210e87daccd202a7e421726cd06f50fc67cbd1ce9997 ") ;;   # bản 35
  "6e9964f8ee0d8f02cd1a995b7890e972c93019137cd31bd7a82935733ba4c5e0 e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 32ceefef7093f39127a9df8b0aa76b06f7ec35fd9b0de9e014035b24289b7291 c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 1fa2eb7412ff929d129da074f3781c83184f835b57e94f3f6456718f48ca43a3 a384bef09fdfd0f701b5160c03fdf6c6a52d9e99881e547b48019f809c8cbf10 07ae2efc88bd9b9bec14094d7092fbb6b2bf6e1d42ce4aac1bdad0fbd2c926bc 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 33eff3076de492a7deaa2ff9eeee8d124cc7de4833f948189249d450338eef29 a4bc21e17a81c9892505bdfebae5959099f8876c8d696efa070c7f748183cf65 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 ab7cb5dd2cc2e5855b929e866a2a47b8bf6b64fb9961ae3d948b05afa169a7f1 adefbe760aad8465d38208bbe31f7aeeeec8c3d74dc23c0a439fd63526bb861c b8669c9c956d5171c8db3a7de70c6b53ef1a766f030ad18cc8e1bf4c1f40697a e1d10696a80c2cedaf8bdcd3d68e4d6ba5b62cfde6cf387fb7105a678d0cef38 cd4cb18b805ae6e2296d3379030b3b24690afe88f93918b2a6c7296db2c37a6b cdf684175b9e71bb12171b31f9da26ff79ffd692bf7614bb0516db78886a97b7 8e55119bab5d164392d275ce9c5ab595596ac115fde22e674a9adc019286868a 7f885338310a782faaff2588cb876c8d9277449b88dcead0f96f459ed17f67f1 ff04b59fad642526a790bf7bff436183b052e04429621398a861361aa00d419d 2c6ff828b02d4935edfc8799ee1a78ad291490eef9b3c38e713e0c33d22f1438 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 2fb6db48ff6cd9fe3a10210e87daccd202a7e421726cd06f50fc67cbd1ce9997 ") ;;   # bản 36
  "5f943c5ee98a0aac357afe23ce6c68dc32505909daf8ff3bec4fcc76b1f7593f e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 5670585d1133b434f631a637a92c4fcdde18dde30af1dd860525d2eecf9fbfdc c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 1fa2eb7412ff929d129da074f3781c83184f835b57e94f3f6456718f48ca43a3 5ff8129696f2cfeba4ee241598456f5b00775e7c8f54f968a03f109e9cdbbdc6 07ae2efc88bd9b9bec14094d7092fbb6b2bf6e1d42ce4aac1bdad0fbd2c926bc 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 1decca0b523739ce46b923e27247c4262620eed0149f91605780915ae216f397 a4bc21e17a81c9892505bdfebae5959099f8876c8d696efa070c7f748183cf65 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 ab7cb5dd2cc2e5855b929e866a2a47b8bf6b64fb9961ae3d948b05afa169a7f1 adefbe760aad8465d38208bbe31f7aeeeec8c3d74dc23c0a439fd63526bb861c 4ca866d629537121fd99362b474b4c4faf698a57d3a114c12e7f9a9fb1d975a7 c1cbbd74d5d8152b35ce1fb1b9a13ec5fc6f8a5aebf7bd2a0dd6dae8e0115907 9982056c4adb25538e522fea83cdd405f4feef73cf7830ddfe1d6dd5a9442267 7848f3b6b3920de83e314530f7e1cba0c9c52a975d6b173c87663838029525fc 8e55119bab5d164392d275ce9c5ab595596ac115fde22e674a9adc019286868a 8d9dd76e14f8b621ef0113a4fa63f6ae6ed03772b1333ed5a44e68970d2fbe46 4efdb6ec25b647a229c10bd726b97952f694e0efe864ccfb25c328a5cd324f7a 90b4c724cde3c3c4667d05b3ee6e38a34aaf61004c936e33dc64571a02803610 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 2fb6db48ff6cd9fe3a10210e87daccd202a7e421726cd06f50fc67cbd1ce9997 ") ;;   # bản 37
  *) stop "Dịch vụ trên server khác bản đã thử, dừng lại, chưa đổi gì" ;;
esac
[ ! -e $SVC/pgah_address.py ] || stop "Đã có pgah_address.py lạ trên server, dừng lại"
[ -e $SVC/pgah_home.py ] || [ ! -e $SVC/fonts ] || stop "Đã có thư mục fonts lạ trên server, dừng lại"
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || stop "Gói bị lỗi"
CUR="$(readlink -f $ROOT/current)"
case "$CUR" in "$ROOT"/releases/*) ;; *) stop "Không nhận ra bản web đang chạy: $CUR";; esac
[ ! -e "$NEWREL" ] || stop "$NEWREL đã tồn tại, dừng lại"
# Thử bản mới trên một bản sao dữ liệu thật trước khi đổi (không gọi GHTK, không gửi Telegram, không gửi mail)
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp $SVC/pgah_*.py "$T/"; cp "$HERE"/service/*.py "$T/"; cp -r "$HERE/service/fonts" "$T/"
copy() { /usr/bin/python3 -c 'import sqlite3,sys
with sqlite3.connect(sys.argv[2]) as dst: sqlite3.connect(sys.argv[1]).backup(dst)' "$1" "$2"; }
copy "$DB" "$T/try.db"
mkdir "$T/web"; (cd "$CUR" && cp --parents assets/commerce.js assets/commerce.css vi/thanh-toan/index.html "$T/web/")
/usr/bin/python3 -I "$HERE/dia_chi_web.py" "$T/web" >/dev/null || stop "Trang đặt hàng trên server khác bản đã thử, dừng lại, chưa đổi gì"
env -u TIKTOK_APP_KEY -u GHTK_TOKEN -u TELEGRAM_BOT_TOKEN -u SMTP_HOST ADMIN_PASSWORD=thu SHIPPING_FEE_VND=0 DB_PATH="$T/try.db" PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 - "$T" <<'PY'
import sys; sys.path.insert(0, sys.argv[1])
import pgah_shop as s
app = s.App(s.Config())
with app.store.connect() as db: rows = db.execute('SELECT * FROM orders').fetchall()
for r in rows:
    assert r['code'] in app.admin_orders_page({'open': r['code']})
for tab in ('ship', 'label', 'moving', 'trouble', 'unpaid', 'done', 'closed', 'dropped'): app.admin_orders_page({'tab': tab})
for page in (app.admin_kol_page({'tab': 'active'}), app.admin_sales_page({'range': 'month'}), app.admin_sales_page({'range': 'year'}), app.admin_bank_page(''), app.admin_telegram_page('')):
    assert 'class="side"' in page
with app.store.connect() as db: ids = [k['id'] for k in db.execute('SELECT id FROM kols')]
for i in ids: app.admin_kol_page({'open': str(i)})
assert 'class="side"' in app.admin_users_page({})
# Trang mới: việc hôm nay, tìm kiếm, kết nối, dán tin
app.tasks(app.work())
# Tính lãi, chỉ trong bản sao
for q in ({}, {'range': 'today'}, {'range': 'month'}, {'range': 'last'}, {'range': 'year'}): app.admin_sales_page(q)
app.sales_cost_action({'cost': '100000', 'since': '2026-01-01'}); assert app.unit_costs()
assert '<span>Lãi</span>' in app.admin_sales_page({'range': 'year'}) and app.sales_xlsx({'range': 'year'})[1][:2] == b'PK'
for page in (app.admin_home_page(), app.admin_links_page(), app.admin_search('')): assert 'class="side"' in page
if rows: assert rows[0]['code'] in app.admin_search(rows[0]['code'], True)
import pgah_paste, pgah_ui
assert pgah_paste.parse('Khách Mẫu, 0912345678, 12 Lê Lợi, phường Hải Châu, Đà Nẵng, 2 bộ')['ward'] == 'Phường Hải Châu'
assert pgah_ui.font_file('vi-400.woff2')[:4] == b'wOF2' 
# Địa chỉ: tên xã cũ, tên bị chia, đơn thật đang chờ gửi
import pgah_address
assert pgah_address.search('tam xuan 2')[0].ward == 'Xã Tam Xuân' and pgah_address.search('q3 p5')[0].ward == 'Phường Bàn Cờ'
assert len(pgah_address.resolve('Phường Bùi Hữu Nghĩa', 'Cần Thơ')) == 2
assert 'Thanh toán qua đâu' in app.admin_home_page()
for way in ('bank', 'momo', 'cod', 'tiktok', 'shopee'): assert 'class="side"' in app.admin_orders_page({'pay': way})
waiting = [r for r in rows if r['status'] in ('paid', 'cod') and s.pgah_admin.bucket(r) == 'ship']
print(f'Đơn cần gửi: {len(waiting)}, trong đó cần chọn lại địa chỉ: {sum(app.address_review(r)['locked'] for r in waiting)}')
# Một đơn COD thử, chỉ trong bản sao: chưa giao thì chưa tính tiền, giao rồi mới tính
page = app.admin_manual_page(); assert 'name="pay"' in page
import re
code, msg = app.manual_order(dict(code=re.search(r'name="code" value="(PG[0-9]{8})"', page)[1], name='Thử COD', phone='0912345678', address='12 Lê Lợi',
                                  ward='Phường Hải Châu', province='Đà Nẵng', qty='1', pay='cod'))
assert code, msg
r = app.order_row(code); assert (r['status'], r['method'], r['paid_at']) == ('cod', 'cod', None)
assert code in app.admin_orders_page({'open': code})
app.set_fulfilment(code, 'done'); assert app.order_row(code)['status'] == 'paid'
# Tồn kho chung, chỉ trong bản sao
with app.store.connect() as db: db.execute("DELETE FROM settings WHERE key='stock'")
assert app.product()['open'] == app.cfg.accepting and app.sellable() is None
assert 'Chưa đếm tồn kho' in app.admin_channels_page()
app.stock_set(3); assert app.sellable() == 3
app.set_fulfilment(code, 'cancelled'); assert app.sellable() == 4
# Một đơn TikTok thử, chỉ trong bản sao: trừ tồn kho, không gửi GHTK được
n = app.sellable()
code, msg = app.market_order(dict(ref='1' * 18, carrier='J&T Express', carrier_code='TEST12345', name='', province='Hải Phòng', qty='1', amount='349.000', income='238.522'))
assert code, msg
assert app.sellable() == n - 1 and not app.ship_create(code)[0] and 'Mở đơn trên TikTok' in app.admin_orders_page({'open': code})
app.admin_home_page(); app.set_fulfilment(code, 'done'); assert 'Phí TikTok' in app.admin_sales_page({'range': 'today'})
# Một đơn Shopee thử, chỉ trong bản sao
n = app.sellable()
code, msg = app.market_order(dict(ref='991231TEST1234', carrier='SPX Express', carrier_code='', name='', province='', qty='1', amount='349.000', income=''), 'shopee')
assert code, msg
assert app.sellable() == n - 1 and not app.ship_create(code)[0] and 'Mã đơn Shopee' in app.admin_orders_page({'open': code}) and 'Lưu đơn Shopee' in app.admin_market_page('shopee')
app.admin_market_action('income', {'code': code, 'income': '300.000'}); app.set_fulfilment(code, 'done'); assert 'Phí Shopee' in app.admin_sales_page({'range': 'today'})
# Duyệt đơn TikTok, chỉ trong bản sao: chưa nối TikTok nên không đặt hãng thật được
ref = '2' * 18
app.tiktok_seen([{'id': ref, 'status': 'AWAITING_SHIPMENT', 'shipping_type': 'TIKTOK', 'line_items': [{'id': '1', 'sku_id': 'x'}], 'payment': {'total_amount': '349000'}}])
assert 'Đơn TikTok mới, chờ duyệt' in app.admin_home_page()
assert app.tiktok_approve(ref)[0] and not app.tiktok_approve(ref)[0]
app.ship_once(); assert app.ship_row(ref)['state'] == 'approved' and app.tiktok_code(ref) is None
app.admin_printer_action('allow', {'pair': 'a' * 64, 'name': 'Thử'}); assert 'Gửi đơn thử' in app.admin_printer_page({}) and 'Chưa nối Telegram' in app.admin_printer_action('trial', {})
assert not app.trial_tap('00000000')[0]
app.admin_printer_action('off', {}); assert 'Chưa nối máy in' in app.admin_printer_page({}) and not app.printer_ok('Bearer x') and app.print_next() is None
page = app.login_view({}, '')
assert 'name="password"' in page
c = app._open_session(False, 'thu').split(';')[0]
assert app.admin_ok(c) and not app.admin_ok(c + 'x')
app.logout(c); assert not app.admin_ok(c)
print('Thử trên bản sao: đạt,', len(rows), 'đơn')
PY

product() { curl -fs http://127.0.0.1:8790/api/shop/product; }
offer="$(product)"
mkdir -p -m 700 "$BK"
cp -a $SVC/pgah_*.py $SVC/nhap-telegram.py "$BK/"
[ ! -e $SVC/nhap-tiktok.py ] || cp -a $SVC/nhap-tiktok.py "$BK/"
[ ! -e $SVC/fonts ] || cp -a $SVC/fonts "$BK/"
swap() { ln -sfn "$1" "$ROOT/.current-new" && mv -T "$ROOT/.current-new" "$ROOT/current"; }
rollback() {
  trap - ERR; swap "$CUR"; rm -rf "$NEWREL"
  for f in $SVC/pgah_*.py; do [ -e "$BK/$(basename "$f")" ] || rm -f "$f"; done
  cp -a "$BK"/pgah_*.py "$BK/nhap-telegram.py" $SVC/; rm -rf $SVC/nhap-tiktok.py $SVC/fonts; [ ! -e "$BK/nhap-tiktok.py" ] || cp -a "$BK/nhap-tiktok.py" $SVC/; [ ! -e "$BK/fonts" ] || cp -a "$BK/fonts" $SVC/; systemctl restart pgah-shop || true
  mv "$BK" "$BK-loi-$(date +%s)"; echo "CÓ LỖI, đã quay lại bản cũ"; exit 1; }
trap rollback ERR
systemctl stop pgah-shop
count() { /usr/bin/python3 -c 'import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);print(c.execute("SELECT COUNT(*),COALESCE(SUM(amount),0) FROM orders").fetchone())' "$1"; }
copy "$DB" "$BK/orders.db"
chmod 600 "$BK/orders.db"; before="$(count "$BK/orders.db")"
for f in "$HERE"/service/pgah_*.py; do install -m 644 -o root -g root "$f" "$SVC/$(basename "$f")"; done
install -m 755 -o root -g root "$HERE/service/nhap-tiktok.py" $SVC/nhap-tiktok.py
install -d -m 755 -o root -g root $SVC/fonts
for f in "$HERE"/service/fonts/*; do install -m 644 -o root -g root "$f" "$SVC/fonts/$(basename "$f")"; done
systemctl start pgah-shop
ok=0
for i in $(seq 1 30); do
  if [ "$(product 2>/dev/null || true)" = "$offer" ]; then ok=1; break; fi
  sleep 0.3
done
[ $ok = 1 ]
code() { curl -s -o /dev/null -w '%{http_code}' "$@" || true; }
for p in admin admin/search admin/settings admin/new admin/new/tiktok admin/new/shopee admin/channels admin/printer admin/users admin/kol admin/sales admin/bank admin/telegram; do [ "$(code http://127.0.0.1:8790/api/shop/$p)" = 303 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/login)" = 200 ]
for f in $SVC/fonts/*.woff2; do [ "$(code http://127.0.0.1:8790/api/shop/admin/font/$(basename $f))" = 200 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/session)" = 401 ]
[ "$(code http://127.0.0.1:8790/api/shop/print/next)" = 401 ]
[ "$(code -X POST -d 'password=x' http://127.0.0.1:8790/api/shop/admin/login)" = 403 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/orders)" = 422 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/sepay/webhook)" = 401 ]
after="$(count $DB)"; [ "$before" = "$after" ]

# Trang web: bản mới là bản đang chạy, chỉ sửa ô địa chỉ của trang đặt hàng
[ "$(curl -fs 'http://127.0.0.1:8790/api/shop/wards?q=tam%20xuan%202' | /usr/bin/python3 -c 'import json,sys;print(json.load(sys.stdin)[0]["ward"])')" = "Xã Tam Xuân" ]
cp -a "$CUR" "$NEWREL"
/usr/bin/python3 -I "$HERE/dia_chi_web.py" "$NEWREL"
swap "$NEWREL"

for u in /vi/ /vi/mua/ /vi/gio-hang/ /vi/thanh-toan/ '/api/shop/wards?q=ben%20luc' /assets/commerce.js /assets/commerce.css /en/ /assets/img/pg-auto-health-favicon-v5.png /api/shop/product /api/shop/admin/login /api/roads/; do
  c="$(code --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$u")"; echo "$c $u"; [ "$c" = 200 ]
done
page="$(curl -fs --resolve pgautohealth.com:443:127.0.0.1 https://pgautohealth.com/vi/thanh-toan/)"; case "$page" in *commerce.js?v=20261228*) ;; *) false;; esac
trap - ERR
echo "Đơn trước/sau: $before / $after"
echo "UPDATE OK: 20261228-o-dia-chi"
