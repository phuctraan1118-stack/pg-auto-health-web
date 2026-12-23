"""Admin page of the Zalo assistant, in the look of the shop admin. Works without JavaScript."""
import html
import sys
import time
from datetime import datetime, timedelta, timezone

import zalo_ai
import zalo_trial

VN = timezone(timedelta(hours=7))
ADMIN, SHOP = '/api/zalo/admin', '/api/shop/admin'
MODES = {'off': ('Tắt', 'Bot chỉ ghi lại tin, không trả lời ai.'),
         'test': ('Chạy thử', 'Bot chỉ trả lời người anh đánh dấu dùng thử.'),
         'on': ('Bật cho mọi khách', 'Bot trả lời tất cả khách nhắn vào OA.')}
WHO = {'khach': 'Khách', 'bot': 'Bot', 'shop': 'Shop'}
e = html.escape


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
            ('Trợ lý AI', bool(app.ai), 'Đã có khóa', 'Chưa có khóa, chạy nhap-zalo.py trên máy chủ'),
            ('Báo Telegram', bool(c.tg_token and c.tg_chat), 'Đã nối', 'Chưa nối')]
    return '<dl>' + ''.join(f'<dt>{n}</dt><dd class="{"ok" if ok else "bad"}">{e(good if ok else (error if error and n.startswith("Gửi") else wrong))}</dd>'
                            for n, ok, good, wrong in rows) + '</dl>'


def settings(app):
    usd, replies = app.spent()
    modes = ''.join(f'<label class="pick"><input type="radio" name="mode" value="{k}"{" checked" if app.mode == k else ""}>'
                    f'<span><b>{n}</b><small>{d}</small></span></label>' for k, (n, d) in MODES.items())
    models = ''.join(f'<option value="{k}"{" selected" if app.model == k else ""}>{n}</option>' for k, (n, _) in zalo_ai.MODELS.items())
    return (f'<section class="card"><h2>Bot</h2>{post("mode", "Lưu", modes)}</section>'
            f'<section class="card"><h2>Kết nối</h2>{status(app)}</section>'
            f'<section class="card"><h2>Chi phí AI tháng này</h2><p><b class="big">{usd:.2f} USD</b> cho {replies} câu trả lời</p>'
            + post('ai', 'Lưu', f'<label>Hạn mức mỗi tháng (USD)<input name="cap" inputmode="decimal" value="{app.cap_usd:g}"></label>'
                   f'<label>Mô hình<select name="model">{models}</select></label>', 'soft')
            + '<small>Hết hạn mức thì bot ngừng dùng AI và báo Telegram. Đây là số bot tự tính, hóa đơn AI có thể lệch chút ít.</small></section>')


def chats(app, opened):
    now = time.time()
    with app.db() as db:
        rows = db.execute("SELECT u.*, (SELECT text FROM messages m WHERE m.user_id=u.id ORDER BY id DESC LIMIT 1) last FROM users u"
                          ' ORDER BY (waiting IS NULL), last_at DESC LIMIT 50').fetchall()
    if not rows:
        return '<section class="card"><h2>Hội thoại</h2><p>Chưa có tin nào. Khách nhắn vào OA thì hội thoại hiện ở đây.</p></section>'
    items = []
    for r in rows:
        tag = ('<i class="tag warn">Cần trả lời</i>' if r['waiting'] else '<i class="tag">Shop đang trả lời</i>' if r['paused_until'] > now else '')
        tag += '<i class="tag">Dùng thử</i>' if r['tester'] else ''
        items.append(f'<li{" class=on" if r["id"] == opened else ""}><a href="{ADMIN}?u={e(r["id"])}#chat"><b>Khách {e(r["id"][-4:])}</b> {tag}'
                     f'<small>{when(r["last_at"])} · {e((r["last"] or "")[:90])}</small></a></li>')
    return f'<section class="card"><h2>Hội thoại</h2><ul class="people">{"".join(items)}</ul></section>'


