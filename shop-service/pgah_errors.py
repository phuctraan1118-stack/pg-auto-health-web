"""Connection failures sent from the app (/api/shop/admin/errors).

The reports live in the app's own API service, see pgah_users.py for the link between the two machines.
A worker asks for new ones every minute, keeps their number for the menu and tells the owner on Telegram.
Telegram messages never name the sender.
"""
import html
import logging
import re
import threading
from urllib.parse import quote, urlencode

import pgah_pages
from pgah_admin import ADMIN, now_iso
from pgah_icons import icon
from pgah_telegram import TelegramError
from pgah_users import USERS, AppApiError, _at, call

log = logging.getLogger('pgah-shop.errors')
ERRORS = ADMIN + '/errors'
API = '/v1/admin/error-reports'
POLL_SECONDS = 60
EACH = 5                                    # reports told one by one in a round; the others as a number
CODE = re.compile(r'[2-9A-HJKMNP-Z]{3}-[2-9A-HJKMNP-Z]{3}')
TABS = (('', 'Tất cả', 'all'), ('new', 'Mới', 'new'), ('working', 'Đang xem', 'working'), ('done', 'Đã sửa', 'done'))
STATES = {'new': ('wait', 'Mới'), 'working': ('go', 'Đang xem'), 'done': ('good', 'Đã sửa')}
SYSTEMS = {'android': 'Android', 'ios': 'iPhone'}
TEXTS = {'NOT_FOUND': 'Máy chủ app chưa cài phần nhận báo lỗi.', 'REPORT_NOT_FOUND': 'Không còn báo lỗi này.'}


def _call(cfg, path='', body=None):
    return call(cfg, path, body, API, TEXTS)


def _first(error):
    """The first sentence: the app's message goes on with advice to the driver."""
    return (error.strip().splitlines() or ['Không rõ lỗi'])[0]


def _adapter(r):
    return ', '.join(x for x in (r['adapter'], r['link']) if x) or 'Không rõ'


def report_text(r):
    return '\n'.join([f'Báo lỗi mới từ app: {r["code"]}', _first(r['error'])[:300], f'Xe: {r["vehicle"] or "chưa khai"}',
                      f'Bộ OBD: {_adapter(r)}', f'App: {SYSTEMS.get(r["platform"], r["platform"])} {r["app"]}'])


def log_file(r):
    """Everything about one report as text, for copying or a file."""
    head = (('Mã báo lỗi', r['code']), ('Lúc bị lỗi', _at(r['seenAt'])), ('Xe', r['vehicle']), ('Bộ OBD', _adapter(r)), ('Điện thoại', r['phone']),
            ('Hệ điều hành', r['os']), ('Phiên bản app', r['app']), ('Ghi chú của khách', r['note']), ('Lỗi', r['error']))
    return '\n'.join(f'{k}: {v}' for k, v in head if v) + '\n\n' + r['log'].rstrip() + '\n'


