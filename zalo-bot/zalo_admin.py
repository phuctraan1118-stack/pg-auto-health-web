"""Admin page of the assistant (Zalo and website chat). Works without JavaScript.

pgah_ui.py and pgah_icons.py are copies of the shop admin's files, so that the two services install separately.
"""
import html
import sys
import time
from datetime import datetime, timedelta, timezone

import zalo_ai
import zalo_trial
import zalo_web
from pgah_icons import icon
from pgah_ui import CSS, LOGO

VN = timezone(timedelta(hours=7))
ADMIN, SHOP = '/api/zalo/admin', '/api/shop/admin'
MODES = {'off': ('Tắt', 'Bot chỉ ghi lại tin, không trả lời ai.'),
         'test': ('Chạy thử', 'Bot chỉ trả lời người anh đánh dấu dùng thử.'),
         'on': ('Bật cho mọi khách', 'Bot trả lời tất cả khách nhắn vào OA.')}
WHO = {'khach': 'Khách', 'bot': 'Bot', 'shop': 'Shop'}
e = html.escape


def name(user_id):
    return f'Khách {"web " if zalo_web.is_web(user_id) else ""}{e(user_id[-4:])}'


def when(t):
    return datetime.fromtimestamp(t, VN).strftime('%H:%M %d/%m')


def post(action, button, inner='', cls='', confirm=''):
    ask = f' onsubmit="return confirm(\'{e(confirm)}\')"' if confirm else ''
    return f'<form method="post" action="{ADMIN}/{action}"{ask}>{inner}<button class="{cls}">{e(button)}</button></form>'


def hidden(name, value):
    return f'<input type="hidden" name="{name}" value="{e(str(value))}">'


def status(app):
    c, now = app.cfg, time.time()
    event, bad = float(app.get('event_at', '0')), float(app.get('bad_signature_at', '0'))
    error = app.get('token_error')
    rows = [('Gửi tin qua OA', not error and bool(app.get('access_token')), error or 'Đã nối', 'Chưa nối, chạy nhap-zalo.py trên máy chủ'),
            ('Nhận tin từ Zalo', event > 0 and bad <= event, f'Tin gần nhất {when(event)}' if event else '',
             'Sai chữ ký, kiểm tra OA Secret Key' if bad else 'Chưa nhận tin nào'),
            *[(f'Khóa Google {name}', ok, 'Sẵn sàng', words[:1].upper() + words[1:]) for name, ok, words in app.gemini.status()],
            *([] if app.ai else [('Khóa Google', False, '', 'Chưa có khóa, chạy nhap-zalo.py trên máy chủ')]),
            ('Báo Telegram', bool(c.tg_token and c.tg_chat), 'Đã nối', 'Chưa nối')]
    return '<dl>' + ''.join(f'<dt>{n}</dt><dd class="{"ok" if ok else "bad"}">{e(good if ok else (error if error and n.startswith("Gửi") else wrong))}</dd>'
                            for n, ok, good, wrong in rows) + '</dl>'


def controls(app):
    usd, replies = app.spent()
    modes = ''.join(f'<label class="choice"><input type="radio" name="mode" value="{k}"{" checked" if app.mode == k else ""}>'
                    f'<span><b>{n}</b><small>{d}</small></span></label>' for k, (n, d) in MODES.items())
    models = ''.join(f'<option value="{k}"{" selected" if app.model == k else ""}>{n}</option>' for k, (n, _) in zalo_ai.MODELS.items())
    web = app.web.on
    calls = f'{app.web.spent_today():.2f} / {app.web.day_cap:.2f} USD'
    return (f'<section class="card"><h2>Bot trên Zalo</h2>{post("mode", "Lưu", modes)}</section>'
            f'<section class="card"><h2>Bot trên website</h2><p>{"Đang bật" if web else "Đang tắt, khung chat không hiện"}. AI hôm nay: {calls}.</p>'
            + post('web', 'Tắt khung chat' if web else 'Bật khung chat', hidden('web', 'off' if web else 'on'), 'soft')
            + '<small>Mỗi ngày website dùng tối đa một phần mười hạn mức tháng, để người phá không làm bot Zalo hết lượt.</small></section>'
            f'<section class="card"><h2>Kết nối</h2>{status(app)}</section>'
            f'<section class="card"><h2>Chi phí AI tháng này</h2><p><b class="big">{usd:.2f} USD</b> cho {replies} câu trả lời</p>'
            + post('ai', 'Lưu', f'<label>Hạn mức mỗi tháng (USD)<input name="cap" inputmode="decimal" value="{app.cap_usd:g}"></label>'
                   f'<label>Mô hình<select name="model">{models}</select></label>', 'soft')
            + '<small>Hết hạn mức thì bot ngừng dùng AI và báo Telegram. Bot tự tính theo giá trả phí của Google. Khóa ở gói miễn phí không mất tiền dù số này vẫn tăng.</small></section>')