def chat(app, user_id):
    with app.db() as db:
        user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        rows = db.execute('SELECT * FROM (SELECT * FROM messages WHERE user_id=? ORDER BY id DESC LIMIT 80) ORDER BY id', (user_id,)).fetchall()
    if not user:
        return ''
    lines = ''.join(f'<li class="{r["role"]}"><small>{WHO[r["role"]]} · {when(r["at"])}</small><p>{e(r["text"])}</p>'
                    + (f'<small class="bad">Chưa gửi được: {e(r["error"])}</small>' if r['error'] else '') + '</li>' for r in rows)
    uid, paused = hidden('u', user_id), user['paused_until'] > time.time()
    acts = [post('tester', 'Bỏ dùng thử' if user['tester'] else 'Cho dùng thử', uid, 'soft'),
            post('resume', 'Cho bot trả lời lại', uid, 'soft') if paused else post('pause', 'Bot im lặng 12 giờ', uid, 'soft')]
    if user['waiting']:
        acts.append(post('done', 'Đã trả lời xong', uid, 'soft'))
    acts.append(post('forget', 'Xóa hội thoại', uid, 'soft', 'Xóa hẳn hội thoại này khỏi bot? Tin trong Zalo OA vẫn còn.'))
    note = f'<div class="msg note">{e(user["waiting"])}</div>' if user['waiting'] else ''
    return (f'<section class="card" id="chat"><h2>Khách {e(user_id[-4:])}</h2>{note}<ul class="talk">{lines}</ul><div class="acts">{"".join(acts)}</div>'
            '<p><a href="https://oa.zalo.me/chatv2" rel="noopener">Trả lời khách trong Zalo OA</a>. Anh trả lời ở đó thì bot tự im lặng 12 giờ với khách này.</p></section>')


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


def page(app, query, trial=False):
    msg = f'<div class="msg" role="status">{e(query["msg"][:300])}</div>' if query.get('msg') else ''
    opened = query.get('u', '')
    body = zalo_trial.page(app, sys.modules[__name__]) if trial else (
        f'<div class="col wide">{chat(app, opened)}{chats(app, opened)}{answers(app, query.get("edit"))}</div><div class="col">{settings(app)}</div>')
    return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
            '<meta name="viewport" content="width=device-width,initial-scale=1"><title>Bot Zalo</title>'
            f'<style>{CSS}</style></head><body><div class="app"><nav><div class="brand">PG Auto <span>Health</span></div>'
            f'<a href="{SHOP}">Đơn hàng</a><a href="{SHOP}/kol">KOL và hoa hồng</a><a href="{SHOP}/sales">Doanh thu</a>'
            f'<a class="on" href="{ADMIN}">Bot Zalo</a><span class="group">Cài đặt</span><a href="{SHOP}/bank">Nhận tiền</a>'
            f'<a href="{SHOP}/telegram">Telegram</a></nav><main><header><h1>{"Thử bot" if trial else "Bot Zalo"}</h1><p>Số điện thoại và email của khách được che trước khi lưu. '
            f'Hội thoại tự xóa sau 90 ngày.</p></header><div class="acts"><a class="btn soft" href="{ADMIN}{"" if trial else "/thu"}">{"Về trang bot" if trial else "Thử bot"}</a></div>{msg}'
            f'<div class="split">{body}</div></main></div></body></html>')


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