class ErrorsMixin:
    """Needs cfg, store, telegram_send and _shell from App."""

    def _errors_setting(self, key):
        with self.store.connect() as db:
            row = db.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
        return int(row['value']) if row and row['value'].isdigit() else 0

    def _errors_keep(self, key, value):
        with self.store.connect() as db:
            db.execute('INSERT OR REPLACE INTO settings(key,value,at) VALUES(?,?,?)', (key, str(value), now_iso()))

    def errors_new(self):
        return self._errors_setting('errors_new') if self.cfg.app_api_ready else 0

    def start_errors(self):
        if not self.cfg.app_api_ready:
            return

        def loop():
            while True:
                try:
                    self.errors_once()
                except (AppApiError, TelegramError) as exc:
                    log.warning('error reports: %s', exc)
                except Exception:
                    log.exception('error reports worker failed')
                threading.Event().wait(POLL_SECONDS)
        threading.Thread(target=loop, daemon=True).start()

    def errors_once(self):
        """Tell every report once. One whose message failed is told in a later round."""
        last = self._errors_setting('errors_last')
        data = _call(self.cfg, f'?after={last}')
        self._errors_keep('errors_new', data['counts']['new'])
        if data['last'] < last:                     # the app's database was put back to an older one
            return self._errors_keep('errors_last', data['last'])
        rows = data['reports']
        if self.cfg.tg_ready:
            for r in rows[:EACH]:
                self.telegram_send(report_text(r), '/errors?open=' + r['code'])
                self._errors_keep('errors_last', r['seq'])
            if len(rows) > EACH:
                self.telegram_send(f'Còn {data["counts"]["new"]} báo lỗi từ app chưa xem.', '/errors?tab=new')
        if data['last'] != last:
            self._errors_keep('errors_last', data['last'])

    def admin_errors_action(self, form):
        code, state = form.get('code', ''), form.get('state', '')
        if not CODE.fullmatch(code) or state not in STATES or not self.cfg.app_api_ready:
            return 'Thao tác không hợp lệ.'
        try:
            _call(self.cfg, '/' + code, {'state': state})
            self._errors_keep('errors_new', _call(self.cfg, '?after=0')['counts']['new'])
        except AppApiError as exc:
            return str(exc)
        return f'{code}: đã chuyển sang “{STATES[state][1]}”.'

    def admin_errors_file(self, code):
        """(name, text) or (None, message)"""
        if not CODE.fullmatch(code or '') or not self.cfg.app_api_ready:
            return None, 'Không có báo lỗi này.'
        try:
            return f'bao-loi-{code}.txt', log_file(_call(self.cfg, '/' + code))
        except AppApiError as exc:
            return None, str(exc)

    def _errors_page_of(self, q, tab, page):
        data = _call(self.cfg, '?' + urlencode({'q': q, 'tab': tab, 'page': page - 1}))
        last = pgah_pages.last_page(data['found'])
        return (data, page) if page <= last else self._errors_page_of(q, tab, last)

    def admin_errors_page(self, query):
        e = html.escape
        q = (query.get('q') or '').strip()[:80]
        tab = query.get('tab') if query.get('tab') in [t[0] for t in TABS] else ''
        page = pgah_pages.asked(query) or 1
        where = {k: v for k, v in (('q', q), ('tab', tab), ('page', str(page) if page > 1 else '')) if v}
        out = [f'<div class="msg" role="status">{e(query["msg"][:300])}</div>'] if query.get('msg') else []
        data = None
        try:
            if not self.cfg.app_api_ready:
                raise AppApiError('Chưa nối với máy chủ app.')
            if CODE.fullmatch(query.get('open') or ''):
                r = _call(self.cfg, '/' + query['open'])
                return self._shell(f'Báo lỗi {r["code"]}', ''.join(out) + self._error_report(r, where), 'errors')
            data, page = self._errors_page_of(q, tab, page)
        except AppApiError as exc:
            out.append(f'<div class="msg note" role="alert">{e(str(exc))}</div>')
        out.insert(0, f'<header><div><h1>{f"Báo lỗi có “{e(q)}”" if q else "Báo lỗi từ app"}</h1><p>Khách bấm “Gửi lỗi cho nhà phát triển” khi app không kết nối được bộ OBD. '
                      'Báo lỗi tự xóa sau 180 ngày.</p></div></header>')
        if data:
            out.append('<div class="tabs">' + ''.join(
                f'<a{" class=on" if key == tab and not q else ""} href="{ERRORS}{"?tab=" + key if key else ""}"><b>{data["counts"][count]}</b>{label}</a>' for key, label, count in TABS) + '</div>')
            out.append(f'<form class="inline" method="get" action="{ERRORS}"><input name="q" type="search" maxlength="80" value="{e(q)}" aria-label="Tìm báo lỗi" placeholder="Mã báo lỗi, xe, tên khách">'
                       f'<button class="soft">{icon("search")}Tìm</button></form>')
            bar = pgah_pages.bar(page, data['found'], 'báo lỗi', lambda n: ERRORS + '?' + urlencode({**where, 'page': n}))
            out.append(f'<section class="list">{self._errors_table(data["reports"], where)}{bar}</section>')
        return self._shell('Báo lỗi từ app PG Auto Health', ''.join(out), 'errors')

    def _errors_table(self, rows, where):
        e = html.escape
        if not rows:
            return '<p class="empty">Không có báo lỗi nào ở mục này.</p>'
        out = []
        for r in rows:
            tone, state = STATES[r['state']]
            out.append(f'<tr><td><a href="{ERRORS}?{e(urlencode({**where, "open": r["code"]}))}">{r["code"]}</a><small>{e(_at(r["at"]))}</small></td>'
                       f'<td>{e(r["vehicle"] or "Chưa khai xe")}<small>{e(_adapter(r))}</small></td>'
                       f'<td class="hs">{e(_first(r["error"])[:140])}<small>{e(SYSTEMS[r["platform"]])} {e(r["app"])}</small></td>'
                       f'<td class="state"><span class="tag {tone}">{state}</span></td></tr>')
        return ('<table class="errs"><thead><tr><th>Mã</th><th>Xe và bộ OBD</th><th class="hs">Lỗi</th><th>Tình trạng</th></tr></thead><tbody>' + ''.join(out) + '</tbody></table>')

    def _error_report(self, r, where):
        e = html.escape
        tone, state = STATES[r['state']]
        hidden = f'<input type="hidden" name="code" value="{r["code"]}">' + ''.join(f'<input type="hidden" name="back_{k}" value="{e(v)}">' for k, v in where.items())
        marks = ''.join(f'<form method="post" action="{ERRORS}/mark">{hidden}<input type="hidden" name="state" value="{k}"><button class="{"" if k == "done" else "soft"}">{label}</button></form>'
                        for k, label in (('working', 'Đang xem'), ('done', 'Đã sửa'), ('new', 'Đưa về Mới')) if k != r['state'])
        person = f'<a href="{USERS}?open={quote(r["uid"], safe="")}">{e(r["name"] or r["email"] or "Chưa có tên")}</a>'
        tel = ''.join(c for c in r['phoneNumber'] if c.isdigit() or c == '+')
        if tel:
            person += f', <a href="tel:{tel}">{e(r["phoneNumber"])}</a>'
        facts = [('Khách', person), ('Lúc bị lỗi', e(_at(r['seenAt']))), ('Nhận lúc', e(_at(r['at']))), ('Xe', e(r['vehicle'] or 'Chưa khai')), ('Bộ OBD', e(_adapter(r))),
                 ('Điện thoại', e(', '.join(x for x in (r['phone'], r['os']) if x) or 'Không rõ')), ('Phiên bản app', f'{SYSTEMS[r["platform"]]} {e(r["app"])}')]
        if r['note']:
            facts.append(('Khách ghi chú', e(r['note']).replace('\n', '<br>')))
        back = ERRORS + ('?' + e(urlencode(where)) if where else '')
        return (f'<a class="back" href="{back}">{icon("back")}Về Báo lỗi</a><header><div><h1>Báo lỗi {r["code"]}</h1><p><span class="tag {tone}">{state}</span></p></div><div class="acts">{marks}</div></header>'
                f'<section class="card"><h2>{e(_first(r["error"]))}</h2><dl class="box">' + ''.join(f'<dt>{k}</dt><dd>{v}</dd>' for k, v in facts) + '</dl></section>'
                f'<section class="card"><h2>Nhật ký kết nối</h2><div class="acts"><button type="button" class="soft" data-copy="{e(log_file(r))}" data-say="Đã chép nhật ký">{icon("copy")}Chép toàn bộ</button>'
                f'<a class="btn soft" href="{ERRORS}/file?code={r["code"]}">{icon("download")}Tải tệp .txt</a></div><pre class="rawlog" tabindex="0">{e(r["log"])}</pre></section>')
