#!/bin/bash
# PG Auto Health: trang Báo lỗi từ app và tin Telegram khi có báo lỗi mới. Gồm luôn gói 39 (Doanh thu và lãi).
# Cần bản 38 hoặc 39, và máy chủ app đã có bản nhận báo lỗi. Không đổi trang web, đơn cũ hay file cấu hình. Tự quay lại nếu lỗi.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
SVC=/opt/pgah-shop; DB=/var/lib/pgah-shop/orders.db
BK="$SVC/backups/20261229-bao-loi"
stop() { echo "$1"; exit 1; }
sum() { sha256sum "$1" | cut -d' ' -f1; }
[ "$(id -u)" = 0 ] || stop "Cần chạy bằng sudo"
[ ! -e "$BK" ] || stop "Bản này đã cài rồi, dừng lại"
live="$(for f in address admin bank channels email ghtk home icons kol login mail manual pages paste print review sales shop telegram tiktok ttorder ttship ui users wards appsales money errors; do if [ -e $SVC/pgah_$f.py ]; then sum $SVC/pgah_$f.py; else echo -; fi; done | tr '\n' ' ')"
case "$live" in
  "5f5c1beaea847ed81b4c356b3d3baac94e34dfe015535f9e9930238da8257693 456ac31265133d3efbb38a319e6e3518bc8a7ebac83ca8675eada3ddf32ace4c e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 5670585d1133b434f631a637a92c4fcdde18dde30af1dd860525d2eecf9fbfdc c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 9d6b1abc571d9116d8bfb62f12d9a8e755ba7a1534257a1ace1fb829087bb738 d2d50d1509c45817246005fa3e541ca1a1e46a069ebd44783c7abafcfe5cd07c 9806a47eb6f04ff4a1e898cd499fd0276b45e26afa21197f4d5576fc08000972 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 1decca0b523739ce46b923e27247c4262620eed0149f91605780915ae216f397 508277a5b1360b57ed4bc976a4c6b03d13f3e21064106829031c6598414422ee 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 1eee707f4f0ca68fc0ea2ba9ad2eb9f0db654c2138caf9a7715b6fa84b77e345 adefbe760aad8465d38208bbe31f7aeeeec8c3d74dc23c0a439fd63526bb861c 951316c05f9792c2dc3d96a1e589b0a324e68f2ee6bcdafbedbb9dd03b682b73 e97dbabd35984823e915a06031b5de5999ee291923b549e7e4f6581d594986d1 5ec8208e90f8af5485b2f995be3bd14c014ee455b474a4618ae4f84e712e9292 7848f3b6b3920de83e314530f7e1cba0c9c52a975d6b173c87663838029525fc 8e55119bab5d164392d275ce9c5ab595596ac115fde22e674a9adc019286868a a7987a6bf57d3a2417f6ebfc1a02fc53231c3abaa11baabdb34228460b1de180 a38915d68d169514dafebb0b5d6a59e9f45dac35bafe0ea3765215c5856e5840 6f7e1bf47203bc9c6a4a9ba8cf23b5a351c7e1220c3dfadc8e16c7c17a8865f8 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 7708837c96d68071070e34b2ef6ba5937b45cf6ad506a2ab868e319a68300d4a 53ea5bcacfa4039db73e81d24ef9c44741d2bbdeccf0e70d5a61250b5af71c57 4c897a1527bee408f028698150f985b1602b8c886a2f99232043088f53e3f6f6 - ") ;;   # bản 39
  "5f5c1beaea847ed81b4c356b3d3baac94e34dfe015535f9e9930238da8257693 456ac31265133d3efbb38a319e6e3518bc8a7ebac83ca8675eada3ddf32ace4c e532e985965cec0ea2982a9f85617fb5751a070426a4231d5180a131708df26e 5670585d1133b434f631a637a92c4fcdde18dde30af1dd860525d2eecf9fbfdc c0a6471d4558a45b961cb5dc9a05ce904857ffdd30ca7140286e658cc711384d 9d6b1abc571d9116d8bfb62f12d9a8e755ba7a1534257a1ace1fb829087bb738 cabe116dd65b65dc0d23e73adb78f2271ee01d10671c0ddebece7976ebe052a8 9806a47eb6f04ff4a1e898cd499fd0276b45e26afa21197f4d5576fc08000972 8fe0b287a3076c9e42c147bec38e009c8f95544ea1da8b311699541e74fbd132 bdd6e9892d3a03f44351ebaca0b0c7d1accc72a5f2c2bd1cd53b0983ac73880f 1decca0b523739ce46b923e27247c4262620eed0149f91605780915ae216f397 508277a5b1360b57ed4bc976a4c6b03d13f3e21064106829031c6598414422ee 195c1ef1c5794bc33d838c500bb46a7005ea6f56bafeed1710a15ec01d39b5a2 1eee707f4f0ca68fc0ea2ba9ad2eb9f0db654c2138caf9a7715b6fa84b77e345 adefbe760aad8465d38208bbe31f7aeeeec8c3d74dc23c0a439fd63526bb861c 951316c05f9792c2dc3d96a1e589b0a324e68f2ee6bcdafbedbb9dd03b682b73 c1cbbd74d5d8152b35ce1fb1b9a13ec5fc6f8a5aebf7bd2a0dd6dae8e0115907 2536541e3d3dbba9b1e23a8531644b2f499d01888dc56a2b97f180a6fe119efa 7848f3b6b3920de83e314530f7e1cba0c9c52a975d6b173c87663838029525fc 8e55119bab5d164392d275ce9c5ab595596ac115fde22e674a9adc019286868a a7987a6bf57d3a2417f6ebfc1a02fc53231c3abaa11baabdb34228460b1de180 a38915d68d169514dafebb0b5d6a59e9f45dac35bafe0ea3765215c5856e5840 40d80436d2608f831622d323858068bd3abb5c3995d9b5a1606878ad7e1ba4d2 67699de9c817d81d4312dd5b81157701d45784ff9f720e99c38b5c8d9f10cd4f 7708837c96d68071070e34b2ef6ba5937b45cf6ad506a2ab868e319a68300d4a - - - ") ;;   # bản 38, gói này gồm luôn bản 39
  *) stop "Dịch vụ trên server khác bản đã thử, dừng lại, chưa đổi gì" ;;
