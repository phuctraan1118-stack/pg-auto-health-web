"""Start page of the admin ("Hôm nay"), the search over everything, and the page of all connections.

/api/shop/admin without a query is the start page: what needs the owner now, each with its button.
"""
import html
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta
from urllib.parse import quote, urlencode

import pgah_channels
import pgah_email
import pgah_ghtk
import pgah_kol
import pgah_users
from pgah_admin import ADMIN, MARKETS, MARKET_SQL, MAX_BULK, ORDER_CODE_RE, PAY_WAYS, PREFIX, VN, bucket, money, order_matches, paid_text, plain, uncertain, when
from pgah_icons import icon
from pgah_pages import SIZE
from pgah_print import PRINTER
from pgah_sales import VOID, chart
from pgah_ttorder import ORDER_URL
from pgah_ttship import clock

WEEKDAYS = ('Thứ Hai', 'Thứ Ba', 'Thứ Tư', 'Thứ Năm', 'Thứ Sáu', 'Thứ Bảy', 'Chủ Nhật')
PAY_NOTICE_DAYS = 5         # days before the KOL pay day
MAIL_DAYS = 7               # a mail that was given up longer ago is no news
LOW_STOCK = 5
EACH = 3                    # other tasks of one kind shown on the start page
SHOWN = 20                  # orders to ship shown there
FOUND = 6                   # results of one kind in the search
USER_SEARCH_SECONDS = 3     # the app's server may be slow; orders must not wait for it