def chats(app, opened):
    now = time.time()
    with app.db() as db:
        rows = db.execute("SELECT u.*, (SELECT text FROM messages m WHERE m.user_id=u.id ORDER BY id DESC LIMIT 1) last FROM users u"
                          ' ORDER BY (waiting IS NULL), last_at DESC LIMIT 50').fetchall()
    if not rows:
        return '<section class="card"><h2>Hội thoại</h2><p>Chưa có tin nào. Khách nhắn vào OA hoặc khung chat trên web thì hội thoại hiện ở đây.</p></section>'
    items = []
    for r in rows:
        tag = ('<span class="tag wait">Cần trả lời</span>' if r['waiting'] else '<span class="tag go">Shop đang trả lời</span>' if r['paused_until'] > now else '')
        tag += '<span class="tag">Dùng thử</span>' if r['tester'] else ''
        items.append(f'<li{" class=on" if r["id"] == opened else ""}><a href="{ADMIN}?u={e(r["id"])}#chat"><span class="line"><b>{name(r["id"])}</b>{tag}</span>'
                     f'<small>{when(r["last_at"])} · {e((r["last"] or "")[:90])}</small></a></li>')
    return f'<section class="card"><h2>Hội thoại</h2><ul class="people">{"".join(items)}</ul></section>'


def chat(app, user_id):
    with app.db() as db:
        user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        rows = db.execute('SELECT * FROM (SELECT * FROM messages WHERE user_id=? ORDER BY id DESC LIMIT 80) ORDER BY id', (user_id,)).fetchall()
        phones = db.execute('SELECT * FROM callbacks WHERE user_id=? ORDER BY id DESC LIMIT 5', (user_id,)).fetchall()
    if not user:
        return ''
    lines = ''.join(f'<li class="{r["role"]}"><small>{WHO[r["role"]]} · {when(r["at"])}</small><p>{e(r["text"])}</p>'
                    + (f'<small class="bad">Chưa gửi được: {e(r["error"])}</small>' if r['error'] else '') + '</li>' for r in rows)
    uid, paused = hidden('u', user_id), user['paused_until'] > time.time()
    web = zalo_web.is_web(user_id)
    acts = [] if web else [post('tester', 'Bỏ dùng thử' if user['tester'] else 'Cho dùng thử', uid, 'soft'),
            post('resume', 'Cho bot trả lời lại', uid, 'soft') if paused else post('pause', 'Bot im lặng 12 giờ', uid, 'soft')]
    if user['waiting']:
        acts.append(post('done', 'Đã trả lời xong', uid, 'soft'))
    acts.append(post('forget', 'Xóa hội thoại', uid, 'soft', 'Xóa hẳn hội thoại này khỏi bot?' + ('' if web else ' Tin trong Zalo OA vẫn còn.')))
    note = f'<div class="msg note">{e(user["waiting"])}</div>' if user['waiting'] else ''
    note += ''.join(f'<p>Khách để lại số lúc {when(r["at"])}: <a href="tel:{e(r["phone"])}"><b>{e(r["phone"])}</b></a></p>' for r in phones)
    foot = ('Khung chat trên web không có chỗ để shop trả lời. Khách để lại số thì gọi lại cho khách.' if web else
            '<a href="https://oa.zalo.me/chatv2" rel="noopener">Trả lời khách trong Zalo OA</a>. Anh trả lời ở đó thì bot tự im lặng 12 giờ với khách này.')
    return (f'<section class="card" id="chat"><h2>{name(user_id)}</h2>{note}<ul class="talk">{lines}</ul><div class="acts">{"".join(acts)}</div>'
            f'<p>{foot}</p></section>')


def answers(app, edit):
    with app.db() as db:
        rows = db.execute('SELECT * FROM answers ORDER BY id').fetchall()
    items = ''.join(f'<li><b>{e(r["question"])}</b><p>{e(r["answer"])}</p><div class="acts"><a class="btn soft" href="{ADMIN}?edit={r["id"]}#mau">Sửa</a>'
                    + post('answer-del', 'Xóa', hidden('id', r['id']), 'soft', 'Xóa câu trả lời này?') + '</div></li>' for r in rows)
    now = next((r for r in rows if str(r['id']) == edit), None)
    form = post('answer', 'Lưu thay đổi' if now else 'Thêm câu trả lời',
                (hidden('id', now['id']) if now else '')
                + f'<label>Khách hỏi<input name="q" maxlength="300" required value="{e(now["question"]) if now else ""}"></label>'
                f'<label>Bot trả lời theo ý này<textarea name="a" maxlength="1500" rows="4" required>{e(now["answer"]) if now else ""}</textarea></label>')
    return (f'<section class="card" id="mau"><h2>Câu trả lời của shop</h2><p>Bot ưu tiên các câu này hơn kiến thức có sẵn. '
            f'Đừng ghi mật khẩu hay thông tin của khách vào đây.</p><ul class="mau">{items}</ul>{form}</section>')


