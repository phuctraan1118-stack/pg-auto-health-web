"""App accounts in the admin (/api/shop/admin/users).

The accounts live in the app's own API service on another machine. This page calls it directly over the
local network with a key of its own; the public address of that API refuses these calls. Its certificate
is pinned: the connection is used only when the server shows exactly the certificate in APP_API_CERT.
"""
import http.client
import html
import json
import logging
import secrets
import socket
import ssl
from datetime import datetime
from urllib.parse import quote, urlencode, urlsplit

import pgah_pages
from pgah_admin import ADMIN, VN, money, when
from pgah_icons import icon

log = logging.getLogger('pgah-shop.users')
USERS = ADMIN + '/users'
TIMEOUT = 8
API_PAGE = 50                               # PAGE_SIZE of the API, a multiple of pgah_pages.SIZE
MAX_ANSWER = 4 * 1024 * 1024
TABS = (('', 'Tất cả', 'all'), ('trial', 'Dùng thử', 'trial'), ('pro', 'Đang có PRO', 'pro'),
        ('expired', 'Hết hạn', 'expired'), ('locked', 'Đã khóa', 'locked'))
PLANS = {'monthly': '1 tháng', 'quarterly': '3 tháng', 'half-yearly': '6 tháng', 'yearly': '12 tháng', 'gift': 'được tặng',
         **{f'vn.phamgia.autohealth.pro_{n}m': f'{n} tháng' for n in (1, 3, 6, 12)}}
STORES = {'apple': 'App Store', 'google': 'Google Play', 'sepay': 'Chuyển khoản'}
PAYMENTS = {'paid': ('good', 'Đã nhận'), 'needs_review': ('stop', 'Cần kiểm tra'), 'pending': ('wait', 'Chờ tiền vào'),
            'expired': ('', 'Hết hạn'), 'cancelled': ('', 'Đã hủy')}
ERRORS = {
    'SUB_RENEWS': 'Khách đang có gói tự gia hạn trên App Store hoặc Google Play, chưa tặng thêm ngày được.',
    'DEVICE_NOT_FOUND': 'Máy này đã được gỡ trước đó.', 'ACCOUNT_NOT_FOUND': 'Tài khoản này không còn.',
    'ALREADY_LOCKED': 'Tài khoản đã khóa từ trước.', 'NOT_LOCKED': 'Tài khoản đang không bị khóa.',
    'ADMIN_KEY_INVALID': 'Mã nối với máy chủ app chưa khớp.', 'NOT_FOUND': 'Máy chủ app chưa cài phần quản trị người dùng.',
    'INVALID_ARGUMENT': 'Thông tin nhập chưa đúng.',
}
DONE = {'gift': 'Đã tặng ngày PRO. Khách mở app khi có mạng là thấy.', 'remove-device': 'Đã gỡ máy.',
        'sign-out': 'Đã yêu cầu đăng xuất mọi máy.', 'lock': 'Đã khóa tài khoản.', 'unlock': 'Đã mở khóa. Khách đăng nhập lại là dùng được.'}


class AppApiError(Exception):
    """Its text is shown to the owner; it never holds the key."""


class _Pinned(http.client.HTTPSConnection):
    def __init__(self, host, port, cert):
        with open(cert, encoding='ascii') as f:
            pem = f.read()
        self.pin = ssl.PEM_cert_to_DER_cert(pem)
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        context.check_hostname = False          # the exact certificate below is a stricter check than its name
        context.load_verify_locations(cadata=pem)
        super().__init__(host, port, timeout=TIMEOUT, context=context)
        self.pinned = context

    def connect(self):
        raw = socket.create_connection((self.host, self.port), self.timeout)
        try:
            self.sock = self.pinned.wrap_socket(raw)
            if self.sock.getpeercert(binary_form=True) != self.pin:
                raise ssl.SSLError('unexpected certificate')
        except BaseException:
            raw.close()
            raise


