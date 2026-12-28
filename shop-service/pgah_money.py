"""Revenue and profit pages of the admin (/api/shop/admin/sales): shop and app together, stock purchases, other costs.

Purchase price: every purchase that adds kits also sets a new weighted average (what is left at the old price plus
the new kits at theirs) from its own day on, kept in the same `unit_costs` list the profit has always used. So the
profit of days gone by does not move when goods are bought or the stock is counted again.
"""
import calendar
import html
import logging
import time
from datetime import date, datetime, timedelta
from urllib.parse import urlencode

import pgah_pages
import pgah_users
from pgah_admin import ADMIN, MARKETS, VN, money, now_iso, when
from pgah_appsales import HAND, STORES
from pgah_channels import CHANNELS, MAX_STOCK, WEB_TAKEN, whole
from pgah_icons import icon
from pgah_sales import MAX_COST, MONTHS_FROM_DAYS, PRESETS, VOID, _day, axis, cost_on, dm, earlier, periods, pick_range, short, slot, sold_at

log = logging.getLogger('pgah-shop.money')
SALES = ADMIN + '/sales'
TABS = (('tong', 'Tổng hợp'), ('shop', 'Cửa hàng'), ('app', 'App'), ('kho', 'Kho hàng'), ('chi', 'Chi phí'))
SPEND = {'ads': 'Quảng cáo', 'pack': 'Hộp, tem, đóng gói', 'wage': 'Lương, thuê ngoài', 'server': 'Máy chủ, tên miền, phần mềm', 'ship': 'Vận chuyển khác', 'other': 'Khoản khác'}
SIDES = {'shop': 'Cửa hàng', 'app': 'App'}
VAT = {'1000': '10%', '800': '8%', '0': 'Không có VAT'}
MAX_MONEY = 99_999_999_999
PACE_DAYS = 28
COUNTS_SECONDS = 600

SCHEMA = """
CREATE TABLE IF NOT EXISTS stock_lots (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  day TEXT NOT NULL,
  units INTEGER NOT NULL,
  price INTEGER NOT NULL,          -- one unit, tax included
  vat_bps INTEGER NOT NULL,
  deduct INTEGER NOT NULL,         -- 1 = that tax is claimed back, so it is not a cost
  supplier TEXT,
  counted INTEGER NOT NULL,        -- 1 = was in the stock count already: a note only
  cost_before INTEGER              -- price of this day in unit_costs before the purchase
);
CREATE TABLE IF NOT EXISTS spends (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  day TEXT NOT NULL,
  kind TEXT NOT NULL,
  side TEXT NOT NULL,              -- shop | app
  amount INTEGER NOT NULL,
  note TEXT,
  monthly INTEGER NOT NULL DEFAULT 0,
  until TEXT                       -- last day a monthly one still counts
);
"""

num = lambda n: money(n) if n >= 0 else '−' + money(-n)
minus = lambda n: num(-n) if n else '0đ'


def net_price(price, vat_bps, deduct):
    """What one unit costs the shop."""
    return price - round(price * vat_bps / (10000 + vat_bps)) if deduct else price


def spend_days(r, a, b):
    """The days in [a, b] on which a cost falls; a monthly one comes back on the same day, or on the last of a short month."""
    first = date.fromisoformat(r['day'])
    if not r['monthly']:
        return [first] if a <= first <= b else []
    end = min(b, date.fromisoformat(r['until'])) if r['until'] else b
    out, y, m = [], first.year, first.month
    while (y, m) <= (end.year, end.month):
        d = date(y, m, min(first.day, calendar.monthrange(y, m)[1]))
        if max(a, first) <= d <= end:
            out.append(d)
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def ranks(title, items, empty='Chưa có khoản nào trong kỳ này.', note=''):
    """items: [(name, dong, small text)]; bars are lengths against the largest."""
    e = html.escape
    items = sorted((x for x in items if x[1] > 0), key=lambda x: -x[1])
    return (f'<section class="card"><h2>{title}</h2>' + ('<div class="ranks">' + ''.join(
        f'<div class="rank"><span>{e(k)}</span><b>{money(m)}</b><i><i style="width:{m / items[0][1] * 100:.1f}%"></i></i><small>{e(s)}</small></div>' for k, m, s in items) + '</div>'
        if items else f'<p class="none">{empty}</p>') + (f'<small>{note}</small>' if note else '') + '</section>')


def tiles(items):
    """items: [(title, value, small text, class)]"""
    return f'<section class="card tiles t{len(items)}">' + ''.join(
        f'<div><span>{t}</span><b>{v}</b><small{f" class={c}" if c else ""}>{n}</small></div>' for t, v, n, c in items) + '</section>'


def change(now, was):
    """(text, class) against the earlier period."""
    if was <= 0:
        return f'Kỳ trước {num(was)}' if was else 'Kỳ trước chưa có', ''
    p = round((now - was) * 100 / was)
    return (f'{"Tăng" if p > 0 else "Giảm"} {abs(p)}% so với kỳ trước', 'up' if p > 0 else 'down') if p else ('Bằng kỳ trước', '')


