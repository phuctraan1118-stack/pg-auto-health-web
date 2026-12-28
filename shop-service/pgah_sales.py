"""Revenue page of the shop admin and its Excel export (standard library only)."""
import html
import io
import re
import zipfile
from datetime import date, datetime, timedelta
from urllib.parse import urlencode
from xml.sax.saxutils import escape

import pgah_pages
from pgah_admin import ADMIN, MARKETS, MARKET_SQL, VN, money, now_iso
from pgah_channels import whole
from pgah_icons import icon
from pgah_ttorder import kept

VOID = ('cancelled', 'returned')
MONTHS_FROM_DAYS = 62     # longer ranges are drawn by month


def _day(text):
    try:
        return date.fromisoformat(text or '')
    except ValueError:
        return None


def pick_range(query, today, usual='week'):
    """(first day, last day, preset key) from the query string, else the usual period: seven days or this month."""
    first = today.replace(day=1)
    a, b = _day(query.get('from')), _day(query.get('to'))
    if a and b:
        return min(a, b), max(a, b), 'custom'
    if query.get('range') == 'today':
        return today, today, 'today'
    if query.get('range') == 'month' or usual == 'month' and query.get('range') not in ('week', 'today', 'last', 'year'):
        return first, today, 'month'
    if query.get('range') == 'last':
        end = first - timedelta(days=1)
        return end.replace(day=1), end, 'last'
    if query.get('range') == 'year':
        return today.replace(month=1, day=1), today, 'year'
    return today - timedelta(days=6), today, 'week'


def dm(d):
    return d.strftime('%d/%m')


PRESETS = (('today', 'Hôm nay'), ('week', '7 ngày'), ('month', 'Tháng này'), ('last', 'Tháng trước'), ('year', 'Năm nay'))
DAYS = ('T2', 'T3', 'T4', 'T5', 'T6', 'T7', 'CN')
TOP = 5                   # places shown by name
MAX_COST = 100_000_000


def earlier(a, b, key):
    """The period to compare with: the same days of last month or last year, otherwise as many days just before."""
    if key == 'year':
        return a.replace(year=a.year - 1), b.replace(year=b.year - 1, day=min(b.day, 28) if b.month == 2 else b.day)
    if key in ('month', 'last'):
        end = a - timedelta(days=1)
        return end.replace(day=1), end if key == 'last' else end.replace(day=min(b.day, end.day))
    return a - (b - a) - timedelta(days=1), a - timedelta(days=1)


def cost_on(costs, day):
    """Purchase price of one unit on a day. Days before the first price use the first one."""
    return next((c for since, c in reversed(costs) if since <= day.isoformat()), costs[0][1]) if costs else 0


def slot(d, monthly):
    return d.replace(day=1) if monthly else d


def periods(a, b, monthly):
    """Every day, or the first day of every month, in [a, b]."""
    return list(dict.fromkeys(slot(a + timedelta(days=i), monthly) for i in range((b - a).days + 1)))


def short(n):
    return f'{n / 1e6:.1f}'.rstrip('0').rstrip('.').replace('.', ',') + ' tr' if n >= 1e6 else f'{n // 1000}k' if n else '0'