def call(cfg, path, body=None):
    u = urlsplit(cfg.app_api_url)
    if u.scheme == 'https':
        make = lambda: _Pinned(u.hostname, u.port or 443, cfg.app_api_cert)
    elif u.hostname == '127.0.0.1':
        make = lambda: http.client.HTTPConnection(u.hostname, u.port, timeout=TIMEOUT)
    else:
        raise AppApiError('Địa chỉ máy chủ app phải là https.')
    headers = {'Authorization': 'Bearer ' + cfg.app_api_key}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    conn = None
    try:
        conn = make()
        conn.request('GET' if body is None else 'POST', '/v1/admin/users' + path,
                     None if body is None else json.dumps(body).encode(), headers)
        answer = conn.getresponse()
        data = json.loads(answer.read(MAX_ANSWER))
        if not isinstance(data, dict):
            raise ValueError('not an object')
    except (OSError, ValueError, http.client.HTTPException) as exc:
        log.warning('app api: %s', type(exc).__name__)
        raise AppApiError('Máy chủ app chưa trả lời, thử lại sau ít phút.') from None
    finally:
        if conn:
            conn.close()
    if answer.status != 200:
        error = data.get('error')
        code = str(error.get('message')) if isinstance(error, dict) else ''
        log.warning('app api: %s %s', answer.status, code[:40])
        raise AppApiError(ERRORS.get(code, 'Máy chủ app báo lỗi, thử lại sau.'))
    return data


def _iso(ms):
    return datetime.fromtimestamp(ms / 1000, VN).isoformat(timespec='seconds')


def _at(ms):
    return when(_iso(ms)) if ms else 'Chưa rõ'


def _day(ms):
    return datetime.fromtimestamp(ms / 1000, VN).strftime('%d/%m/%Y') if ms else 'Chưa rõ'


def _size(n):
    return f'{n / 1048576:.1f} MB'.replace('.', ',') if n >= 104858 else f'{max(1, round(n / 1024))} KB'


def _state(u):
    """(tone, pill, note under it)"""
    end = u['expiresAt']
    if u['state'] == 'locked':
        return 'stop', 'Đã khóa', 'từ ' + _day(u['lockedAt'])
    if u['state'] == 'pro':
        plan = PLANS.get(u['product'], '')
        return 'good', f'PRO {plan}'.strip(), ('tự gia hạn ' if u['renews'] else 'đến ') + _day(end)
    if u['state'] == 'trial':
        return 'wait', 'Dùng thử', 'đến ' + _day(end)
    if u['state'] == 'expired':
        if u['revoked']:
            return '', 'Hết hạn', 'cửa hàng đã ngừng gói'
        # A store renewal reaches the server when the store or the app reports it.
        return '', 'Hết hạn', ('từ ' + _day(end)) + (', có thể đã gia hạn' if u['renews'] else '')
    return '', 'Chưa dùng PRO', ''


def _action_text(a):
    name = {'gift': f'Tặng {a["detail"]} ngày PRO', 'remove-device': f'Gỡ máy {a["detail"] or "không rõ tên"}',
            'sign-out': 'Đăng xuất mọi máy', 'lock': 'Khóa tài khoản', 'unlock': 'Mở khóa tài khoản'}
    return name.get(a['action'], a['action'])