class HomeMixin:
    """Needs cfg, store and the other admin mixins from App."""

    # ------------------------------------------------------------ what needs the owner
    def work(self):
        """Orders and KOLs waiting for the owner. No network."""
        with self.store.connect() as db:
            rows = db.execute("SELECT * FROM orders WHERE status IN ('paid','cod') AND fulfilment IN ('new','shipped') ORDER BY created_at").fetchall()
            out = {'send': [], 'ship': [], 'hand': [], 'locked': [], 'trouble': [], 'stock': self.stock_left(db)}
            for r in rows:
                b = bucket(r)
                if b == 'ship':
                    review = self.address_review(r, db)
                    out['send'].append((r, review))
                    if review['locked']:
                        out['locked'].append((r, review))
                    else:
                        out['ship'].append(r)
                elif b in ('trouble', 'hand'):
                    out[b].append(r)
            out['kol'] = db.execute("SELECT * FROM kols WHERE status='pending' ORDER BY id").fetchall()
            since = (datetime.now(VN) - timedelta(days=MAIL_DAYS)).isoformat(timespec='seconds')
            out['mails'] = db.execute("SELECT m.kind, o.code, o.name FROM mail_log m JOIN orders o ON o.code=m.code WHERE m.sent_at IS NULL AND m.next_at IS NULL"
                                      " AND m.tries>0 AND m.kind<>'shop' AND o.fulfilment IN ('new','shipped','done') AND o.updated_at>=? ORDER BY o.updated_at DESC", (since,)).fetchall()
            out['tiktok'] = self.tiktok_waiting(db)
            sync = self._setting(db, 'tiktok_sync') or {}
            out['due'], out['pay_day'] = 0, pgah_kol.next_pay_day(datetime.now(VN).date())
            if (out['pay_day'] - datetime.now(VN).date()).days <= PAY_NOTICE_DAYS:
                out['due'] = sum(max(self.kol_summary(db, k)['balance'], 0) for k in db.execute("SELECT * FROM kols WHERE status IN ('active','paused')").fetchall())
        out['broken'] = [text for text in (sync.get('error') if self.tiktok.ready else None,) if text]
        return out

    def tasks(self, w):
        """What waits besides the orders to ship: [(icon, tone, title, text, buttons)], text and buttons as HTML."""
        from pgah_shop import suggest_kol_code
        e, out = html.escape, []
        link = lambda text, href, cls='soft': f'<a class="btn {cls}" href="{e(href)}">{text}</a>'
        order = lambda r, **more: f'{ADMIN}?' + urlencode({'open': r['code'], **more})

        def post(action, button, fields, cls=''):
            hidden = ''.join(f'<input type="hidden" name="{k}" value="{e(str(v))}">' for k, v in {**fields, 'back': 'home'}.items())
            return f'<form method="post" action="{ADMIN}/{action}">{hidden}<button class="{cls}">{button}</button></form>'

        def more(rows, what):
            if len(rows) > EACH:
                out.append(('orders', '', f'Còn {len(rows) - EACH} {what}', 'Xem đủ ở trang Đơn hàng.', link('Xem đơn', f'{ADMIN}?tab=todo')))

        for r in w['tiktok'][:EACH]:
            text = f'<p>{r["qty"]} bộ, {money(r["amount"])}{", " + e(r["province"]) if r["province"] else ""}.' + (f' Cần xử lý trước {clock(r["due"])}.' if r['due'] else '') + '</p>'
            out.append(('store', 'stop' if r['error'] else 'go', 'Chưa đặt được hãng cho đơn TikTok' if r['error'] else 'Đơn TikTok mới, chờ duyệt', text + (f'<p>{e(r["error"])}</p>' if r['error'] else ''),
                        f'<a class="btn soft" target="_blank" rel="noopener" href="{ORDER_URL}{e(r["ref"])}">Mở trên TikTok</a>'
                        + self.tiktok_form('approve', r['ref'], 'Duyệt lại' if r['error'] else 'Duyệt', back='home')))
        if len(w['tiktok']) > EACH:
            out.append(('store', '', f'Còn {len(w["tiktok"]) - EACH} đơn TikTok chờ duyệt', '<p>Duyệt các đơn trên trước, đơn còn lại sẽ hiện ra.</p>', ''))
        for r in w['hand'][:EACH]:
            out.append(('store', 'wait', f'Đơn {MARKETS[r["method"]]} chờ giao cho {r["carrier"]}', f'<p>{e(r["code"])}, {r["qty"]} bộ, mã vận đơn {e(r["carrier_code"]) or "chưa nhập"}.</p>',
                        link('Xem đơn', order(r)) + self.market_step(r, 'shipped', 'Đã đưa cho hãng', back='home')))
        more(w['hand'], 'đơn sàn chờ giao')
        for r in w['trouble'][:EACH]:
            if uncertain(r):
                out.append(('warn', 'stop', 'Chưa rõ GHTK đã nhận đơn chưa', f'<p>{e(r["code"])}. Bấm để hỏi lại, không bị trùng đơn.</p>',
                            link('Xem đơn', order(r)) + (post('ship/create', 'Kiểm tra lại', {'code': r['code']}) if self.cfg.ghtk_ready else '')))
                continue
            text = f'<p>{e(r["code"])}, {e(r["name"])}{": " + e(r["ship_reason"]) if r["ship_reason"] else ""}</p>'
            first = post('ship/seen', 'Đã xử lý', {'code': r['code']}, 'soft') if r['ship_status'] == 10 else link('Xem đơn', order(r))
            out.append(('phone', 'stop', pgah_ghtk.STATUS.get(r['ship_status'], 'Đơn giao gặp sự cố'), text,
                        first + link('Gọi khách', 'tel:' + r['phone'], '')))
        more(w['trouble'], 'đơn giao gặp sự cố')
        for k in w['kol'][:EACH]:
            out.append(('kol', 'go', 'KOL đăng ký mới', f'<p>{e(k["name"])}{", " + e(k["channel"]) if k["channel"] else ""}</p>',
                        link('Xem hồ sơ', f'{ADMIN}/kol?tab=pending&open={k["id"]}') + post('kol/approve', 'Duyệt', {'id': k['id'], 'code': suggest_kol_code(k['name'])})))
        if w['due']:
            out.append(('bank', 'go', f'Trả {money(w["due"])} hoa hồng KOL', f'<p>Ngày trả là {w["pay_day"]:%d/%m}.</p>', link('Trả hoa hồng', f'{ADMIN}/kol?tab=due', '')))
        if w['stock'] is not None and w['stock'] <= LOW_STOCK:
            left = w['stock']
            out.append(('store', 'wait', 'Đã nhận đơn quá số hàng có' if left < 0 else 'Hết hàng, website đang ngừng nhận đơn' if left == 0 else f'Chỉ còn {left} bộ bán được',
                        f'<p>{f"Thiếu {-left} bộ. " if left < 0 else ""}Nhập thêm hàng rồi đếm lại.</p>', link('Đếm lại', pgah_channels.CHANNELS, '')))
        for m in w['mails'][:EACH]:
            out.append(('mail', 'stop', 'Mail cho khách chưa gửi được', f'<p>{e(m["code"])}, {e(m["name"])}. Kiểm tra lại địa chỉ mail.</p>', link('Xem đơn', order(m), '')))
        for text in w['broken']:
            out.append(('plug', 'stop', 'TikTok Shop báo lỗi', f'<p>{e(text)}</p>', link('Xem', pgah_channels.CHANNELS, '')))
        return out

    # ------------------------------------------------------------ start page
    def _send_row(self, r, v):
        """One order that waits to be shipped, with its single button."""
        e, code = html.escape, html.escape(r['code'])
        page = f'{ADMIN}?open={code}'
        if not v['locked'] and self.cfg.ghtk_ready:
            act = self._post('create', r['code'], 'Gửi hàng', '', '<input type="hidden" name="back" value="home">')
        else:
            act = f'<a class="btn soft" href="{page}">{"Sửa địa chỉ" if v["locked"] else "Xem đơn"}</a>'
        fee = '<small>Chờ địa chỉ</small>' if v['locked'] else self.fee_text([r]) if self.cfg.ghtk_ready else '<small>Chưa nối GHTK</small>'
        cod = self.collect(r)
        return (f'<article class="o"><div><h3><a href="{page}">{e(r["name"])}</a></h3><a class="tel" href="tel:{e(r["phone"])}">{e(r["phone"])}</a><small class="code">{code}, {e(when(r["created_at"]))}</small></div>'
                f'<div><p>{e(pgah_email.address(v["order"]))}</p>{self.place_line(v)}{f"<small>Ghi chú: {e(r['note'])}</small>" if r["note"] else ""}</div>'
                f'<div class="n"><b>{money(r["amount"])}</b><small>{r["qty"]} bộ, {"thu hộ khi giao" if cod else e(paid_text(r))}</small></div>'
                f'<div class="n">{fee}<small>{self.parcel_weight(r)} g</small></div>'
                f'<div class="act">{act}</div>{self.place_choices(r, v, "home") if v["locked"] and v["split"] else ""}</article>')

    def _numbers(self, w):
        """The strip of figures above the lists, and the units sold on each of the last 14 days."""
        today = datetime.now(VN).date()
        first = today - timedelta(days=13)
        sales = [x for x in self._sales(min(first, today.replace(day=1)), today) if x[0]['fulfilment'] not in VOID]
        month = [r for r, day, _ in sales if day.month == today.month]
        units = {}
        for r, day, _ in sales:
            units[day] = units.get(day, 0) + r['qty']
        with self.store.connect() as db:
            one = lambda sql, *a: db.execute(sql, a).fetchone()
            new = one("SELECT COUNT(*) FROM orders WHERE status IN ('paid','cod') AND fulfilment<>'cancelled' AND substr(created_at,1,10)=?", today.isoformat())[0]
            cod = one(f"SELECT COUNT(*), COALESCE(SUM(amount),0) FROM orders WHERE status='cod' AND method NOT IN {MARKET_SQL} AND fulfilment IN ('new','shipped')")
            rows = db.execute("SELECT * FROM orders WHERE status IN ('paid','cod') AND fulfilment IN ('new','shipped')").fetchall()
            unpaid = one("SELECT COUNT(*), COALESCE(SUM(amount),0) FROM orders WHERE status='pending'")
        moving = sum(bucket(r) in ('label', 'moving') for r in rows)
        tiles = [('Chờ gửi hàng', len(w['send']), f'{len(w["locked"])} đơn cần chọn địa chỉ' if w['locked'] else 'Đủ địa chỉ', f'{ADMIN}?tab=todo'),
                 ('Đơn hôm nay', new, f'{units.get(today, 0)} bộ đã bán', f'{ADMIN}?tab=todo'),
                 ('Đang giao', moving, f'{len(w["trouble"])} đơn gặp sự cố' if w['trouble'] else 'Không có sự cố', f'{ADMIN}?tab=run'),
                 ('COD chưa thu', money(cod[1]), f'{cod[0]} đơn', f'{ADMIN}?tab=run'),
                 ('Chờ chuyển tiền', unpaid[0], money(unpaid[1]), f'{ADMIN}?tab=unpaid'),
                 (f'Tháng {today.month} đã thu', money(sum(r['amount'] for r in month)), f'{sum(r["qty"] for r in month)} bộ', f'{ADMIN}/sales?range=month'),
                 ('Còn bán được', 'Chưa đếm' if w['stock'] is None else f'{max(w["stock"], 0)} bộ', 'Web, TikTok, Shopee', pgah_channels.CHANNELS)]
        strip = '<section class="card kpi">' + ''.join(f'<a href="{html.escape(href)}"><span>{name}</span><b>{value}</b><small>{note}</small></a>' for name, value, note, href in tiles) + '</section>'
        return strip, [(f'{d:%d/%m}', units.get(d, 0)) for d in (first + timedelta(days=i) for i in range(14))]

    def _ways(self):
        """Orders placed this month by the way they are paid."""
        today = datetime.now(VN).date()
        with self.store.connect() as db:
            found = db.execute("SELECT method, status, amount, qty, created_at FROM orders WHERE status IN ('paid','cod','pending') AND fulfilment NOT IN ('cancelled','returned')"
                              ' AND substr(created_at,1,7)=?', (f'{today:%Y-%m}',)).fetchall()
        rows, waiting, out = [r for r in found if r['status'] != 'pending'], [r['method'] for r in found if r['status'] == 'pending'], []
        for k, name in PAY_WAYS.items():
            mine = [r for r in rows if r['method'] == k]
            now = sum(r['created_at'][:10] == today.isoformat() for r in mine)
            total = lambda status: money(sum(r['amount'] for r in mine if r['status'] == status))
            out.append(f'<a href="{ADMIN}?pay={k}"><span>{name}</span><b>{len(mine)} đơn</b><small>{sum(r["qty"] for r in mine)} bộ, hôm nay {now} đơn</small>'
                       f'<i><i style="width:{len(mine) / max(len(rows), 1) * 100:.0f}%"></i></i><small>Đã thu {total("paid")}</small><small>{f"{waiting.count(k)} đơn chờ khách chuyển" if k in ("bank", "momo") else f'Chưa thu {total("cod")}'}</small></a>')
        return (f'<section class="card rows"><div class="bar"><h2>Thanh toán qua đâu</h2><small>{len(rows)} đơn đặt trong tháng {today.month}</small></div>'
                f'<div class="kpi ways">{"".join(out)}</div></section>')

    def admin_home_page(self, msg=''):
        e = html.escape
        w = self.work()
        tasks, send, able = self.tasks(w), w['send'], w['ship'] if self.cfg.ghtk_ready else []
        n, stuck, today = len(send), len(w['locked']), datetime.now(VN).date()
        strip, bars = self._numbers(w)
        with self.store.connect() as db:
            sent = db.execute("SELECT * FROM orders WHERE ship_label IS NOT NULL OR fulfilment IN ('shipped','done') ORDER BY COALESCE(ship_created_at,updated_at) DESC LIMIT 8").fetchall()
        title = f'{n} đơn chờ gửi hàng' if n else f'{len(tasks)} việc cần làm' if tasks else 'Đã xong việc hôm nay'
        out = [f'<header><div><h1>{title}</h1><p>{WEEKDAYS[today.weekday()]}, {today:%d/%m/%Y}</p></div></header>']
        if msg:
            out.append(f'<div class="msg" role="status">{e(msg)}</div>')
        if n and not self.cfg.ghtk_ready:
            out.append('<div class="msg note">Chưa nối GHTK, nên nút Gửi hàng chưa hiện.</div>')
        out += [strip, self._ways()]
        if send:
            bar = f'<span>{n - stuck} đơn gửi được ngay{f", {stuck} đơn cần chọn địa chỉ" if stuck else ""}</span>'
            if len(able) > 1:
                rows = able[:MAX_BULK]
                bar = (f'<form class="go" method="post" action="{ADMIN}/ship/create" data-confirm="Gửi {len(rows)} đơn qua GHTK{{fee}}? Phí do shop trả."><input type="hidden" name="back" value="home">'
                       + ''.join(f'<input type="hidden" name="code" value="{e(r["code"])}">' for r in rows)
                       + f'{self.fee_text(rows)}<button>{icon("truck", 18)}Gửi {"cả " if len(rows) == len(able) else ""}{len(rows)} đơn</button></form>')
            out.append(f'<section class="card rows"><div class="bar"><h2>Đơn cần gửi</h2>{bar}</div>'
                       '<div class="oh" aria-hidden="true"><span>Người nhận</span><span>Địa chỉ</span><span class="n">Tiền</span><span class="n">Phí GHTK</span><span></span></div>'
                       + ''.join(self._send_row(r, v) for r, v in send[:SHOWN])
                       + (f'<a class="hit" href="{ADMIN}?tab=todo"><b>Xem cả {n} đơn</b></a>' if n > SHOWN else '') + '</section>')
        jobs = ''.join(f'<div class="task"><span class="ic {tone}">{icon(pic, 20)}</span><div><h3>{e(name)}</h3>{text}</div><div class="acts">{buttons}</div></div>'
                       for pic, tone, name, text, buttons in tasks) or '<div class="empty"><h3>Không còn việc nào chờ</h3><p>Có đơn mới, bot sẽ báo qua Telegram.</p></div>'
        out.append(f'<div class="home"><div><section class="card rows"><div class="bar"><h2>Việc khác</h2></div>{jobs}</section></div>'
                   f'<section class="navy"><div class="bar"><h2>Số bộ bán 14 ngày</h2><a class="btn" href="{ADMIN}/sales">Xem doanh thu</a></div>{chart(bars)}</section></div>')
        if sent:
            out.append(f'<section class="card rows"><div class="bar"><h2>Đơn đã gửi gần đây</h2><a class="btn soft" href="{ADMIN}?tab=run">Xem tất cả</a></div>' + ''.join(
                f'<a class="lt" href="{ADMIN}?open={e(r["code"])}"><span><b>{e(r["name"])}</b><small>{e(", ".join(x for x in (r["ward"], r["province"]) if x))}</small></span>'
                f'<span class="hs code">{e(r["ship_label"] or r["carrier_code"] or r["code"])}<small>{e(when(r["ship_created_at"] or r["updated_at"]))}</small></span>'
                f'<span class="hs code n">{money(r["amount"])}<small>{f"Phí {money(r['ship_fee'])}" if r["ship_fee"] else ""}</small></span>'
                f'<span class="tag {self._tone(r)}">{e(self._short(r))}</span></a>' for r in sent) + '</section>')
        return self._shell('Hôm nay, PG Auto Health', ''.join(out), 'home')

    # ------------------------------------------------------------ small answers for the page's script
    def fees_json(self, codes):
        """{code: fee, or 0 when GHTK gave none}. Asking for a price is free."""
        codes = [c for c in dict.fromkeys(codes) if ORDER_CODE_RE.match(c)][:SIZE]
        rows = [r for r in map(self.order_row, codes) if r is not None and bucket(r) == 'ship']
        with ThreadPoolExecutor(max_workers=4) as pool:
            fees = list(pool.map(lambda r: self.quote_fee(r, self.parcel_weight(r))[0], rows))
        return {**dict.fromkeys(codes, 0), **{r['code']: fee or 0 for r, fee in zip(rows, fees)}}

    def quote_json(self, form):
        """Fee of an order that is still being typed."""
        import pgah_shop as shop
        _, o = shop.validate_order({**form, 'agree': '1'}, self.cfg)
        if not (o['ward'] and o['province'] and o['address']):
            return {'why': 'Chờ đủ địa chỉ'}
        qty = max(1, min(o['qty'], 50))
        t = self.totals(qty)
        r = {**o, 'code': 'NEW', 'qty': qty, 'ship_weight': None, 'amount': t['amount'], 'shipping_fee': t['shipping_fee'] or 0}
        fee, why, _ = self.quote_fee(r, self.parcel_weight(r))
        return {'fee': fee} if fee is not None else {'why': why}

    # ------------------------------------------------------------ search
    def admin_search(self, q, part=False):
        """Orders, app accounts and KOLs with the text; `part` is the list under the search box."""
        e, q = html.escape, ' '.join(q.split())[:80]
        n = 3 if part else FOUND
        hit = lambda href, title, note, end: (f'<a class="hit" href="{e(href)}"><span><b>{e(title)}</b><small>{e(note)}</small></span><span class="tag {end[0]}">{e(end[1])}</span></a>')
        groups = []
        if q:
            pool = ThreadPoolExecutor(max_workers=1)
            asked = pool.submit(self._users_page_of, q, '', 1) if self.cfg.app_api_ready else None
            pool.shutdown(wait=False)
            with self.store.connect() as db:
                orders = [r for r in db.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 5000') if order_matches(r, q)]
                digits = ''.join(c for c in q if c.isdigit())
                kols = [k for k in db.execute('SELECT * FROM kols ORDER BY id DESC') if plain(q) in plain(f'{k["name"]} {k["code"] or ""}') or (len(digits) >= 4 and digits in k['phone'])]
            groups.append(('Đơn hàng', len(orders), f'{ADMIN}?' + urlencode({'q': q}), ''.join(
                hit(f'{ADMIN}?open={r["code"]}', r['name'], f'{r["code"]}, {when(r["created_at"])}, {money(r["amount"])}', (self._tone(r), self._short(r))) for r in orders[:n])))
            groups.append(('KOL', len(kols), '', ''.join(
                hit(f'{ADMIN}/kol?tab={"active" if k["status"] == "active" else k["status"]}&open={k["id"]}', k['name'], f'Mã {k["code"]}' if k['code'] else k['phone'], ('', 'KOL')) for k in kols[:n])))
            users, found, slow = [], 0, ''
            if asked:
                try:
                    data = asked.result(timeout=USER_SEARCH_SECONDS)[0]
                    users, found = data['users'], data['found']
                except Exception:              # slow or refused; the page of app accounts says why
                    slow = '<p>Máy chủ app chưa trả lời, chưa tìm được người dùng app.</p>'
            groups.append(('Người dùng app', found, f'{pgah_users.USERS}?' + urlencode({'q': q}), slow + ''.join(
                hit(f'{pgah_users.USERS}?open={quote(u["uid"], safe="")}', u['name'] or 'Chưa có tên', u['email'] or u['phone'], pgah_users._state(u)[:2]) for u in users[:n])))
        shown = [g for g in groups if g[3]]
        if part:
            return ''.join(g[3] for g in shown) + (f'<a class="hit" href="{ADMIN}/search?{e(urlencode({"q": q}))}"><b>Xem tất cả kết quả</b></a>'
                                                   if any(g[1] > n for g in groups) else '') or '<p>Không tìm thấy.</p>'
        main = f'<header><h1>{f"Kết quả cho “{e(q)}”" if q else "Tìm kiếm"}</h1></header>' + ''.join(
            f'<section class="card"><div class="bar"><h2>{title}</h2>{f"<a href={chr(34)}{e(href)}{chr(34)}>Xem cả {total}</a>" if total > n and href else ""}</div>{items}</section>'
            for title, total, href, items in shown)
        if not shown:
            main += '<section class="card"><p class="empty">' + ('Không tìm thấy. Thử tên, số điện thoại hoặc mã đơn.' if q else 'Nhập tên, số điện thoại hoặc mã đơn vào ô tìm kiếm.') + '</p></section>'
        return self._shell('Tìm kiếm', f'<div class="narrow">{main}</div>', '', q)

    # ------------------------------------------------------------ connections
    def admin_links_page(self):
        e, c = html.escape, self.cfg
        with self.store.connect() as db:
            sync = self._setting(db, 'tiktok_sync') or {}
            app_bad = any((self._setting(db, 'app_' + s) or {}).get('error') for s in self.app_sources())
            tg_bad = db.execute("SELECT 1 FROM telegram_log WHERE sent_at IS NULL AND next_at>=1e12 AND code IN (SELECT code FROM orders ORDER BY created_at DESC LIMIT 5)").fetchone()
        good, bad, off = ('good', 'Đang chạy'), ('stop', 'Có lỗi'), ('', 'Chưa nối')
        bank = off if not c.sepay_api_key or not c.sepay_dest[1] else good if c.sepay_dest[3] else ('wait', 'Đang tắt')
        tiktok = off if not self.tiktok.ready else bad if sync.get('error') else good
        rows = [
            ('bank', 'Nhận tiền qua SePay', 'Tài khoản nhận tiền, đơn tự xác nhận khi tiền vào', bank, f'{ADMIN}/bank', 'Cài đặt'),
            ('truck', 'Giao Hàng Tiết Kiệm', 'Tính phí, tạo vận đơn, tự cập nhật trạng thái', good if c.ghtk_ready else off, '', ''),
            ('telegram', 'Telegram', 'Báo đơn mới, duyệt địa chỉ và đơn TikTok', (bad if tg_bad else good) if c.tg_ready else off, f'{ADMIN}/telegram', 'Cài đặt'),
            ('mail', 'Mail cho khách', 'Xác nhận đơn, mã vận đơn, báo đã giao', good if self.mail_ready else off, '', ''),
            ('zalo', 'Bot Zalo và khung chat web', 'Trả lời khách tự động', None, PREFIX.replace('shop', 'zalo') + '/admin', 'Mở'),
            ('store', 'TikTok Shop', 'Sản phẩm, tồn kho và đơn hàng', tiktok, pgah_channels.CHANNELS, 'Mở'),
            ('print', 'Máy in nhãn', 'Tự in nhãn đơn TikTok sau khi duyệt', off if self.printer() is None else good if self.printer_online() else ('wait', 'Máy Mac đang tắt'), PRINTER, 'Cài đặt'),
            ('sales', 'Doanh thu app', 'Tiền PRO từ Google Play và App Store', off if not self.app_sources() else bad if app_bad else good, f'{ADMIN}/sales?t=app', 'Mở'),
            ('user', 'Máy chủ app', 'Tài khoản người dùng app', good if c.app_api_ready else off, '', '')]
        items = []
        for pic, title, note, state, href, button in rows:
            items.append(f'<div class="ln"><span class="ic {"stop" if state is bad else "wait" if state is off else ""}">{icon(pic, 24)}</span><div><h3>{title}</h3><small>{note}</small></div>'
                         + (f'<span class="tag {state[0]}">{state[1]}</span>' if state else '<span></span>') + (f'<a class="btn soft" href="{href}">{button}</a>' if href else '<span></span>') + '</div>')
            if pic == 'truck' and c.ghtk_ready and len(c.ghtk_webhook_secret) >= 16:
                url = f'{c.public_base}{PREFIX}/ghtk/webhook?hash={c.ghtk_webhook_secret}'
                items.append('<details class="conn"><summary>Địa chỉ nhận trạng thái từ GHTK</summary><p>Khai báo địa chỉ này ở mục webhook trên GHTK. Giữ riêng, không gửi cho ai.</p>'
                             f'<input readonly aria-label="Địa chỉ webhook" value="{e(url)}"><small>Ngoài webhook, hệ thống còn tự hỏi GHTK mỗi {c.ghtk_poll_minutes} phút.</small></details>')
        return self._shell('Kết nối', '<header><div><h1>Kết nối</h1><p>Mọi cài đặt ở một chỗ.</p></div></header>'
                           f'<section class="card rows">{"".join(items)}</section>', 'links')
