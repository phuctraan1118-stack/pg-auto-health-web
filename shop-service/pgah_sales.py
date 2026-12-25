"""Revenue page of the shop admin and its Excel export (standard library only)."""
import html
import io
import re
import zipfile
from datetime import date, datetime, timedelta
from xml.sax.saxutils import escape

from pgah_admin import ADMIN, VN, money
from pgah_icons import icon

VOID = ('cancelled', 'returned')
MONTHS_FROM_DAYS = 62     # longer ranges are drawn by month


def _day(text):
    try:
        return date.fromisoformat(text or '')
    except ValueError:
        return None


def pick_range(query, today):
    """(first day, last day, preset key) from the query string; seven days by default."""
    first = today.replace(day=1)
    a, b = _day(query.get('from')), _day(query.get('to'))
    if a and b:
        return min(a, b), max(a, b), 'custom'
    if query.get('range') == 'month':
        return first, today, 'month'
    if query.get('range') == 'last':
        end = first - timedelta(days=1)
        return end.replace(day=1), end, 'last'
    if query.get('range') == 'year':
        return today.replace(month=1, day=1), today, 'year'
    return today - timedelta(days=6), today, 'week'


def dm(d):
    return d.strftime('%d/%m')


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

    def admin_sales_page(self, query):
        e = html.escape
        today = datetime.now(VN).date()
        a, b, key = pick_range(query, today)
        sales = self._sales(a, b)
        good = [x for x in sales if x[0]['fulfilment'] not in VOID]
        void = [x for x in sales if x[0]['fulfilment'] in VOID]
        total = sum(r['amount'] for r, _, _ in good)
        units = sum(r['qty'] for r, _, _ in good)
        vat = sum(r['vat_amount'] for r, _, _ in good)
        # A returned parcel still cost its shipping fee.
        ship = sum(r['ship_fee'] or 0 for r, _, _ in sales)
        kol = sum(c for _, _, c in good)
        span = f'{dm(a)} đến {dm(b)}' if a.year == b.year == today.year else f'{a:%d/%m/%Y} đến {b:%d/%m/%Y}'
        presets = (('week', '7 ngày'), ('month', 'Tháng này'), ('last', 'Tháng trước'), ('year', 'Năm nay'))
        out = ['<header><h1>Doanh thu</h1>'
               f'<a class="btn soft" href="{ADMIN}/sales.xlsx?from={a}&amp;to={b}">{icon("download", 20)}Tải Excel cho kế toán</a></header>',
               '<div class="filter"><div class="seg">' + ''.join(
                   f'<a href="{ADMIN}/sales?range={k}"{" aria-current=page" if k == key else ""}>{label}</a>'
                   for k, label in presets) + f'</div><form method="get" action="{ADMIN}/sales"><label for="d1">Từ</label>'
               f'<input id="d1" type="date" name="from" value="{a}" required><label for="d2">đến</label><input id="d2" type="date" name="to" value="{b}" required><button class="soft">Xem</button></form></div>']
        monthly = (b - a).days > MONTHS_FROM_DAYS
        label = (lambda d: d.strftime('%m/%Y')) if monthly else dm
        bars, d = {}, a
        while d <= b:
            bars.setdefault(label(d), 0)
            d += timedelta(days=1)
        for r, day, _ in good:
            bars[label(day)] += r['qty']
        out.append(f'<section class="navy"><small>Khách đã trả, {span}</small><p class="huge">{money(total)}</p><small>{units} bộ trong {len(good)} đơn, tính theo ngày khách trả tiền</small>'
                   + chart(list(bars.items()), 'tall') + '</section>')
        steps = [('Khách đã trả', total, 'Đã gồm VAT'), ('VAT trong đó', -vat, 'Phần thuế trong giá bán'),
                 ('Phí GHTK', -ship, 'Theo vận đơn tạo từ trang này'), ('Hoa hồng KOL', -kol, 'Gồm cả phần chưa đến kỳ trả')]
        rest = total - vat - ship - kol
        num = lambda n: money(n) if n >= 0 else '−' + money(-n)
        where = {'Website': 0, 'Website, qua KOL': 0, 'Zalo và điện thoại': 0}
        with self.store.connect() as db:
            typed = {r['code'] for r in db.execute("SELECT DISTINCT code FROM events WHERE kind='created_by_hand'")}
        for r, _, _ in good:
            where['Zalo và điện thoại' if r['code'] in typed else 'Website, qua KOL' if r['kol_code'] else 'Website'] += r['qty']
        most = max(where.values()) or 1
        out.append('<div class="home"><section class="card"><h2>Tiền thu được chia ra</h2><table class="sums"><tbody>' + ''.join(
            f'<tr><td>{t}<small>{note}</small></td><td>{num(n)}</td></tr>' for t, n, note in steps)
            + f'<tr class="on"><td><b>Còn lại</b><small>Chưa trừ giá nhập hàng và chi phí khác</small></td><td><b>{num(rest)}</b></td></tr></tbody></table></section>'
            '<section class="card"><h2>Bán được ở đâu</h2><div class="shares">' + ''.join(
                f'<div class="share"><span>{k}</span><i style="width:{n / most * 100:.1f}%"></i><b>{n} bộ</b></div>' for k, n in where.items())
            + '</div><small>Đơn TikTok Shop xem trên TikTok, chưa tính ở đây.</small></section></div>')
        with self.store.connect() as db:
            waiting, owed = db.execute("SELECT COUNT(*), COALESCE(SUM(amount),0) FROM orders WHERE status='cod' AND fulfilment IN ('new','shipped')").fetchone()
        if waiting:
            out.append(f'<div class="msg note">Chưa tính {waiting} đơn COD chưa giao xong, tổng {money(owed)}. Tiền tự vào đây khi GHTK báo đã giao.</div>')
        if void:
            out.append(f'<div class="msg note">Không tính {len(void)} đơn đã hủy hoặc trả hàng, tổng {money(sum(r["amount"] for r, _, _ in void))}. '
                       'Các đơn này nằm ở trang tính thứ hai trong tệp Excel.</div>')
        return self._shell('Doanh thu', ''.join(out), 'sales')

    def sales_xlsx(self, query):
        """(file name, bytes) for the chosen range."""
        a, b, _ = pick_range(query, datetime.now(VN).date())
        head = ['Mã đơn', 'Ngày trả tiền', 'Số bộ', 'Khách trả (gồm VAT)', 'Trước VAT', 'VAT', 'Cách trả', 'Phí GHTK', 'Mã KOL', 'Hoa hồng KOL', 'Tình trạng giao']
        state = {'new': 'Chưa gửi', 'shipped': 'Đang giao', 'done': 'Đã giao', 'cancelled': 'Đã hủy', 'returned': 'Trả hàng'}

        def sheet(items):
            rows = [head] + [[r['code'], day, r['qty'], r['amount'], r['amount'] - r['vat_amount'], r['vat_amount'],
                              {'momo': 'MoMo', 'cod': 'COD' if r['status'] == 'paid' else 'COD, chưa thu'}.get(r['method'], 'Chuyển khoản'), r['ship_fee'] or 0, r['kol_code'] or '', com,
                              state.get(r['fulfilment'], r['fulfilment'])] for r, day, com in items]
            if items:
                last = len(rows)
                rows.append(['Tổng cộng', ''] + [('sum', chr(65 + i), 2, last, sum(row[i] for row in rows[1:])) if i in (2, 3, 4, 5, 7, 9) else ''
                                                 for i in range(2, len(head))])
            return rows
        sales = self._sales(a, b)
        widths = (14, 14, 8, 20, 14, 12, 14, 12, 12, 14, 16)
        return f'doanh-thu-{a}-den-{b}.xlsx', xlsx([
            ('Đơn tính doanh thu', widths, sheet([x for x in sales if x[0]['fulfilment'] not in VOID])),
            ('Đơn hủy và trả hàng', widths, sheet([x for x in sales if x[0]['fulfilment'] in VOID]))])