def shell(app, title, main):
    """Menu around the page, the same as _shell in the shop's pgah_admin.py."""
    base = e(app.cfg.public_base)
    settings = (f'<a href="{SHOP}/bank">{icon("bank")}Nhận tiền</a><a href="{SHOP}/telegram">{icon("telegram")}Telegram</a>')
    leave = f'<form class="{{}}" method="post" action="{SHOP}/logout"><button>{icon("out")}Đăng xuất</button></form>'
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            f'<link rel="icon" href="{base}{LOGO}"><title>{e(title)}</title><style>{CSS}{MORE_CSS}</style></head><body><div class="app"><nav>'
            f'<div class="brand"><img src="{base}{LOGO}" width="34" height="34" alt=""><div>PG Auto Health<small>Quản trị shop</small></div></div>'
            f'<div class="prime"><a href="{SHOP}">{icon("orders")}Đơn hàng</a><a href="{SHOP}/kol">{icon("kol")}KOL</a>'
            f'<a href="{SHOP}/sales">{icon("sales")}Doanh thu</a><a class="on" aria-current="page" href="{ADMIN}">{icon("zalo")}Bot Zalo</a></div>'
            f'<span class="group desk">Cài đặt</span><div class="desk">{settings}</div>{leave.format("out desk")}'
            f'<details class="mob"><summary aria-label="Cài đặt và đăng xuất">{icon("menu", 22)}</summary><div>{settings}{leave.format("out")}</div></details></nav>'
            f'<main>{main}</main></div></body></html>')


def page(app, query, trial=False):
    opened = query.get('u', '')
    if trial:
        title, note, body = 'Thử bot', 'Hỏi bot như một khách mà không gửi gì qua Zalo.', zalo_trial.page(app, sys.modules[__name__])
    else:
        title, note = 'Bot tư vấn', 'Số điện thoại và email trong tin nhắn được che trước khi lưu. Hội thoại tự xóa sau 90 ngày.'
        body = (f'<div class="zalo"><div class="col">{chat(app, opened)}{chats(app, opened)}{answers(app, query.get("edit"))}</div>'
                f'<div class="col">{controls(app)}</div></div>')
    tabs = ''.join(f'<a{" class=on aria-current=page" if on else ""} href="{ADMIN}{path}">{name}</a>'
                   for name, path, on in (('Hội thoại và cài đặt', '', not trial), ('Thử bot', '/thu', trial)))
    msg = f'<div class="msg" role="status">{e(query["msg"][:300])}</div>' if query.get('msg') else ''
    return shell(app, title, f'<header><div><h1>{title}</h1><p>{note}</p></div></header><div class="tabs">{tabs}</div>{msg}{body}')


def action(app, name, form):
    """Apply one form. Returns (page, query) of the page to show."""
    if name == 'ask' and form.get('text'):
        return '/thu', {'msg': zalo_trial.ask(app, form['text'])}
    if name == 'trial-clear':
        app.forget(zalo_trial.TRIAL)
        return '/thu', {}
    if name == 'samples':
        return '/thu', {'msg': 'Đang chạy, mất vài phút. Tải lại trang để xem kết quả.' if zalo_trial.run_samples(app) else 'Bộ câu hỏi đang chạy rồi.'}
    return '', change(app, name, form)