def axis(top):
    """(top of the scale, distance of its lines) for the largest amount."""
    top = top or 1
    step = next(s for p in range(5, 13) for s in (10 ** p, 2 * 10 ** p, 5 * 10 ** p) if top <= 4 * s)
    return -(-top // step) * step, step


def sold_at(r, typed):
    """Where an order came from; `typed` holds the codes entered by hand."""
    return 'TikTok Shop' if r['method'] == 'tiktok' else MARKETS[r['method']] if r['method'] in MARKETS else 'Zalo và điện thoại' if r['code'] in typed else 'Website, qua KOL' if r['kol_code'] else 'Website'


def money_chart(rows, monthly):
    """rows: [(first day, figures, money of the earlier period)]. Columns for now, a mark for the earlier period."""
    top, step = axis(max(max(f['total'], w) for _, f, w in rows))
    every, last = -(-len(rows) // 6), len(rows) - 1
    side = lambda i: 'l' if i * 6 < last else 'r' if i * 6 > last * 5 else ''
    name = lambda s: f'{s:%m/%Y}' if monthly else dm(s)
    cols = []
    for i, (s, f, w) in enumerate(rows):
        text = f'{name(s)}: {money(f["total"])}, {f["orders"]} đơn, {f["units"]} bộ'
        cols.append(f'<div class="{side(i)}" tabindex="0" aria-label="{text}. Kỳ trước {money(w)}"><span><b>{money(f["total"])}</b>{name(s)}, {f["orders"]} đơn, {f["units"]} bộ<br>Kỳ trước {money(w)}</span>'
                    f'<i style="height:{max(f["total"], 0) / top * 100:.1f}%"></i>' + (f'<u style="bottom:{w / top * 100:.1f}%"></u>' if w else '') + '</div>')
    return ('<div class="graph"><div class="ys" aria-hidden="true">' + ''.join(f'<em style="bottom:{v / top * 100:.1f}%">{short(v)}</em>' for v in range(0, top + 1, step))
            + f'</div><div class="cols">{"".join(cols)}</div><div class="xs" aria-hidden="true">' + ''.join(f'<span>{name(s) if i % every == 0 else ""}</span>' for i, (s, _, _) in enumerate(rows)) + '</div></div>')


def xlsx(sheets):
    """sheets: [(name, widths, rows)]; cells are str, int, date or ('sum', column letter, first row, last row, value)."""
    def cell(ref, v, bold):
        if v is None or v == '':
            return ''
        if isinstance(v, tuple):
            _, col, a, b, value = v
            return f'<c r="{ref}" s="4"><f>SUM({col}{a}:{col}{b})</f><v>{value}</v></c>'
        if isinstance(v, date):
            return f'<c r="{ref}" s="2"><v>{(v - date(1899, 12, 30)).days}</v></c>'
        if isinstance(v, int):
            return f'<c r="{ref}" s="{4 if bold else 1}"><v>{v}</v></c>'
        text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', '', str(v))
        return f'<c r="{ref}" t="inlineStr" s="{3 if bold else 0}"><is><t xml:space="preserve">{escape(text)}</t></is></c>'
    ns = 'xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main"'
    rel = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'
    head = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
        z.writestr('[Content_Types].xml', head + '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
                   '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="xml" ContentType="application/xml"/>'
                   '<Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>'
                   '<Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>'
                   + ''.join(f'<Override PartName="/xl/worksheets/sheet{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
                             for i in range(1, len(sheets) + 1)) + '</Types>')
        z.writestr('_rels/.rels', head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
                   f'<Relationship Id="rId1" Type="{rel}/officeDocument" Target="xl/workbook.xml"/></Relationships>')
        z.writestr('xl/workbook.xml', head + f'<workbook {ns} xmlns:r="{rel}"><sheets>' + ''.join(
            f'<sheet name="{escape(n)}" sheetId="{i}" r:id="rId{i}"/>' for i, (n, _, _) in enumerate(sheets, 1)) + '</sheets></workbook>')
        z.writestr('xl/_rels/workbook.xml.rels', head + '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">' + ''.join(
            f'<Relationship Id="rId{i}" Type="{rel}/worksheet" Target="worksheets/sheet{i}.xml"/>' for i in range(1, len(sheets) + 1))
            + f'<Relationship Id="rId{len(sheets) + 1}" Type="{rel}/styles" Target="styles.xml"/></Relationships>')
        # styles: 0 text, 1 money, 2 date, 3 bold text, 4 bold money
        z.writestr('xl/styles.xml', head + f'<styleSheet {ns}><numFmts count="1"><numFmt numFmtId="164" formatCode="dd/mm/yyyy"/></numFmts>'
                   '<fonts count="2"><font><sz val="11"/><name val="Arial"/></font><font><b/><sz val="11"/><name val="Arial"/></font></fonts>'
                   '<fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>'
                   '<borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>'
                   '<cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs><cellXfs count="5">'
                   + ''.join(f'<xf numFmtId="{n}" fontId="{f}" fillId="0" borderId="0" xfId="0" applyNumberFormat="1" applyFont="1"/>'
                             for n, f in ((0, 0), (3, 0), (164, 0), (0, 1), (3, 1))) + '</cellXfs>'
                   '<cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles></styleSheet>')
        for i, (_, widths, rows) in enumerate(sheets, 1):
            body = ''.join(f'<row r="{r}">' + ''.join(cell(f'{chr(65 + c)}{r}', v, r == 1 or row[0] == 'Tổng cộng') for c, v in enumerate(row)) + '</row>'
                           for r, row in enumerate(rows, 1))
            z.writestr(f'xl/worksheets/sheet{i}.xml', head + f'<worksheet {ns}><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" '
                       'activePane="bottomLeft" state="frozen"/></sheetView></sheetViews><cols>' + ''.join(
                           f'<col min="{c}" max="{c}" width="{w}" customWidth="1"/>' for c, w in enumerate(widths, 1)) + f'</cols><sheetData>{body}</sheetData></worksheet>')
    return buf.getvalue()


def chart(bars, cls=''):
    """Column chart on the dark panel. bars: [(label, units)]"""
    top, last = max(n for _, n in bars) or 1, len(bars) - 1
    side = lambda i: 'l' if i * 6 < last else 'r' if i * 6 > last * 5 else ''
    return (f'<div class="plot {cls}">' + ''.join(
        f'<div class="{side(i)}" tabindex="0" aria-label="{k}: {n} bộ"><span>{k}: {n} bộ</span><i style="height:{n / top * 100:.1f}%"></i></div>' for i, (k, n) in enumerate(bars))
        + f'</div><div class="days" aria-hidden="true"><span>{bars[0][0]}</span><span>Số bộ bán được, cao nhất {max(n for _, n in bars)}</span><span>{bars[-1][0]}</span></div>')


class SalesMixin:
    """Needs store, kol_ledger and _shell from App."""

    def _sales(self, a, b):
        """Paid orders with a payment date in [a, b], and COD parcels that came back; each is (row, day, commission)."""
        out = []
        with self.store.connect() as db:
            rows = db.execute("SELECT * FROM orders WHERE (status='paid' OR (status='cod' AND fulfilment='returned')) AND substr(COALESCE(paid_at,created_at),1,10) BETWEEN ? AND ?"
                              ' ORDER BY COALESCE(paid_at,created_at), code', (a.isoformat(), b.isoformat())).fetchall()
            commission = {}
            for code in {r['kol_code'] for r in rows if r['kol_code']}:
                commission.update({i['code']: i['commission'] for i in self.kol_ledger(db, code)[0]})
        for r in rows:
            out.append((r, date.fromisoformat((r['paid_at'] or r['created_at'])[:10]), commission.get(r['code'], 0)))
        return out

    def unit_costs(self):
        """[[first day, purchase price of one unit]], oldest first; empty until the owner enters one."""
        with self.store.connect() as db:
            return self._setting(db, 'unit_costs') or []

    def sales_cost_action(self, form):
        """Save or drop a purchase price. Returns the message to show."""
        day = _day(form.get('since'))
        cost = whole(form.get('cost'), 1, MAX_COST)
        if day is None:
            return 'Chọn ngày áp dụng giá nhập.'
        if cost is None and form.get('drop') != '1':
            return f'Nhập giá nhập một bộ, từ 1đ đến {money(MAX_COST)}.'
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            costs = [x for x in self._setting(db, 'unit_costs') or [] if x[0] != day.isoformat()]
            if form.get('drop') != '1':
                costs = sorted(costs + [[day.isoformat(), cost]])
            self._keep(db, 'unit_costs', costs)
            self.store.event(db, None, 'unit_costs', costs)
        return 'Đã xóa giá nhập này.' if form.get('drop') == '1' else f'Đã lưu giá nhập {money(cost)} một bộ.'

    def _figures(self, sales, costs):
        """Totals of a list from _sales()."""
        good = [x for x in sales if x[0]['fulfilment'] not in VOID]
        f = {'total': sum(r['amount'] for r, _, _ in good), 'units': sum(r['qty'] for r, _, _ in good), 'orders': len(good),
             'vat': sum(r['vat_amount'] for r, _, _ in good), 'kol': sum(c for _, _, c in good),
             'ship': sum(r['ship_fee'] or 0 for r, _, _ in sales),       # a returned parcel still cost its fee
             'fee': sum(kept(r) for r, _, _ in good),
             'cost': sum(r['qty'] * cost_on(costs, day) for r, day, _ in good)}
        f['rest'] = f['total'] - f['vat'] - f['ship'] - f['kol'] - f['fee'] - f['cost']
        f['each'] = f['total'] // f['orders'] if good else 0
        return f

    def admin_sales_page(self, query):
        e = html.escape
        today = datetime.now(VN).date()
        a, b, key = pick_range(query, today, 'month' if query.get('t') else 'week')
        pa, pb = earlier(a, b, key)
        sales, old = self._sales(a, b), self._sales(pa, pb)
        good = [x for x in sales if x[0]['fulfilment'] not in VOID]
        void = [x for x in sales if x[0]['fulfilment'] in VOID]
        costs = self.unit_costs()
        now, was = self._figures(sales, costs), self._figures(old, costs)
        rest = 'Lãi' if costs else 'Còn lại'
        num = lambda n: money(n) if n >= 0 else '−' + money(-n)

        typed = self.typed_codes()
        with self.store.connect() as db:
            placed = [r for r in db.execute("SELECT code, status, amount, fulfilment FROM orders WHERE substr(created_at,1,10) BETWEEN ? AND ?", (a.isoformat(), b.isoformat())) if r['code'] not in typed]
            unknown = db.execute(f"SELECT COUNT(*) FROM orders WHERE status='paid' AND method IN {MARKET_SQL} AND channel_income IS NULL AND fulfilment NOT IN ('cancelled','returned')").fetchone()[0]
            selling = {r['method']: r['n'] for r in db.execute(f"SELECT method, COUNT(*) AS n FROM orders WHERE status='cod' AND method IN {MARKET_SQL} AND fulfilment IN ('new','shipped') GROUP BY method")}
            waiting, owed = db.execute(f"SELECT COUNT(*), COALESCE(SUM(amount),0) FROM orders WHERE status='cod' AND method NOT IN {MARKET_SQL} AND fulfilment IN ('new','shipped')").fetchone()
            kols = {k['code']: k['name'] for k in db.execute('SELECT code, name FROM kols WHERE code IS NOT NULL')}

        out = [self.money_head(query, 'shop', a, b, key)]

        def tile(title, k, show):
            x, y = now[k], was[k]
            if y <= 0:
                note = f'<small>Kỳ trước {show(y)}</small>' if was['orders'] else '<small>Kỳ trước chưa có</small>'
            else:
                p = round((x - y) * 100 / y)
                note = f'<small class="{"up" if p > 0 else "down" if p < 0 else ""}">' + (f'{"Tăng" if p > 0 else "Giảm"} {abs(p)}%' if p else 'Bằng kỳ trước') + f'<span>Kỳ trước {show(y)}</span></small>'
            return f'<div><span>{title}</span><b>{show(x)}</b>{note}</div>'
        out.append('<section class="card tiles">' + tile('Khách đã trả', 'total', num) + tile('Lãi' if costs else 'Còn lại sau các khoản trừ', 'rest', num)
                   + tile('Số đơn', 'orders', str) + tile('Số bộ', 'units', str) + tile('Trung bình một đơn', 'each', num) + '</section>')
        notes = []
        if waiting:
            notes.append(f'Chưa tính {waiting} đơn COD chưa giao xong, tổng {money(owed)}. Tiền tự vào đây khi GHTK báo đã giao.')
        if unknown:
            notes.append(f'{unknown} đơn sàn chưa có số tiền sàn trả về, nên phí sàn ở đây còn thiếu. Nhập ở trang từng đơn.')
        for method, n in sorted(selling.items(), reverse=True):
            notes.append(f'Chưa tính {n} đơn {MARKETS[method]} chưa giao xong. Tiền vào đây khi bấm Khách đã nhận hàng ở trang đơn.')
        if void:
            notes.append(f'Không tính {len(void)} đơn đã hủy hoặc trả hàng, tổng {money(sum(r["amount"] for r, _, _ in void))}. '
                         'Các đơn này nằm ở trang tính thứ hai trong tệp Excel.')
        if notes:
            out.append('<div class="msg note">' + ''.join(f'<p>{x}</p>' for x in notes) + '</div>')

        # By day, or by month for a long range. The earlier period lines up by position: first day with first day.
        monthly = (b - a).days > MONTHS_FROM_DAYS
        slots, before = periods(a, b, monthly), periods(pa, pb, monthly)
        by = {s: [x for x in sales if slot(x[1], monthly) == s] for s in slots}
        olds = {s: self._figures([x for x in old if slot(x[1], monthly) == s], costs)['total'] for s in before}
        rows = [(s, self._figures(by[s], costs), olds.get(before[i], 0) if i < len(before) else 0) for i, s in enumerate(slots)]
        unit = 'tháng' if monthly else 'ngày'
        key_html = '<div class="key"><span><i></i>Kỳ này</span><span><i class="was"></i>Kỳ trước</span></div>' if was['total'] else ''
        if len(rows) > 1:
            out.append(f'<section class="card"><div class="bar"><h2>Tiền thu theo {unit}</h2>{key_html}</div>{money_chart(rows, monthly)}</section>')

        steps = [('Khách đã trả', now['total'], 'Đã gồm VAT'), ('VAT trong đó', -now['vat'], 'Phần thuế trong giá bán'),
                 ('Phí GHTK', -now['ship'], 'Theo vận đơn tạo từ trang này'), ('Hoa hồng KOL', -now['kol'], 'Gồm cả phần chưa đến kỳ trả')]
        for method, site in MARKETS.items():
            fee = sum(kept(r) for r, _, _ in good if r['method'] == method)
            if fee:
                steps.append((f'Phí {site}', -fee, f'Phần {site} giữ lại, theo số ước tính lúc nhập đơn'))
        if costs:
            steps.append(('Tiền nhập hàng', -now['cost'], f'{now["units"]} bộ đã bán'))
        split = ('<section class="card"><h2>Tiền thu được chia ra</h2><table class="sums"><tbody>' + ''.join(
            f'<tr><td>{t}<small>{note}</small></td><td>{num(n)}</td></tr>' for t, n, note in steps)
            + f'<tr class="on"><td><b>{rest}</b><small>{"Chưa trừ các khoản ở thẻ Chi phí" if costs else "Chưa trừ giá nhập hàng và chi phí khác"}</small></td><td><b>{num(now["rest"])}</b></td></tr></tbody></table>'
            + f'<small><a href="{ADMIN}/sales?t=kho">{"Đổi giá nhập" if costs else "Nhập giá nhập một bộ để tính lãi"}</a></small></section>')

        def shares(title, groups, empty, note=''):
            """groups: {name: [rows]}, largest first."""
            full = now['total'] or 1
            items = sorted(((sum(r['amount'] for r in g), len(g), k) for k, g in groups.items() if g), key=lambda x: (-x[0], x[2]))
            rest = items[TOP:]
            if len(rest) > 1:
                items = items[:TOP] + [(sum(x[0] for x in rest), sum(x[1] for x in rest), f'{len(rest)} nơi khác')]
            return (f'<section class="card"><h2>{title}</h2>' + ('<div class="ranks">' + ''.join(
                f'<div class="rank"><span>{e(k)}</span><b>{money(m)}</b><i><i style="width:{m / items[0][0] * 100:.1f}%"></i></i><small>{n} đơn, {round(m * 100 / full)}%</small></div>'
                for m, n, k in items) + '</div>' if items else f'<p class="none">{empty}</p>') + (f'<small>{note}</small>' if note else '') + '</section>')

        def group(name):
            g = {}
            for r, _, _ in good:
                g.setdefault(name(r), []).append(r)
            return g
        where = group(lambda r: sold_at(r, typed))
        pay = group(lambda r: {'momo': 'MoMo', 'cod': 'Thu khi giao (COD)', 'tiktok': 'TikTok thu hộ', 'shopee': 'Shopee thu hộ'}.get(r['method'], 'Chuyển khoản'))
        paid = [r for r in placed if r['status'] in ('paid', 'cod')]
        left = [r for r in placed if r['status'] not in ('paid', 'cod')]
        web = ('<section class="card"><h2>Khách đặt trên website</h2>' + (
            f'<p><b class="mid">{round(len(paid) * 100 / len(placed))}%</b> khách đặt xong có trả tiền</p>'
            f'<div class="meter" aria-hidden="true"><i style="width:{len(paid) * 100 / len(placed):.1f}%"></i></div>'
            f'<dl><dt>Đã đặt</dt><dd>{len(placed)} đơn</dd><dt>Đã trả tiền</dt><dd>{len(paid)} đơn</dd><dt>Chưa trả hoặc bỏ dở</dt><dd>{len(left)} đơn, {money(sum(r["amount"] for r in left))}</dd></dl>'
            if placed else '<p class="none">Chưa có khách đặt trong kỳ này.</p>') + '</section>')
        none = 'Chưa có đơn nào trong kỳ này.'
        out.append('<div class="duo">' + split + shares('Bán được ở đâu', where, none, 'Đơn TikTok và Shopee chỉ tính khi đã có trong trang này và khách đã nhận hàng.') + '</div>')
        out.append('<div class="three">' + web + shares('Cách khách trả tiền', pay, none) + shares('Tỉnh, thành mua nhiều', group(lambda r: r['province'] or 'Chưa rõ'), none) + '</div>')

        coms = {}
        for r, _, c in good:
            if r['kol_code']:
                k = coms.setdefault(r['kol_code'], [0, 0, 0, 0])
                for i, v in enumerate((1, r['qty'], r['amount'], c)):
                    k[i] += v
        if coms:
            out.append('<section class="list"><h2>KOL bán được</h2><table class="wide"><thead><tr><th>KOL</th><th>Đơn</th><th>Bộ</th><th>Khách đã trả</th><th>Hoa hồng</th></tr></thead><tbody>' + ''.join(
                f'<tr><td><b>{e(kols.get(c, c))}</b><small>Mã {e(c)}</small></td><td>{n}</td><td>{q}</td><td>{money(m)}</td><td>{money(k)}</td></tr>'
                for c, (n, q, m, k) in sorted(coms.items(), key=lambda x: -x[1][2])) + '</tbody></table></section>')
        full = [x for x in reversed(rows) if x[1]['orders'] or x[1]['ship']]
        if full:
            line = lambda name, f, cls='': (f'<tr{cls}><td>{name}</td><td>{f["orders"]}</td><td>{f["units"]}</td><td><b>{num(f["total"])}</b></td><td class="hs">{num(-f["vat"])}</td><td class="hs">{num(-f["ship"])}</td>'
                                            f'<td class="hs">{num(-f["kol"])}</td>' + (f'<td class="hs">{num(-f["fee"])}</td>' if now['fee'] else '') + (f'<td class="hs">{num(-f["cost"])}</td>' if costs else '') + f'<td><b>{num(f["rest"])}</b></td></tr>')
            out.append(f'<section class="list"><h2>Chi tiết từng {unit}</h2><div class="scroll" tabindex="0" role="region" aria-label="Chi tiết từng {unit}"><table class="wide"><thead><tr><th>{unit.capitalize()}</th><th>Đơn</th><th>Bộ</th><th>Khách đã trả</th><th class="hs">VAT</th><th class="hs">Phí GHTK</th><th class="hs">Hoa hồng</th>{"<th class=hs>Phí sàn</th>" if now["fee"] else ""}{"<th class=hs>Tiền nhập</th>" if costs else ""}<th>{rest}</th></tr></thead><tbody>'
                       + ''.join(line(f'{s:%m/%Y}' if monthly else f'{DAYS[s.weekday()]}, {dm(s)}', f) for s, f, _ in full) + line('Tổng cộng', now, ' class="on"') + '</tbody></table></div></section>')
        out += [self._channel_table(sales, costs, typed), self._order_table(sales, costs, typed, query, a, b, key)]
        return self._shell('Doanh thu', ''.join(out), 'sales')

    def typed_codes(self):
        """Codes of the orders entered by hand."""
        with self.store.connect() as db:
            return {r['code'] for r in db.execute("SELECT DISTINCT code FROM events WHERE kind='created_by_hand'")}

    def _channel_table(self, sales, costs, typed):
        """What each place of sale leaves, and what that is for one kit."""
        groups = {}
        for x in sales:
            groups.setdefault(sold_at(x[0], typed), []).append(x)
        if not groups:
            return ''
        num = lambda n: money(n) if n >= 0 else '−' + money(-n)
        rows = sorted(((k, self._figures(g, costs)) for k, g in groups.items()), key=lambda x: -x[1]['rest'])
        name = 'Lãi' if costs else 'Còn lại'
        return (f'<section class="list"><h2>{name} theo nơi bán</h2><table class="wide"><thead><tr><th>Bán ở</th><th class="hs">Đơn</th><th>Bộ</th><th>Khách đã trả</th><th>{name}</th><th class="hs">Một bộ</th></tr></thead><tbody>' + ''.join(
            f'<tr><td><b>{k}</b></td><td class="hs">{f["orders"]}</td><td>{f["units"]}</td><td>{num(f["total"])}</td><td class="{"gain" if f["rest"] >= 0 else "bad"}">{num(f["rest"])}</td><td class="hs">{num(f["rest"] // f["units"]) if f["units"] else "–"}</td></tr>'
            for k, f in rows) + '</tbody></table></section>')

    def _order_table(self, sales, costs, typed, query, a, b, key):
        """Every order of the period with what is taken off it, newest first. A cancelled one shows only when it cost something."""
        sales = [x for x in sales if x[0]['fulfilment'] not in VOID or x[0]['ship_fee']]
        if not sales:
            return ''
        e = html.escape
        num = lambda n: money(n) if n >= 0 else '−' + money(-n)
        minus = lambda n: num(-n) if n else '0đ'
        shown, page = pgah_pages.cut(sales[::-1], query)
        body = ''
        for r, day, com in shown:
            f, market = self._figures([(r, day, com)], costs), r['method'] in MARKETS
            state = {'returned': ', trả hàng', 'cancelled': ', đã hủy'}.get(r['fulfilment'], '')
            ship = 'chưa có' if not market and r['ship_fee'] is None else minus(f['ship'])
            fee = 'chưa có' if market and r['channel_income'] is None else minus(f['fee'] + f['kol'])
            body += (f'<tr><td><a href="{ADMIN}?open={e(r["code"])}"><b>{e(r["code"])}</b></a><small>{dm(day)}, {r["qty"]} bộ{state}</small></td><td>{e(sold_at(r, typed))}</td>'
                     f'<td>{num(f["total"])}</td><td class="hs">{minus(f["vat"])}</td><td class="hs">{ship}</td><td class="hs">{fee}</td>'
                     + (f'<td class="hs">{minus(f["cost"])}</td>' if costs else '') + f'<td class="{"gain" if f["rest"] >= 0 else "bad"}">{num(f["rest"])}</td></tr>')
        where = {'t': 'shop', **({'range': key} if key != 'custom' else {'from': a, 'to': b})}
        name = 'Lãi' if costs else 'Còn lại'
        return (f'<section class="list" id="don"><h2>{name} từng đơn</h2><div class="scroll" tabindex="0" role="region" aria-label="{name} từng đơn"><table class="wide each"><thead><tr><th>Đơn</th><th>Bán ở</th><th>Khách trả</th><th class="hs">VAT</th>'
                f'<th class="hs">Phí GHTK</th><th class="hs">Phí sàn, KOL</th>{"<th class=hs>Tiền nhập</th>" if costs else ""}<th>{name}</th></tr></thead><tbody>{body}</tbody></table></div>'
                + pgah_pages.bar(page, len(sales), 'đơn', lambda n: f'{ADMIN}/sales?{urlencode({**where, "page": n})}#don')
                + '<p class="tail">Đơn ghi “chưa có” phí thì lãi còn giảm khi có phí.</p></section>')

    @staticmethod
    def _cost_form(costs, a, b, key):
        """The purchase price of one unit; each price counts from its own day, so old months keep theirs."""
        e = html.escape
        back = f'<input type="hidden" name="t" value="kho"><input type="hidden" name="range" value="{key}">' + (f'<input type="hidden" name="from" value="{a}"><input type="hidden" name="to" value="{b}">' if key == 'custom' else '')
        today = datetime.now(VN).date()
        field = '<label for="cost">Giá nhập một bộ (đồng)</label><input id="cost" name="cost" inputmode="numeric" autocomplete="off" required placeholder="Ví dụ 180.000">'
        hint = '<small>Tính cả hộp, tem và phí nhập về nếu có. Nếu hàng nhập có hóa đơn VAT được khấu trừ, nhập giá chưa VAT. Nhập hàng mới ở ô Nhập hàng thì giá vốn tự đổi.</small>'
        if not costs:
            return (f'<div class="folds"><form class="cost" method="post" action="{ADMIN}/sales/cost">{back}<input type="hidden" name="since" value="{today}">'
                    f'{field}{hint}<button class="soft">Lưu và tính lãi</button></form></div>')
        items = ''.join(f'<div class="bar"><span>{"Từ đầu" if i == 0 else f"Từ {_day(since):%d/%m/%Y}"}: <b>{money(c)}</b></span><form method="post" action="{ADMIN}/sales/cost" data-confirm="Xóa giá nhập này?">{back}'
                        f'<input type="hidden" name="since" value="{e(since)}"><input type="hidden" name="drop" value="1"><button class="soft">Xóa</button></form></div>' for i, (since, c) in enumerate(costs))
        return (f'<div class="folds"><details><summary>Giá nhập một bộ: {money(cost_on(costs, today))}</summary><div class="costs">{items}</div>'
                f'<form class="cost" method="post" action="{ADMIN}/sales/cost">{back}{field}<label for="since">Áp dụng cho đơn từ ngày</label><input id="since" type="date" name="since" value="{today}" required>'
                f'{hint}<button class="soft">Lưu giá mới</button></form></details></div>')

    def sales_xlsx(self, query):
        """(file name, bytes) for the chosen range."""
        a, b, _ = pick_range(query, datetime.now(VN).date())
        head = ['Mã đơn', 'Ngày trả tiền', 'Số bộ', 'Khách trả (gồm VAT)', 'Trước VAT', 'VAT', 'Cách trả', 'Phí GHTK', 'Phí sàn', 'Mã KOL', 'Hoa hồng KOL', 'Tình trạng giao']
        state = {'new': 'Chưa gửi', 'shipped': 'Đang giao', 'done': 'Đã giao', 'cancelled': 'Đã hủy', 'returned': 'Trả hàng'}

        costs = self.unit_costs()

        def sheet(items, profit=False):
            def extra(r, day, com):
                cost = r['qty'] * cost_on(costs, day)
                return [cost, r['amount'] - r['vat_amount'] - (r['ship_fee'] or 0) - kept(r) - com - cost] if profit else []
            rows = [head + (['Tiền nhập hàng', 'Lãi'] if profit else [])] + [[r['code'], day, r['qty'], r['amount'], r['amount'] - r['vat_amount'], r['vat_amount'],
                              {'momo': 'MoMo', 'cod': 'COD' if r['status'] == 'paid' else 'COD, chưa thu', 'tiktok': 'TikTok Shop', 'shopee': 'Shopee'}.get(r['method'], 'Chuyển khoản'), r['ship_fee'] or 0, kept(r), r['kol_code'] or '', com,
                              state.get(r['fulfilment'], r['fulfilment'])] + extra(r, day, com) for r, day, com in items]
            if items:
                last = len(rows)
                rows.append(['Tổng cộng', ''] + [('sum', chr(65 + i), 2, last, sum(row[i] for row in rows[1:])) if i in (2, 3, 4, 5, 7, 8, 10, 12, 13) else ''
                                                 for i in range(2, len(rows[0]))])
            return rows
        sales = self._sales(a, b)
        widths = (14, 14, 8, 20, 14, 12, 14, 12, 12, 12, 14, 16, 16, 14)
        return f'doanh-thu-{a}-den-{b}.xlsx', xlsx([
            ('Đơn tính doanh thu', widths, sheet([x for x in sales if x[0]['fulfilment'] not in VOID], bool(costs))),
            ('Đơn hủy và trả hàng', widths, sheet([x for x in sales if x[0]['fulfilment'] in VOID])), *self.money_sheets(a, b)])