esac
command -v openssl >/dev/null || stop "Máy chủ thiếu openssl, dừng lại"
(cd "$HERE" && sha256sum -c --quiet SHA256SUMS) || stop "Gói bị lỗi"
# Thử bản mới trên một bản sao dữ liệu thật trước khi đổi (không gọi GHTK, không gửi Telegram, không gửi mail)
T="$(mktemp -d)"; trap 'rm -rf "$T"' EXIT
cp $SVC/pgah_*.py "$T/"; cp "$HERE"/service/*.py "$T/"; cp -r "$HERE/service/fonts" "$T/"
copy() { /usr/bin/python3 -c 'import sqlite3,sys
with sqlite3.connect(sys.argv[2]) as dst: sqlite3.connect(sys.argv[1]).backup(dst)' "$1" "$2"; }
copy "$DB" "$T/try.db"
env -u PLAY_SALES_KEY -u APPLE_SALES_KEY -u TIKTOK_APP_KEY -u GHTK_TOKEN -u TELEGRAM_BOT_TOKEN -u SMTP_HOST ADMIN_PASSWORD=thu SHIPPING_FEE_VND=0 DB_PATH="$T/try.db" PYTHONDONTWRITEBYTECODE=1 /usr/bin/python3 - "$T" <<'PY'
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
# Báo lỗi từ app: chưa nối máy chủ app trong bản sao nên chỉ báo chưa nối
assert 'class="side"' in app.admin_errors_page({}) and 'Báo lỗi từ app' in app.admin_home_page()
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
# Doanh thu và lãi, chỉ trong bản sao
import datetime
today = datetime.datetime.now(s.VN).date().isoformat()
def tab(t, **q):
    page = app.admin_money_page({'t': t, **q}); assert 'class="side"' in page; return page
for q in ({'range': 'today'}, {'range': 'month'}, {'range': 'year'}, {'from': '2026-12-01', 'to': '2026-12-20'}):
    for t in ('tong', 'shop', 'app', 'kho', 'chi'): tab(t, **q)
assert 'Chưa nối' in tab('app') and not app.app_sources()
app.stock_set(10); app.sales_cost_action({'cost': '221.000', 'since': '2026-01-01'})
print('Nhập thử:', app.money_action('lot', {'day': today, 'units': '10', 'price': '201.000', 'vat': '1000', 'supplier': 'Thử'})); assert app.sellable() == 20
assert '211.000đ' in tab('kho')
with app.store.connect() as db: lot = db.execute('SELECT MAX(id) FROM stock_lots').fetchone()[0]
app.money_action('lot-drop', {'id': str(lot)}); assert app.sellable() == 10 and '221.000đ' in tab('kho')
before = app.money_totals(*[datetime.date.fromisoformat(today)] * 2)['all']
app.money_action('spend', {'day': today, 'kind': 'ads', 'side': 'shop', 'amount': '50.000'}); app.money_action('income', {'day': today, 'kind': 'admob', 'amount': '70.000'})
assert app.money_totals(*[datetime.date.fromisoformat(today)] * 2)['all'] == before + 20000
assert 'Lãi từng đơn' in tab('shop', range='year') and app.sales_xlsx({'range': 'year'})[1][:2] == b'PK'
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
cp -a $SVC/nhap-tiktok.py $SVC/fonts "$BK/"
[ ! -e $SVC/nhap-app.py ] || cp -a $SVC/nhap-app.py "$BK/"
rollback() {
  trap - ERR
  for f in $SVC/pgah_*.py; do [ -e "$BK/$(basename "$f")" ] || rm -f "$f"; done
  rm -rf $SVC/nhap-app.py $SVC/fonts; cp -a "$BK"/pgah_*.py "$BK"/nhap-*.py "$BK/fonts" $SVC/; systemctl restart pgah-shop || true
  mv "$BK" "$BK-loi-$(date +%s)"; echo "CÓ LỖI, đã quay lại bản cũ"; exit 1; }
trap rollback ERR
systemctl stop pgah-shop
count() { /usr/bin/python3 -c 'import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);print(c.execute("SELECT COUNT(*),COALESCE(SUM(amount),0) FROM orders").fetchone())' "$1"; }
copy "$DB" "$BK/orders.db"
chmod 600 "$BK/orders.db"; before="$(count "$BK/orders.db")"
for f in "$HERE"/service/pgah_*.py; do install -m 644 -o root -g root "$f" "$SVC/$(basename "$f")"; done
for f in nhap-tiktok.py nhap-app.py; do install -m 755 -o root -g root "$HERE/service/$f" "$SVC/$f"; done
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
for p in admin admin/search admin/settings admin/new admin/new/tiktok admin/new/shopee admin/channels admin/printer admin/users admin/errors admin/kol admin/sales "admin/sales?t=app" admin/sales.xlsx admin/bank admin/telegram; do [ "$(code http://127.0.0.1:8790/api/shop/$p)" = 303 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/login)" = 200 ]
for f in $SVC/fonts/*.woff2; do [ "$(code http://127.0.0.1:8790/api/shop/admin/font/$(basename $f))" = 200 ]; done
[ "$(code http://127.0.0.1:8790/api/shop/admin/session)" = 401 ]
[ "$(code http://127.0.0.1:8790/api/shop/print/next)" = 401 ]
[ "$(code -X POST -d 'password=x' http://127.0.0.1:8790/api/shop/admin/login)" = 403 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/orders)" = 422 ]
[ "$(code -X POST -H 'Content-Type: application/json' -d '{}' http://127.0.0.1:8790/api/shop/sepay/webhook)" = 401 ]
after="$(count $DB)"; [ "$before" = "$after" ]

[ "$(curl -fs 'http://127.0.0.1:8790/api/shop/wards?q=tam%20xuan%202' | /usr/bin/python3 -c 'import json,sys;print(json.load(sys.stdin)[0]["ward"])')" = "Xã Tam Xuân" ]
for u in /vi/ /vi/mua/ /vi/gio-hang/ /vi/thanh-toan/ '/api/shop/wards?q=ben%20luc' /assets/commerce.js /assets/commerce.css /en/ /assets/img/pg-auto-health-favicon-v5.png /api/shop/product /api/shop/admin/login /api/roads/; do
  c="$(code --resolve pgautohealth.com:443:127.0.0.1 "https://pgautohealth.com$u")"; echo "$c $u"; [ "$c" = 200 ]
done
trap - ERR
echo "Đơn trước/sau: $before / $after"
echo "UPDATE OK: 20261229-bao-loi"