def change(app, name, form):
    """Settings, conversations and shop answers. Returns the query of the page to show."""
    user = form.get('u', '')
    back = {'u': user} if user else {}

    def users(sql, *args):
        with app.db() as db:
            db.execute(f'UPDATE users SET {sql} WHERE id=?', (*args, user))

    if name == 'mode' and form.get('mode') in MODES:
        app.put(mode=form['mode'])
        return {'msg': f'Đã lưu: {MODES[form["mode"]][0]}.'}
    if name == 'web' and form.get('web') in ('on', 'off'):
        app.put(web_mode=form['web'])
        return {'msg': 'Đã bật khung chat trên website.' if form['web'] == 'on' else 'Đã tắt khung chat trên website.'}
    if name == 'ai' and form.get('model') in zalo_ai.MODELS:
        try:
            cap = float(form.get('cap', '').replace(',', '.'))
            assert 0 <= cap <= 500
        except (ValueError, AssertionError):
            return {'msg': 'Hạn mức phải là số từ 0 đến 500 USD, chưa lưu gì.'}
        app.put(cap_usd=cap, model=form['model'], cap_told='')
        return {'msg': 'Đã lưu.'}
    if name == 'tester':
        users('tester=1-tester')
    elif name == 'pause':
        users('paused_until=?', time.time() + 12 * 3600)
        with app.db() as db:
            db.execute('UPDATE messages SET todo=0 WHERE user_id=?', (user,))
    elif name == 'resume':
        users('paused_until=0')
    elif name == 'done':
        users('waiting=NULL')
    elif name == 'forget':
        app.forget(user)
        return {'msg': 'Đã xóa hội thoại.'}
    elif name == 'answer' and form.get('q') and form.get('a'):
        q, a = form['q'][:300], form['a'][:1500]
        with app.db() as db:
            if form.get('id', '').isdigit():
                db.execute('UPDATE answers SET question=?, answer=? WHERE id=?', (q, a, int(form['id'])))
            elif db.execute('SELECT COUNT(*) FROM answers').fetchone()[0] >= 60:
                return {'msg': 'Đã đủ 60 câu. Xóa bớt câu cũ trước.'}
            else:
                db.execute('INSERT INTO answers(question,answer) VALUES(?,?)', (q, a))
        return {'msg': 'Đã lưu câu trả lời.'}
    elif name == 'answer-del' and form.get('id', '').isdigit():
        with app.db() as db:
            db.execute('DELETE FROM answers WHERE id=?', (int(form['id']),))
        return {'msg': 'Đã xóa câu trả lời.'}
    else:
        return {'msg': 'Thao tác không hợp lệ.'}
    return {**back, 'msg': 'Đã lưu.'}


# What the shop admin does not have: the chat, the mode choices and the comparison of the two models
MORE_CSS = """
.zalo{display:grid;grid-template-columns:minmax(0,1fr) 340px;gap:18px;align-items:start}.col{display:grid;gap:18px}dd{text-align:left}
textarea{display:block;width:100%;min-height:88px;border:1px solid var(--field);border-radius:var(--r);padding:8px 11px;font:inherit;background:#fff;color:var(--ink);resize:vertical}
label input:not([type=radio]),label select,label textarea{margin-top:5px;font-weight:400}.card form{gap:10px}.card button{justify-self:start}
input[type=radio]:not([type=checkbox]):not([type=hidden]){flex:none;width:17px;height:17px;margin:2px 0 0;padding:0;accent-color:var(--acc)}
.choice{display:flex;gap:10px;align-items:flex-start;padding:10px 12px;border:1px solid var(--line);border-radius:10px;font-size:14px;cursor:pointer}.choice:has(:checked){border-color:var(--acc);background:var(--soft)}.big{font-size:22px;font-weight:650;font-variant-numeric:tabular-nums}
.people,.talk,.mau{list-style:none;margin:0;padding:0}.people li{border-top:1px solid var(--line2)}.people a{display:block;margin:0 -20px;padding:11px 20px;color:inherit;text-decoration:none}.people a:hover{background:#fafbfb}.people .on a{background:#f0f7f4}.people small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.line{display:flex;flex-wrap:wrap;align-items:center;gap:8px;margin-bottom:2px}
.talk{display:grid;gap:12px;max-height:60vh;overflow:auto}.talk li{max-width:80%;justify-self:start}.talk p{margin-top:3px;white-space:pre-wrap;overflow-wrap:anywhere;border-radius:12px;padding:9px 13px;background:var(--fill)}
.talk .bot,.talk .shop{justify-self:end}.talk .bot small,.talk .shop small{text-align:right}.talk .bot p{background:var(--soft)}.talk .shop p{background:var(--info)}
.mau{display:grid}.mau>li{border-top:1px solid var(--line2);padding:14px 0;display:grid;gap:6px}.mau p{white-space:pre-wrap}
.pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:10px;margin-top:4px}.pair>div{background:var(--bg);border-radius:10px;padding:11px 13px;display:grid;gap:5px;align-content:start}
.scroll{overflow-x:auto}.scroll tbody tr:last-child th{border:0}.scroll table{width:auto}.scroll th,.scroll td{white-space:nowrap}.scroll tbody th{background:none;font-size:14px;color:var(--ink)}
@media(max-width:1180px){.zalo{grid-template-columns:minmax(0,1fr)}}
@media(max-width:1000px){textarea{font-size:16px}.talk li{max-width:90%}.people a{margin:0 -20px}}
"""