def two_chart(rows, monthly):
    """rows: [(first day, shop, app)] as stacked columns."""
    top, step = axis(max((max(s, 0) + max(p, 0) for _, s, p in rows), default=0))
    every, last = -(-len(rows) // 6), len(rows) - 1
    name = lambda d: f'{d:%m/%Y}' if monthly else dm(d)
    side = lambda i: 'l' if i * 6 < last else 'r' if i * 6 > last * 5 else ''
    part = lambda v, cls: f'<i class="{cls}" style="height:{v / top * 100:.1f}%"></i>' if v > 0 else ''
    cols = ''.join(f'<div class="{side(i)}" tabindex="0" aria-label="{name(d)}: cửa hàng {num(s)}, app {num(p)}"><span><b>{num(s + p)}</b>{name(d)}<br>Cửa hàng {num(s)}<br>App {num(p)}</span>'
                   f'<p class="stk">{part(p, "a2")}{part(s, "a1")}</p></div>' for i, (d, s, p) in enumerate(rows))
    return ('<div class="graph"><div class="ys" aria-hidden="true">' + ''.join(f'<em style="bottom:{v / top * 100:.1f}%">{short(v)}</em>' for v in range(0, top + 1, step))
            + f'</div><div class="cols">{cols}</div><div class="xs" aria-hidden="true">' + ''.join(f'<span>{name(d) if i % every == 0 else ""}</span>' for i, (d, _, _) in enumerate(rows)) + '</div></div>')


class MoneyMixin:
    """Needs store, _sales, _figures, unit_costs, app_money, stock_left, channels_wake, app_counts_seen and _shell from App."""

    # ------------------------------------------------------------ figures
    def spends(self, a, b):
        """[(day, row)] of the costs that fall in [a, b], newest first."""
        with self.store.connect() as db:
            rows = db.execute('SELECT * FROM spends ORDER BY id').fetchall()
        return sorted(((d, r) for r in rows for d in spend_days(r, a, b)), key=lambda x: (x[0], x[1]['id']), reverse=True)

    def money_totals(self, a, b):
        """Shop, app and costs of a period; `shop` and `app` are the profits after their own costs."""
        shop, spent = self._figures(self._sales(a, b), self.unit_costs()), self.spends(a, b)
        rows = self.app_money(a, b)
        known = [r for r in rows if r['gross'] is not None and r['net'] is not None]
        cost = {side: sum(r['amount'] for _, r in spent if r['side'] == side) for side in SIDES}
        gross, net = sum(r['gross'] for r in known), sum(r['net'] for r in known)
        return {'s': shop, 'rows': rows, 'known': known, 'gross': gross, 'net': net, 'cost': cost, 'spent': spent,
                'shop': shop['rest'] - cost['shop'], 'app': net - cost['app'], 'all': shop['rest'] + net - sum(cost.values())}

    def app_counts(self):
        """Users by state from the app's own server, or None. Asked at most every ten minutes."""
        at, counts = self.app_counts_seen
        if time.time() - at > COUNTS_SECONDS and self.cfg.app_api_ready:
            try:
                counts = pgah_users.call(self.cfg, '?' + urlencode({'q': '', 'tab': '', 'page': 0}))['counts']
            except (pgah_users.AppApiError, KeyError, TypeError):
                counts = None
            self.app_counts_seen = time.time(), counts
        return counts

    # ------------------------------------------------------------ actions
    def money_action(self, action, form):
        """Returns the message to show."""
        today = datetime.now(VN).date()
        day = _day(form.get('day'))
        row = form.get('id', '')
        row = int(row) if row.isascii() and row.isdigit() and len(row) < 12 else 0
        note = ' '.join((form.get('note') or '').split())[:120]
        if action == 'cost':
            return self.sales_cost_action(form)
        if action == 'lot':
            return self._lot_add(form, day, today)
        if action == 'lot-drop':
            return self._lot_drop(row)
        if action == 'app-sync':
            if not self.app_sources():
                return 'Chưa nối Google Play hay App Store.'
            self.app_wake.set()
            return 'Đang lấy số mới, mở lại trang sau khoảng một phút.'
        if action == 'rate':
            cur, rate = (form.get('cur') or '').upper(), whole(form.get('rate'), 1, 1_000_000)
            if rate is None or not (len(cur) == 3 and cur.isascii() and cur.isalpha()):
                return 'Nhập tỷ giá, ví dụ 26.000.'
            with self.store.connect() as db:
                db.execute('BEGIN IMMEDIATE')
                self._keep(db, 'app_rates', {**self.app_rates(db), cur: rate})
                self.store.event(db, None, 'app_rate', {cur: rate})
            return f'Đã lưu, 1 {cur} tính là {money(rate)}.'
        if action in ('spend', 'income'):
            amount, kinds = whole(form.get('amount'), 1, MAX_MONEY), SPEND if action == 'spend' else HAND
            if day is None or day > today:
                return 'Chọn ngày, không sau hôm nay.'
            if amount is None:
                return 'Nhập số tiền, ví dụ 500.000.'
            if form.get('kind') not in kinds or action == 'spend' and form.get('side') not in SIDES:
                return 'Thao tác không hợp lệ.'
            with self.store.connect() as db:
                if action == 'income':
                    db.execute('INSERT INTO app_income(day,kind,amount,note) VALUES(?,?,?,?)', (day.isoformat(), form['kind'], amount, note))
                else:
                    db.execute('INSERT INTO spends(day,kind,side,amount,note,monthly) VALUES(?,?,?,?,?,?)', (day.isoformat(), form['kind'], form['side'], amount, note, int(form.get('monthly') == '1')))
                self.store.event(db, None, 'money_' + action, {'day': day.isoformat(), 'kind': form['kind'], 'amount': amount})
            return f'Đã ghi {"khoản chi" if action == "spend" else "khoản thu"} {money(amount)}.'
        table = {'spend-drop': 'spends', 'spend-stop': 'spends', 'income-drop': 'app_income'}.get(action)
        if table is None:
            return 'Thao tác không hợp lệ.'
        with self.store.connect() as db:
            r = db.execute(f'SELECT * FROM {table} WHERE id=?', (row,)).fetchone()
            if r is None:
                return 'Khoản này không còn.'
            if action == 'spend-stop':
                db.execute('UPDATE spends SET until=? WHERE id=?', (today.isoformat(), row))
            else:
                db.execute(f'DELETE FROM {table} WHERE id=?', (row,))
            self.store.event(db, None, 'money_' + action, dict(r))
        return 'Từ tháng sau không tính khoản này nữa.' if action == 'spend-stop' else 'Đã xóa.'

    def _lot_add(self, form, day, today):
        units, price, bps = whole(form.get('units'), 1, MAX_STOCK), whole(form.get('price'), 1, MAX_COST), form.get('vat')
        counted, deduct = form.get('counted') == '1', form.get('deduct') == '1'
        if day is None or day > today:
            return 'Chọn ngày nhập, không sau hôm nay.'
        if units is None or price is None or bps not in VAT:
            return 'Nhập số bộ và giá một bộ.'
        if deduct and bps == '0':
            return 'Giá không có VAT thì không có thuế để khấu trừ.'
        cost, before, average, key = net_price(price, int(bps), deduct), None, None, day.isoformat()
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            costs, count = self._setting(db, 'unit_costs') or [], self._setting(db, 'stock')
            if not counted:
                if count is None:
                    return 'Tồn kho chung đang tắt. Đếm tồn kho ở trang Sàn bán hàng trước.'
                # The first price stands for everything before it too, so a purchase may go before it only when nothing else exists.
                if costs and key < costs[-1][0]:
                    return f'Giá vốn đã tính đến ngày {_day(costs[-1][0]):%d/%m/%Y}. Chọn ngày từ hôm đó trở đi, hoặc đánh dấu hàng đã nằm trong tồn kho.'
                left, before = max(self.stock_left(db), 0), next((c for d, c in costs if d == key), None)
                average = round((left * cost_on(costs, day) + units * cost) / (left + units)) if costs else cost
                self._keep(db, 'unit_costs', sorted([c for c in costs if c[0] != key] + [[key, average]]))
                self._keep(db, 'stock', {**count, 'n': count['n'] + units})
            db.execute('INSERT INTO stock_lots(day,units,price,vat_bps,deduct,supplier,counted,cost_before) VALUES(?,?,?,?,?,?,?,?)',
                       (key, units, price, int(bps), int(deduct), ' '.join((form.get('supplier') or '').split())[:120], int(counted), before))
            self.store.event(db, None, 'stock_lot', {'day': key, 'units': units, 'price': price, 'counted': counted, 'average': average})
        if counted:
            return f'Đã ghi lần nhập {units} bộ. Tồn kho và giá vốn giữ nguyên.'
        self.channels_wake.set()
        return f'Đã nhập kho {units} bộ. Giá vốn từ {day:%d/%m/%Y} là {money(average)} một bộ.'

    def _lot_drop(self, row):
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            r = db.execute('SELECT * FROM stock_lots WHERE id=?', (row,)).fetchone()
            if r is None:
                return 'Lần nhập này không còn.'
            if not r['counted']:
                costs, count = self._setting(db, 'unit_costs') or [], self._setting(db, 'stock')
                last = db.execute('SELECT MAX(id) FROM stock_lots WHERE counted=0').fetchone()[0]
                if last != row or not costs or costs[-1][0] != r['day']:
                    return 'Chỉ xóa được lần nhập gần nhất, vì giá vốn sau đó đã tính theo nó.'
                costs = costs[:-1] + ([[r['day'], r['cost_before']]] if r['cost_before'] is not None else [])
                self._keep(db, 'unit_costs', costs)
                if count is not None:
                    self._keep(db, 'stock', {**count, 'n': count['n'] - r['units']})
            db.execute('DELETE FROM stock_lots WHERE id=?', (row,))
            self.store.event(db, None, 'stock_lot_drop', dict(r))
        self.channels_wake.set()
        return 'Đã xóa lần nhập này.' + ('' if r['counted'] else f' Tồn kho đã trừ {r["units"]} bộ, giá vốn trở lại như trước.')

    # ------------------------------------------------------------ pages
    def admin_money_page(self, query):
        tab = query.get('t') if query.get('t') in dict(TABS) else 'tong'
        if tab == 'shop':
            return self.admin_sales_page(query)
        today = datetime.now(VN).date()
        a, b, key = pick_range(query, today, 'month')
        body = {'tong': self._all_tab, 'app': self._app_tab, 'chi': self._spend_tab, 'kho': self._stock_tab}[tab](a, b, key, today)
        return self._shell('Doanh thu', self.money_head(query, tab, a, b, key) + body, 'sales')

    @staticmethod
    def money_head(query, tab, a, b, key):
        """Title, tabs, period and message, the same on every tab."""
        e, today = html.escape, datetime.now(VN).date()
        keep = {'from': a, 'to': b} if key == 'custom' else {'range': key}
        at = lambda **q: f'{SALES}?{e(urlencode(q))}'
        span = lambda x, y: dm(x) if x == y and x.year == today.year else f'{dm(x)} đến {dm(y)}' if x.year == y.year == today.year else f'{x:%d/%m/%Y} đến {y:%d/%m/%Y}'
        pa, pb = earlier(a, b, key)
        out = [f'<header><div><h1>Doanh thu và lãi</h1><p>' + ('Tồn kho và giá nhập đến hôm nay' if tab == 'kho' else f'{span(a, b)}, so với {span(pa, pb)}') + '</p></div>'
               f'<a class="btn soft" href="{ADMIN}/sales.xlsx?from={a}&amp;to={b}">{icon("download", 20)}Tải Excel cho kế toán</a></header>',
               '<nav class="sub" aria-label="Phần của trang">' + ''.join(f'<a{" class=on aria-current=page" if t == tab else ""} href="{at(t=t, **keep)}">{n}</a>' for t, n in TABS) + '</nav>']
        if tab != 'kho':
            out.append('<div class="filter"><div class="seg">' + ''.join(f'<a href="{at(t=tab, range=k)}"{" aria-current=page" if k == key else ""}>{n}</a>' for k, n in PRESETS)
                       + f'</div><form method="get" action="{SALES}"><input type="hidden" name="t" value="{tab}"><label for="d1">Từ</label><input id="d1" type="date" name="from" value="{a}" required>'
                       f'<label for="d2">đến</label><input id="d2" type="date" name="to" value="{b}" required><button class="soft">Xem</button></form></div>')
        if query.get('msg'):
            out.append(f'<div class="msg" role="status">{e(query["msg"][:300])}</div>')
        return ''.join(out)

    @staticmethod
    def _post_form(action, tab, a, b, key, button, inner='', confirm='', cls=''):
        back = {'t': tab, **({'range': key} if key != 'custom' else {'from': a, 'to': b})}
        return (f'<form method="post" action="{SALES}/{action}"' + (f' data-confirm="{html.escape(confirm)}"' if confirm else '') + '>'
                + ''.join(f'<input type="hidden" name="{k}" value="{v}">' for k, v in back.items()) + inner + f'<button{f" class={chr(34)}{cls}{chr(34)}" if cls else ""}>{button}</button></form>')

    def _all_tab(self, a, b, key, today):
        now, was = self.money_totals(a, b), self.money_totals(*earlier(a, b, key))
        s, costs, monthly = now['s'], self.unit_costs(), (b - a).days > MONTHS_FROM_DAYS
        with self.store.connect() as db:
            left = self.stock_left(db)
        buys = sum(r['units'] for r in now['rows'] if r['units'] > 0)
        out = [tiles([('Lãi' if costs else 'Còn lại', num(now['all']), *change(now['all'], was['all'])),
                      ('Tổng tiền thu', num(s['total'] + now['gross']), *change(s['total'] + now['gross'], was['s']['total'] + was['gross'])),
                      ('Lãi cửa hàng', num(now['shop']), f'{s["orders"]} đơn, {s["units"]} bộ', ''),
                      ('Lãi app', num(now['app']), f'{buys} lượt mua PRO', ''),
                      ('Hàng còn bán được', 'Chưa đếm' if left is None else f'{max(left, 0)} bộ', '' if left is None or not costs else f'Trị giá {money(max(left, 0) * cost_on(costs, today))}', '')])]
        notes = [] if costs else ['Chưa có giá nhập một bộ nên chưa trừ được tiền hàng. Nhập ở thẻ Kho hàng.']
        notes += self._app_notes(now)
        if not self.app_sources():
            notes.append('Chưa nối Google Play và App Store, nên tiền app mới chỉ gồm khoản nhập tay. Cách nối ở thẻ App.')
        if notes:
            out.append('<div class="msg note">' + ''.join(f'<p>{x}</p>' for x in notes) + '</div>')
        sales = [x for x in self._sales(a, b) if x[0]['fulfilment'] not in VOID]
        shop, app = {}, {}
        for r, day, _ in sales:
            shop[slot(day, monthly)] = shop.get(slot(day, monthly), 0) + r['amount']
        for r in now['known']:
            app[slot(r['day'], monthly)] = app.get(slot(r['day'], monthly), 0) + r['gross']
        rows = [(d, shop.get(d, 0), app.get(d, 0)) for d in periods(a, b, monthly)]
        if len(rows) > 1:
            out.append(f'<section class="card"><div class="bar"><h2>Tiền thu theo {"tháng" if monthly else "ngày"}</h2><div class="key"><span><i class="a1"></i>Cửa hàng</span><span><i class="a2"></i>App</span></div></div>{two_chart(rows, monthly)}</section>')
        cell = lambda n: minus(n) if n else '–'
        line = lambda name, x, y, small='': f'<tr><td>{name}{f"<small>{small}</small>" if small else ""}</td><td>{x}</td><td>{y}</td></tr>'
        table = (line('Khách đã trả', num(s['total']), num(now['gross'])) + line('VAT trong giá bán', cell(s['vat']), '–') + line('Phí GHTK', cell(s['ship']), '–')
                 + line('Phí sàn, kho ứng dụng', cell(s['fee']), cell(now['gross'] - now['net']), 'TikTok, Shopee, Google, Apple; phần app gồm cả thuế họ đã thu') + line('Hoa hồng KOL', cell(s['kol']), '–')
                 + (line('Tiền nhập hàng', cell(s['cost']), '–', f'{s["units"]} bộ đã bán') if costs else '') + line('Chi phí khác', cell(now['cost']['shop']), cell(now['cost']['app']), 'Các khoản ở thẻ Chi phí'))
        where, typed = {}, self.typed_codes()
        for r, _, _ in sales:
            n = where.setdefault(sold_at(r, typed), [0, 0])
            n[0] += r['amount']
            n[1] += 1
        items = [(k, m, f'{n} đơn') for k, (m, n) in where.items()] + [(k, sum(r['gross'] for r in g), f'{n} lượt mua' if (n := sum(r['units'] for r in g if r['units'] > 0)) else 'Nhập tay')
                                                                        for k, g in self._by_source(now['known']).items()]
        out.append('<div class="duo wd"><section class="card"><h2>Lãi được tính thế nào</h2><table class="pl"><thead><tr><th></th><th>Cửa hàng</th><th>App</th></tr></thead><tbody>'
                   + table + f'<tr class="on"><td>{"Lãi" if costs else "Còn lại"}</td><td>{num(now["shop"])}</td><td>{num(now["app"])}</td></tr></tbody></table></section>'
                   + ranks('Tiền đến từ đâu', items) + '</div>')
        return ''.join(out)

    @staticmethod
    def _by_source(rows):
        out = {}
        for r in rows:
            out.setdefault(r['source'], []).append(r)
        return out

    def _app_notes(self, now):
        notes, late = [], [r for r in now['rows'] if r['net'] is None and not r['missing']]
        if late:
            notes.append(f'Chưa tính {len(late)} lượt Google Play, tổng {num(sum(r["gross"] for r in late))}: Google chưa báo số tiền nhận về.')
        for cur in sorted({c for r in now['rows'] for c in r['missing']}):
            notes.append(f'Có {sum(cur in r["missing"] for r in now["rows"])} lượt trả bằng {html.escape(cur)} chưa tính. Nhập tỷ giá ở thẻ App.')
        return notes

    # ------------------------------------------------------------ app
    def _app_tab(self, a, b, key, today):
        e = html.escape
        now, was = self.money_totals(a, b), self.money_totals(*earlier(a, b, key))
        rows, known, counts = now['rows'], now['known'], self.app_counts()
        form = lambda *x, **k: self._post_form(x[0], 'app', a, b, key, *x[1:], **k)
        n = lambda kind: sum(r['units'] for r in rows if r['kind'] in kind)
        back = [r for r in rows if r['kind'] == 'refund']
        out = [tiles([('Tiền app nhận về', num(now['net']), *change(now['net'], was['net'])), ('Khách đã trả', num(now['gross']), 'Trước phần Google, Apple giữ lại', ''),
                      ('Đang dùng PRO', f'{counts["pro"]} người' if counts else 'Chưa rõ', f'{counts["trial"]} người đang dùng thử' if counts else 'Máy chủ app chưa trả lời', ''),
                      ('Mua mới, gia hạn', f'{n(("new", "once"))}, {n(("renew",))}', 'Lượt trong kỳ này', ''),
                      ('Hoàn tiền', f'{-sum(r["units"] for r in back)} lượt', f'{money(-sum(r["gross"] or 0 for r in back))}, đã trừ' if back else 'Không có', '')])]
        notes = self._app_notes(now)
        if notes:
            out.append('<div class="msg note">' + ''.join(f'<p>{x}</p>' for x in notes) + '</div>')
        body = ''
        for source, g in sorted(self._by_source(known).items(), key=lambda x: -sum(r['gross'] for r in x[1])):
            gross, net, times = sum(r['gross'] for r in g), sum(r['net'] for r in g), sum(r['units'] for r in g if r['units'] > 0)
            body += f'<tr><td>{e(source)}</td><td>{times or "–"}</td><td>{num(gross)}</td><td>{minus(gross - net) if gross != net else "–"}</td><td>{num(net)}</td></tr>'
        table = ('<table class="pl ap"><thead><tr><th></th><th>Lượt</th><th>Khách trả</th><th>Bị giữ lại</th><th>Nhận về</th></tr></thead><tbody>' + body
                 + f'<tr class="on"><td>Cộng</td><td>{sum(r["units"] for r in known if r["units"] > 0)}</td><td>{num(now["gross"])}</td><td>{minus(now["gross"] - now["net"])}</td><td>{num(now["net"])}</td></tr></tbody></table>'
                 '<small>Phần bị giữ lại gồm phí của Google, Apple và thuế họ thu của khách.</small>' if body else '<p class="none">Chưa có khoản nào trong kỳ này.</p>')
        plans = {}
        for r in known:
            if r['kind'] in ('new', 'renew'):
                p = plans.setdefault(r['plan'] or 0, [0, 0])
                p[0] += r['gross']
                p[1] += r['units']
        out.append(f'<div class="duo wd"><section class="card"><h2>Theo nguồn tiền</h2>{table}</section>'
                   + ranks('Gói PRO bán được', [(f'{k} tháng' if k else 'Gói khác', m, f'{c} lượt') for k, (m, c) in plans.items()], 'Chưa có lượt mua nào trong kỳ này.') + '</div>')

        with self.store.connect() as db:
            state = {s: self._setting(db, 'app_' + s) or {} for s in STORES}
            last = {'google': db.execute("SELECT MAX(day) FROM app_sales WHERE store='google'").fetchone()[0], 'apple': self._setting(db, 'apple_last')}
            hand = db.execute('SELECT * FROM app_income WHERE day BETWEEN ? AND ? ORDER BY day DESC, id DESC', (a.isoformat(), b.isoformat())).fetchall()
            rates = self.app_rates(db)
        sources, on = [], self.app_sources()
        about = {'google': 'Google công bố chậm 3 đến 7 ngày.', 'apple': 'Có số của hôm trước.'}
        for s, name in STORES.items():
            if s not in on:
                tag, text = '<span class="tag">Chưa nối</span>', f'{about[s]} Cần chạy <code>nhap-app.py {s}</code> trên máy chủ.'
            elif state[s].get('error'):
                tag, text = '<span class="tag stop">Có lỗi</span>', e(state[s]['error'])
            elif not state[s]:
                tag, text = '<span class="tag wait">Đang lấy số</span>', 'Lần đầu có thể mất vài phút.'
            else:
                tag, text = '<span class="tag good">Đang nối</span>', (f'{about[s]} ' + (f'Đang có đến {_day(last[s]):%d/%m}. ' if last[s] else 'Chưa có lượt bán nào. ') + f'Cập nhật {e(when(state[s]["at"]))}.')
            sources.append(f'<div class="src"><b>{name}</b><small>{text}</small>{tag}</div>')
        sources.append('<div class="src"><b>Quảng cáo AdMob, PRO bán trực tiếp</b><small>Ghi ở ô “Ghi khoản thu app”.</small><span class="tag">Nhập tay</span></div>')
        missing = sorted({c for r in rows for c in r['missing']} | set(rates))
        rate = ''.join(form('rate', 'Lưu', f'<input type="hidden" name="cur" value="{e(c)}"><label for="r{e(c)}">1 {e(c)} bằng bao nhiêu đồng</label><input id="r{e(c)}" name="rate" inputmode="numeric" autocomplete="off" required placeholder="Ví dụ 26.000" value="{rates.get(c, "")}">', cls='soft')
                       for c in missing)
        items = ''.join(f'<div class="dev"><div><b>{HAND[r["kind"]]}, {money(r["amount"])}</b><small>{_day(r["day"]):%d/%m/%Y}{", " + e(r["note"]) if r["note"] else ""}</small></div>'
                        + form('income-drop', 'Xóa', f'<input type="hidden" name="id" value="{r["id"]}">', 'Xóa khoản thu này?', 'soft') + '</div>' for r in hand)
        out.append('<div class="duo wd"><section class="card"><div class="bar"><h2>Nguồn số liệu</h2>' + (form('app-sync', 'Cập nhật ngay', cls='soft') if on else '') + f'</div><div>{"".join(sources)}</div>{rate}</section>'
                   '<section class="card"><h2>Ghi khoản thu app</h2>' + form('income', 'Lưu khoản thu', '<div class="f2">' + self._date('day', 'Ngày', today) + self._field('amount', 'Số tiền (đồng)', 'Ví dụ 449.000')
                                                                            + self._pick('kind', 'Loại', HAND) + self._field('note', 'Ghi chú', 'Không bắt buộc', False) + '</div>') + items + '</section></div>')
        return ''.join(out)

    # ------------------------------------------------------------ form parts
    @staticmethod
    def _date(name, title, day):
        return f'<div><label for="f-{name}">{title}</label><input id="f-{name}" type="date" name="{name}" value="{day}" max="{day}" required></div>'

    @staticmethod
    def _field(name, title, hint, need=True, value='', wide=False):
        numeric = ' inputmode="numeric"' if need else ' maxlength="120"'
        return f'<div{" class=w" if wide else ""}><label for="f-{name}">{title}</label><input id="f-{name}" name="{name}" autocomplete="off"{numeric}{" required" if need else ""} placeholder="{hint}" value="{html.escape(str(value))}"></div>'

    @staticmethod
    def _pick(name, title, options):
        return f'<div><label for="f-{name}">{title}</label><select id="f-{name}" name="{name}">' + ''.join(f'<option value="{k}">{v}</option>' for k, v in options.items()) + '</select></div>'

    # ------------------------------------------------------------ stock
    def _stock_tab(self, a, b, key, today):
        e, costs = html.escape, self.unit_costs()
        form = lambda *x, **k: self._post_form(x[0], 'kho', a, b, key, *x[1:], **k)
        since = today - timedelta(days=PACE_DAYS - 1)
        with self.store.connect() as db:
            left = self.stock_left(db)
            lots = db.execute('SELECT * FROM stock_lots ORDER BY day DESC, id DESC').fetchall()
            sold, first = db.execute("SELECT COALESCE(SUM(qty),0), MIN(substr(created_at,1,10)) FROM orders WHERE status IN ('paid','cod') AND fulfilment<>'cancelled' AND substr(created_at,1,10)>=?", (since.isoformat(),)).fetchone()
        have, cost = max(left or 0, 0), cost_on(costs, today)
        days = (today - _day(first)).days + 1 if first else PACE_DAYS
        pace = sold / days
        ends = today + timedelta(days=int(have / pace)) if pace and left is not None else None
        out = [tiles([('Còn bán được', 'Chưa đếm' if left is None else f'{have} bộ', f'<a href="{CHANNELS}">Đếm lại</a>', ''),
                      ('Tiền hàng trong kho', money(have * cost) if costs and left is not None else 'Chưa rõ', f'{have} bộ × {money(cost)}' if costs else 'Chưa có giá nhập', ''),
                      ('Bán mỗi ngày', f'{pace:.1f}'.replace('.', ',') + ' bộ', f'{sold} bộ trong {days} ngày qua', ''),
                      ('Đủ bán đến', 'Hết hàng' if left is not None and not have else f'khoảng {dm(ends)}' if ends and ends.year == today.year else f'khoảng {ends:%d/%m/%Y}' if ends else 'Chưa rõ',
                       'Nên nhập thêm hàng' if ends and (ends - today).days < 14 else 'Theo số bán mỗi ngày', 'down' if ends and (ends - today).days < 14 else '')])]
        # What is left is taken to be the newest goods: the oldest are sold first.
        rest, body, added = have, '', [r['id'] for r in lots if not r['counted']]
        for r in lots:
            here = min(rest, r['units'])
            rest -= here
            tax = f'VAT {VAT[str(r["vat_bps"])]}' + (', khấu trừ' if r['deduct'] else '') if r['vat_bps'] else 'Không có VAT'
            drop = form('lot-drop', 'Xóa', f'<input type="hidden" name="id" value="{r["id"]}">', 'Xóa lần nhập này?' + ('' if r['counted'] else f' Tồn kho sẽ trừ {r["units"]} bộ.'), 'soft') if r['counted'] or r['id'] == max(added) else ''
            body += (f'<tr><td><b>{_day(r["day"]):%d/%m/%Y}</b><small>{e(r["supplier"] or "Chưa ghi nơi bán")}</small></td><td>{r["units"]}</td><td>{money(r["price"])}<small>{tax}</small></td>'
                     f'<td class="hs">{money(r["units"] * r["price"])}</td><td><b>{here}</b></td><td>{drop}</td></tr>')
        table = ('<div class="scroll" tabindex="0" role="region" aria-label="Các lần nhập hàng"><table class="wide"><thead><tr><th>Ngày nhập</th><th>Số bộ</th><th>Giá một bộ</th><th class="hs">Tổng tiền</th><th>Còn</th><th></th></tr></thead><tbody>'
                 + body + '</tbody></table></div>' if body else '<p class="empty">Chưa ghi lần nhập nào. Hàng đang có cũng ghi được, nhớ đánh dấu ô “đã nằm trong tồn kho”.</p>')
        out.append('<div class="duo wd"><div class="col"><section class="list"><h2>Các lần nhập hàng</h2>' + table + '</section>'
                   '<section class="card"><h2>Giá vốn một bộ</h2>' + self._cost_form(costs, a, b, key) + '</section></div>'
                   '<section class="card"><h2>Nhập hàng mới</h2>' + form('lot', 'Nhập kho', '<div class="f2">' + self._date('day', 'Ngày nhập', today) + self._field('units', 'Số bộ', 'Ví dụ 50')
                                                                        + self._field('price', 'Giá một bộ, gồm thuế', 'Ví dụ 221.000', value=f'{lots[0]["price"] if lots else cost:,}'.replace(',', '.') if lots or cost else '') + self._pick('vat', 'Thuế VAT trong giá', VAT)
                                                                        + self._field('supplier', 'Nhà cung cấp', 'Tên, số hóa đơn nếu có', False, wide=True)
                                                                        + '<label class="check w"><input type="checkbox" name="deduct" value="1">Có hóa đơn, VAT được khấu trừ</label>'
                                                                        '<label class="check w"><input type="checkbox" name="counted" value="1">Hàng này đã nằm trong số tồn kho ở trên</label></div>'
                                                                        '<small>Tồn kho trên website và TikTok tự cộng thêm. Giá vốn tính bình quân giữa hàng cũ còn lại và hàng mới.</small>') + '</section></div>')
        return ''.join(out)

    # ------------------------------------------------------------ costs
    def _spend_tab(self, a, b, key, today):
        e = html.escape
        form = lambda *x, **k: self._post_form(x[0], 'chi', a, b, key, *x[1:], **k)
        now, was = self.money_totals(a, b), self.money_totals(*earlier(a, b, key))
        total, ads, orders = sum(now['cost'].values()), sum(r['amount'] for _, r in now['spent'] if r['kind'] == 'ads' and r['side'] == 'shop'), now['s']['orders']
        kinds = {}
        for _, r in now['spent']:
            k = kinds.setdefault(r['kind'], [0, 0])
            k[0] += r['amount']
            k[1] += 1
        out = [tiles([('Đã chi', money(total), change(total, sum(was['cost'].values()))[0], ''), ('Quảng cáo cửa hàng', money(ads), f'{round(ads * 100 / total)}% chi phí' if total else 'Chưa ghi khoản nào', ''),
                      ('Quảng cáo cho một đơn', money(ads // orders) if ads and orders else '0đ', f'{money(ads)} chia {orders} đơn', ''), ('Lãi sau chi phí', num(now['all']), 'Cửa hàng và app', '')])]
        body = ''
        for d, r in now['spent']:
            hidden = f'<input type="hidden" name="id" value="{r["id"]}">'
            acts = (form('spend-stop', 'Dừng lặp', hidden, 'Từ tháng sau không tính khoản này nữa?', 'soft') if r['monthly'] and not r['until'] else '') + form('spend-drop', 'Xóa', hidden, 'Xóa khoản này' + (' ở mọi tháng?' if r['monthly'] else '?'), 'soft')
            body += (f'<tr><td><b>{SPEND[r["kind"]]}</b><small>{d:%d/%m/%Y}{", mỗi tháng" if r["monthly"] else ""}{", " + e(r["note"]) if r["note"] else ""}</small></td><td class="hs">{SIDES[r["side"]]}</td>'
                     f'<td><b>{money(r["amount"])}</b></td><td><div class="acts">{acts}</div></td></tr>')
        out.append('<div class="duo wd"><div class="col"><section class="list"><h2>Các khoản đã chi</h2>' + ('<table class="wide wrap"><thead><tr><th>Khoản chi</th><th class="hs">Tính vào</th><th>Số tiền</th><th></th></tr></thead><tbody>'
                   + body + f'<tr class="on"><td>Tổng cộng</td><td class="hs"></td><td>{money(total)}</td><td></td></tr></tbody></table>' if body else '<p class="empty">Chưa ghi khoản nào trong kỳ này.</p>') + '</section>'
                   + (ranks('Chi vào việc gì', [(SPEND[k], m, f'{c} khoản') for k, (m, c) in kinds.items()]) if len(kinds) > 1 else '') + '</div>'
                   '<section class="card"><h2>Ghi khoản chi</h2>' + form('spend', 'Lưu khoản chi', '<div class="f2">' + self._date('day', 'Ngày', today) + self._field('amount', 'Số tiền (đồng)', 'Ví dụ 500.000') + self._pick('kind', 'Loại', SPEND)
                                                                         + self._pick('side', 'Tính vào', SIDES) + self._field('note', 'Ghi chú', 'Ví dụ quảng cáo Facebook tuần 4', False, wide=True)
                                                                         + '<label class="check w"><input type="checkbox" name="monthly" value="1">Lặp lại mỗi tháng</label></div>'
                                                                         '<small>Tiền nhập hàng, phí GHTK, phí sàn và hoa hồng KOL đã tự trừ, không ghi lại ở đây.</small>') + '</section></div>')
        return ''.join(out)

    # ------------------------------------------------------------ Excel
    def money_sheets(self, a, b):
        """Sheets after the two of the orders: result of the period, app income, costs, purchases."""
        now, costs = self.money_totals(a, b), self.unit_costs()
        s, cost = now['s'], now['cost']
        both = lambda name, x, y: [name, x, y, x + y]
        result = [['Khoản', 'Cửa hàng', 'App', 'Cộng'], both('Khách đã trả', s['total'], now['gross']), both('VAT trong giá bán', -s['vat'], 0), both('Phí GHTK', -s['ship'], 0),
                  both('Phí sàn, kho ứng dụng (phần app gồm cả thuế)', -s['fee'], now['net'] - now['gross']), both('Hoa hồng KOL', -s['kol'], 0), both('Tiền nhập hàng', -s['cost'], 0),
                  both('Chi phí khác', -cost['shop'], -cost['app']), both('Lãi' if costs else 'Còn lại, chưa trừ tiền nhập hàng', now['shop'], now['app'])]
        total = lambda rows, places: rows + [['Tổng cộng'] + [('sum', chr(65 + i), 2, len(rows), sum(r[i] or 0 for r in rows[1:])) if i in places else '' for i in range(1, len(rows[0]))]] if len(rows) > 1 else rows
        kind = {'new': 'Mua mới', 'renew': 'Gia hạn', 'once': 'Mua một lần', 'refund': 'Hoàn tiền', 'hand': 'Nhập tay'}
        app = [['Ngày', 'Nguồn', 'Loại', 'Gói (tháng)', 'Khách trả', 'Nhận về', 'Ghi chú']] + [
            [r['day'], r['source'], kind[r['kind']], r['plan'], *((r['gross'], r['net'], '') if r in now['known'] else ('', '', 'Chưa tính: ' + (f'chưa có tỷ giá {", ".join(r["missing"])}' if r['missing'] else 'Google chưa báo số nhận về')))] for r in now['rows']]
        spent = [['Ngày', 'Khoản chi', 'Tính vào', 'Số tiền', 'Ghi chú']] + [[d, SPEND[r['kind']], SIDES[r['side']], r['amount'], r['note'] or ''] for d, r in reversed(now['spent'])]
        with self.store.connect() as db:
            lots = db.execute('SELECT * FROM stock_lots WHERE day BETWEEN ? AND ? ORDER BY day, id', (a.isoformat(), b.isoformat())).fetchall()
        bought = [['Ngày nhập', 'Nhà cung cấp', 'Số bộ', 'Giá một bộ gồm thuế', 'VAT trong giá', 'Được khấu trừ', 'Tổng tiền']] + [
            [date.fromisoformat(r['day']), r['supplier'] or '', r['units'], r['price'], VAT[str(r['vat_bps'])], 'Có' if r['deduct'] else 'Không', r['units'] * r['price']] for r in lots]
        return [('Tổng hợp', (46, 16, 16, 16), result), ('Thu từ app', (12, 24, 14, 12, 16, 16, 40), total(app, (4, 5))),
                ('Chi phí khác', (12, 30, 14, 16, 40), total(spent, (3,))), ('Nhập hàng', (12, 34, 8, 20, 14, 14, 16), total(bought, (2, 6)))]