class UsersMixin:
    """Needs cfg and _shell from App."""

    def admin_users_action(self, action, form):
        """Returns the message to show."""
        uid = form.get('uid', '')
        if action not in DONE or not uid or not self.cfg.app_api_ready:
            return 'Thao tác không hợp lệ.'
        body = {'request': form.get('request', ''), 'action': action}
        if action == 'gift':
            days = form.get('days', '').strip()
            if not (days.isascii() and days.isdigit() and 1 <= int(days[:6]) <= 366):
                return 'Nhập số ngày từ 1 đến 366.'
            body['days'] = int(days)
        elif action == 'remove-device':
            body['device'] = form.get('device', '')
        try:
            call(self.cfg, '/' + quote(uid, safe=''), body)
        except AppApiError as exc:
            return str(exc)
        return DONE[action]

    def _users_page_of(self, q, tab, page):
        """The app's API answers in larger pages of its own; one of ours is a part of one of those."""
        while True:
            first = (page - 1) * pgah_pages.SIZE
            data = call(self.cfg, '?' + urlencode({'q': q, 'tab': tab, 'page': first // API_PAGE}))
            if page <= pgah_pages.last_page(data['found']):
                data['users'] = data['users'][first % API_PAGE:first % API_PAGE + pgah_pages.SIZE]
                return data, page
            page = pgah_pages.last_page(data['found'])

    def admin_users_page(self, query):
        e = html.escape
        q = (query.get('q') or '').strip()[:80]
        tab = query.get('tab') if query.get('tab') in [t[0] for t in TABS] else ''
        page = pgah_pages.asked(query) or 1
        where = {k: v for k, v in (('q', q), ('tab', tab), ('page', str(page) if page > 1 else '')) if v}
        link = lambda **more: USERS + '?' + e(urlencode({**where, **more}))
        data, user, errors = None, None, []
        if self.cfg.app_api_ready:
            try:
                data, page = self._users_page_of(q, tab, page)
                if query.get('open'):
                    user = call(self.cfg, '/' + quote(query['open'][:128], safe=''))
            except AppApiError as exc:
                errors.append(str(exc))
        else:
            errors.append('Chưa nối với máy chủ app.')
        title = f'{data["counts"]["all"]} người dùng app' if data else 'Người dùng app'
        sub = (f'{data["newIn7Days"]} người mới trong 7 ngày, {data["seenIn30Days"]} người mở app trong 30 ngày. '
               'Chỉ gồm người đã đăng nhập.') if data else 'Tài khoản đăng nhập trên app iPhone và Android.'
        out = [f'<header><div><h1>{title}</h1><p>{sub}</p></div><form class="find" method="get" action="{USERS}">{icon("search")}'
               f'<label for="q">Tìm người dùng</label><input id="q" name="q" type="search" value="{e(q)}" placeholder="Tên, email, số điện thoại"></form></header>']
        if query.get('msg'):
            out.append(f'<div class="msg" role="status">{e(query["msg"][:300])}</div>')
        out += [f'<div class="msg note" role="alert">{e(x)}</div>' for x in errors]
        if data:
            out.append('<div class="tabs">' + ''.join(
                f'<a{" class=on" if key == tab and not q else ""} href="{USERS}{"?tab=" + key if key else ""}"><b>{data["counts"][count]}</b>{label}</a>'
                for key, label, count in TABS) + '</div>')
            out.append(f'<div class="split"><section class="list">{self._users_table(data, user, link)}{pgah_pages.bar(page, data["found"], "người", lambda n: USERS + "?" + urlencode({**where, "page": n}))}</section>'
                       + (self._user_panel(user, where, link) if user else '') + '</div>')
        return self._shell('Người dùng app PG Auto Health', ''.join(out), 0, 'users')

    def _users_table(self, data, opened, link):
        e = html.escape
        if not data['users']:
            return '<p class="empty">Không có người dùng nào ở mục này.</p>'
        rows = []
        for u in data['users']:
            tone, pill, note = _state(u)
            on = ' class="on"' if opened and opened['uid'] == u['uid'] else ''
            rows.append(f'<tr{on}><td><a href="{link(open=u["uid"])}">{e(u["name"] or "Chưa có tên")}</a><small>{e(u["email"] or u["phone"])}</small></td>'
                        f'<td>{e(", ".join(u["platforms"]) or "Không có")}<small>{u["devices"]} máy</small></td>'
                        f'<td>{e(_at(u["lastSeen"]))}</td><td class="state"><span class="tag {tone}">{e(pill)}</span><small>{e(note)}</small></td></tr>')
        return ('<table class="users"><thead><tr><th>Người dùng</th><th>Thiết bị</th><th>Dùng gần nhất</th><th>Gói</th></tr></thead><tbody>'
                + ''.join(rows) + '</tbody></table>')

    def _user_panel(self, u, where, link):
        e = html.escape
        name = u['name'] or 'Chưa có tên'
        tone, pill, note = _state(u)

        def post(action, button, inner='', confirm='', cls='soft', form=''):
            hidden = {'uid': u['uid'], 'request': secrets.token_urlsafe(18), **{'back_' + k: v for k, v in where.items()}}
            return (f'<form method="post" action="{USERS}/{action}" class="{form}" data-confirm="{e(confirm)}">'
                    + ''.join(f'<input type="hidden" name="{k}" value="{e(v)}">' for k, v in hidden.items())
                    + f'{inner}<button class="{cls}">{button}</button></form>')

        def item(title, small, end=''):
            return f'<div class="dev"><div>{e(title)}<small>{e(small)}</small></div>{end}</div>'

        line = lambda i, text: f'<div>{icon(i, 17)}<span>{text}</span></div>'
        tel = ''.join(c for c in u['phone'] if c.isdigit() or c == '+')
        out = [f'<aside><div class="top"><h2>{e(name)}</h2><a href="{link()}" aria-label="Đóng">{icon("close")}</a></div>'
               f'<div><span class="tag {tone}">{e(pill)}</span>{f"<small>{e(note)}</small>" if note else ""}</div><div class="who">'
               + (line('mail', e(u['email'])) if u['email'] else '')
               + (line('phone', f'<a href="tel:{e(tel)}">{e(u["phone"])}</a>') if tel else '')
               + (line('pin', e(u['city'])) if u['city'] else '') + '</div>']
        facts = [('Tạo tài khoản', _day(u['createdAt'])), ('Dùng gần nhất', _at(u['lastSeen']))]
        if u['trialEndsAt']:
            facts.append(('Dùng thử đến', _day(u['trialEndsAt'])))
        if u['provider']:
            facts += [('PRO đến', _day(u['expiresAt'])),
                      ('Nguồn PRO', 'Shop tặng' if u['product'] == 'gift' else STORES.get(u['provider'], u['provider']))]
        facts.append(('Sao lưu Sổ xe', f'{_day(u["backup"]["at"])}, {_size(u["backup"]["size"])}' if u['backup'] else 'Chưa có'))
        out.append('<dl class="box">' + ''.join(f'<dt>{k}</dt><dd>{e(v)}</dd>' for k, v in facts) + '</dl>')
        if u['state'] == 'locked':
            pass
        elif u['plan'] == 'pro' and u['renews']:
            out.append('<p><small>Gói đang tự gia hạn trên cửa hàng, nên chưa tặng thêm ngày được.</small></p>')
        else:
            out.append(post('gift', 'Tặng PRO', '<label for="days">Tặng thêm ngày PRO</label><input id="days" name="days" type="number" min="1" max="366" value="30" required>',
                            f'Tặng ngày PRO cho {name}? Số ngày được cộng sau gói hoặc thời gian dùng thử đang có.', '', 'weigh'))
        pro = u['proDevices']
        out.append(f'<h3>Máy đang giữ suất PRO, {len(pro)} trên {u["proLimit"]}</h3><div class="devs">' + (''.join(
            item(d['model'] or 'Không rõ tên máy', f'{"iPhone hoặc iPad" if d["platform"] == "ios" else "Android"}, {_at(d["lastSeen"])}',
                 post('remove-device', 'Gỡ', f'<input type="hidden" name="device" value="{e(d["id"])}">',
                      'Gỡ máy này khỏi suất PRO? Nếu máy đang mất mạng, PRO trên máy còn dùng được tối đa 30 ngày.')) for d in pro)
            or '<small>Chưa có máy nào. Bản app cũ không được tính ở đây.</small>') + '</div>')
        if u['devices']:
            out.append('<h3>Máy đã đăng nhập</h3><div class="devs">' + ''.join(
                item(d['model'] or 'Không rõ tên máy', ', '.join(x for x in (d['os'], 'bản ' + d['app'] if d['app'] else '', _at(d['lastSeen'])) if x),
                     '<span class="tag">Đã đăng xuất</span>' if d['signedOut'] else '') for d in u['devices'][:10]) + '</div>')
        if u['payments']:
            out.append('<h3>Chuyển khoản mua PRO</h3><div class="devs">' + ''.join(
                item(f'{money(p["amount"])}, gói {PLANS.get(p["plan"], p["plan"])}', _at(p['at']),
                     '<span class="tag {}">{}</span>'.format(*PAYMENTS.get(p['status'], ('', e(p['status']))))) for p in u['payments']) + '</div>')
        if u['actions']:
            out.append('<h3>Lịch sử thao tác</h3><ul class="steps">' + ''.join(
                f'<li class="ok">{e(_action_text(a))}<small>{e(_at(a["at"]))}</small></li>' for a in u['actions']) + '</ul>')
        if u['state'] == 'locked':
            last = post('unlock', 'Mở khóa tài khoản', confirm=f'Mở khóa tài khoản của {name}?')
        else:
            last = post('sign-out', 'Đăng xuất mọi máy', confirm=f'Đăng xuất {name} khỏi mọi máy? Mỗi máy thoát khi mở app lúc có mạng.') \
                + post('lock', 'Khóa tài khoản', confirm=f'Khóa tài khoản của {name}? Khách không đăng nhập được nữa. Máy đang mất mạng có thể còn PRO tối đa 30 ngày.', cls='soft bad')
        return ''.join(out) + f'<div class="acts">{last}</div></aside>'
