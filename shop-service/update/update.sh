#!/bin/bash
# PG Auto Health: duyệt đơn TikTok qua Telegram, tự đặt hãng, tự ghi đơn và in nhãn.
# Cần bản 34. Chỉ đổi dịch vụ đơn hàng,
# không đổi trang web, đơn cũ hay file cấu hình. Tự quay lại nếu lỗi.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SVC=/opt/pgah-shop; DB=/var/lib/pgah-shop/orders.db
BK="$SVC/backups/20261228-duyet-tiktok"
stop() { echo "$1"; exit 1; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ "$(id -u)" = 0 ] || stop "Cần chạy bằng sudo"
[ ! -e "$BK" ] || stop "Bản này đã cài rồi, dừng lại"
live="$(for f in admin bank channels email ghtk home icons kol login mail manual pages paste review sales shop telegram tiktok ttorder ui users wards; do if [ -e $SVC/pgah_$f.py ]; then sum $SVC/pgah_$f.py; else echo -; fi; done | tr '\n' ' ')"
case "$live" in
  "42fd871133e2749021d156f97168d5a0929edf3ee0767c206ebc47328c83cd43 e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 35776e6b4383c42a77e5e80e1017ccfd5e469321a103110a5878c2d4fc29b4df c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 1fa2eb7412ff929d129da074f3781c83184f835b57e94f3f6456718f48ca43a3 82243082e71aa42412d528fb58b1bf47c566a8ebec860092fdf036df62c55cb3 07ae2efc88bd9b9bec14094d7092fbb6b2bf6e1d42ce4aac1bdad0fbd2c926bc 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 33eff3076de492a7deaa2ff9eeee8d124cc7de4833f948189249d450338eef29 a4bc21e17a81c9892505bdfebae5959099f8876c8d696efa070c7f748183cf65 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 ab7cb5dd2cc2e5855b929e866a2a47b8bf6b64fb9961ae3d948b05afa169a7f1 824536f39d9e231a6b573748b6b1e932e74f54af42bffb8a693b5a3d46e9a050 5c8b89bb70a10da76a9e658ca66295eb579b825b941b1dbbf11071f2a9f605b8 cb151ede61862acea95e44a94c27c92ddbc00818ec2cc3789b527c3b98301751 cdf684175b9e71bb12171b31f9da26ff79ffd692bf7614bb0516db78886a97b7 049d803c894295dd20e03b1e64c885c5bdccd66508afb1445e2e521f4dafa9a5 0dbb37d6b40d974c3fc4c067b7855cde9c54cbb96678d012a7ff963ba1c1a2ec 2c6ff828b02d4935edfc8799ee1a78ad291490eef9b3c38e713e0c33d22f1438 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 2fb6db48ff6cd9fe3a10210e87daccd202a7e421726cd06f50fc67cbd1ce9997 ") ;;   # bản 34
  *) stop "Dịch vụ trên server khác bản đã thử, dừng lại, chưa đổi gì" ;;
esac
[ -e $SVC/pgah_home.py ] || [ ! -e $SVC/fonts ] || stop "Đã có thư mục fonts lạ trên server, dừng lại"
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || stop "Gói bị lỗi"
# Thử bản mới trên một bản sao dữ liệu thật trước khi đổi (không gọi GHTK, không gửi Telegram, không gửi mail)
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp $SVC/pgah_*.py "$T/"; cp "$HERE"/service/*.py "$T/"; cp -r "$HERE/service/fonts" "$T/"
copy() { /usr/bin/python3 -c 'import sqlite3,sys
with sqlite3.connect(sys.argv[2]) as dst: sqlite3.connect(sys.argv[1]).backup(dst)' "$1" "$2"; }
copy "$DB" "$T/try.db"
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
code, msg = app.tiktok_order(dict(ref='1' * 18, carrier='J&T Express', carrier_code='TEST12345', name='', province='Hải Phòng', qty='1', amount='349.000', income='238.522'))
assert code, msg
assert app.sellable() == n - 1 and not app.ship_create(code)[0] and 'Mở đơn trên TikTok' in app.admin_orders_page({'open': code})
app.admin_home_page(); app.set_fulfilment(code, 'done'); assert 'Phí TikTok' in app.admin_sales_page({'range': 'today'})
# Duyệt đơn TikTok, chỉ trong bản sao: chưa nối TikTok nên không đặt hãng thật được
ref = '2' * 18
app.tiktok_seen([{'id': ref, 'status': 'AWAITING_SHIPMENT', 'shipping_type': 'TIKTOK', 'line_items': [{'id': '1', 'sku_id': 'x'}], 'payment': {'total_amount': '349000'}}])
assert 'Đơn TikTok mới, chờ duyệt' in app.admin_home_page()
assert app.tiktok_approve(ref)[0] and not app.tiktok_approve(ref)[0]
app.ship_once(); assert app.ship_row(ref)['state'] == 'approved' and app.tiktok_code(ref) is None
assert 'Chưa nối máy in' in app.admin_printer_page({}) and not app.printer_ok('Bearer x') and app.print_next() is None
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
rollback() {
  trap - ERR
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
for p in admin admin/search admin/settings admin/new admin/new/tiktok admin/channels admin/printer admin/users admin/kol admin/sales admin/bank admin/telegram; do [ "$(code http://127.0.0.1:8790/api/shop/$p)" = 303 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/login)" = 200 ]
for f in $SVC/fonts/*.woff2; do [ "$(code http://127.0.0.1:8790/api/shop/admin/font/$(basename $f))" = 200 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/session)" = 401 ]
[ "$(code http://127.0.0.1:8790/api/shop/print/next)" = 401 ]
[ "$(code -X POST -d 'password=x' http://127.0.0.1:8790/api/shop/admin/login)" = 403 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/orders)" = 422 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/sepay/webhook)" = 401 ]
after="$(count $DB)"; [ "$before" = "$after" ]

for u in /vi/ /vi/thanh-toan/ /assets/img/pg-auto-health-favicon-v5.png /api/shop/product /api/shop/admin/login /api/roads/; do
  c="$(code --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$u")"; echo "$c $u"; [ "$c" = 200 ]
done
trap - ERR
echo "Đơn trước/sau: $before / $after"
echo "UPDATE OK: 20261228-duyet-tiktok"