CSS = """
*{box-sizing:border-box;min-width:0}body{margin:0;background:#f3f5f6;color:#0d1b24;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:#0b6b50;text-underline-offset:3px}small{display:block;font-size:13px;color:#52616b}.ok{color:#0b6b50}.bad{color:#a3370b}
h1{margin:0;font-size:28px;line-height:1.2;letter-spacing:-.02em}h2{margin:0;font-size:19px}p{margin:0}header p{margin-top:4px;color:#52616b}
.app{display:flex;min-height:100vh}nav{flex:0 0 212px;background:#07131d;padding:22px 14px;display:flex;flex-direction:column;gap:4px}
.brand{color:#fff;font-weight:700;font-size:18px;padding:0 10px 14px}.brand span{color:#35e0b0}.group{padding:16px 12px 2px;font-size:13px;color:#93a7b3}
nav a{display:flex;align-items:center;min-height:44px;padding:0 12px;border-radius:10px;color:#dbe6ec;text-decoration:none;font-weight:500}nav a.on{background:#35e0b0;color:#04221a}
main{flex:1;padding:26px clamp(16px,3vw,36px) 40px;display:flex;flex-direction:column;gap:18px}
.split{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start}.col{flex:1 1 300px;display:grid;gap:18px}.col.wide{flex:999 1 500px}
.card{background:#fff;border:1px solid #dfe5e8;border-radius:14px;padding:18px;display:grid;gap:12px}form{display:grid;gap:10px}
label{font-size:13px;color:#52616b}input:not([type=radio]):not([type=hidden]),select,textarea{display:block;width:100%;margin-top:4px;min-height:44px;border:1px solid #8b9aa3;border-radius:10px;padding:9px 12px;font-family:inherit;font-size:16px;background:#fff;color:#0d1b24}
.pick{display:flex;gap:10px;align-items:flex-start;padding:6px 0;font-size:15px;color:#0d1b24}.pick input{width:20px;height:20px;margin:2px 0 0;accent-color:#0b6b50;flex:none}
:focus-visible{outline:3px solid #1c9bd8;outline-offset:2px}
button,.btn{font:inherit;display:inline-flex;align-items:center;justify-content:center;justify-self:start;min-height:44px;padding:0 16px;border:0;border-radius:10px;background:#0b6b50;color:#fff;font-weight:600;text-decoration:none;cursor:pointer}
.soft{background:#e3eaed;color:#0d1b24}.acts{display:flex;flex-wrap:wrap;gap:8px}.big{font-size:24px}
.msg{background:#dcf8ee;color:#084c39;border-radius:12px;padding:12px 16px;font-weight:500}.msg.note{background:#fff1d6;color:#5c3b00}
dl{margin:0;display:grid;grid-template-columns:auto 1fr;gap:8px 16px;font-size:14px}dt{color:#52616b}dd{margin:0;overflow-wrap:anywhere}
ul{list-style:none;margin:0;padding:0}.people li{border-top:1px solid #e9edef}.people a{display:block;padding:10px 8px;color:inherit;text-decoration:none}.people .on{background:#eefaf6}.people small{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.tag{font-style:normal;font-size:12px;border-radius:99px;padding:2px 9px;background:#e3eaed;margin-left:4px}.tag.warn{background:#fff1d6;color:#5c3b00}
.talk{display:grid;gap:10px;max-height:60vh;overflow:auto}.talk li{max-width:85%}.talk p{white-space:pre-wrap;overflow-wrap:anywhere;border-radius:12px;padding:9px 13px;background:#f3f5f6}
.talk .bot,.talk .shop{justify-self:end}.talk .bot p{background:#dcf8ee}.talk .shop p{background:#e2effa}
.mau{display:grid;gap:14px}.mau li{border-left:3px solid #35e0b0;padding-left:12px;display:grid;gap:6px}.mau p{white-space:pre-wrap}
.pair{display:flex;flex-wrap:wrap;gap:10px}.pair>div{flex:1 1 260px;background:#f3f5f6;border-radius:12px;padding:10px 13px}
.scroll{overflow-x:auto}table{border-collapse:collapse;font-size:14px}th,td{text-align:left;padding:7px 18px 7px 0;border-top:1px solid #e9edef}thead th{border:0;color:#52616b;font-weight:500}
@media(max-width:760px){.app{display:block}nav{flex-direction:row;flex-wrap:wrap;padding:12px}.group{display:none}.brand{width:100%;padding-bottom:6px}}
"""
