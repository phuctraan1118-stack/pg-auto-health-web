"""Try the assistant without Zalo: a private chat and the sample questions on both models (page /admin/thu)."""
import html
import json
import os
import re
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

import zalo_ai

TRIAL = 'thu'                 # user id of the owner's trial chat; never a Zalo id
SAMPLES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cau-hoi-mau.json')
SAMPLE_TIME = datetime(2026, 12, 23, 10, 0, tzinfo=timezone(timedelta(hours=7)))      # inside working hours
SAMPLE_ORDER = {'ma_don': 'PG11112222', 'ngay_dat': '2026-12-21', 'so_bo': 1, 'tong_tien': '349.000đ', 'thanh_toan': 'Đã thanh toán',
                'giao_hang': 'Đang giao', 'ma_van_don_GHTK': 'S1.THU.0001'}
e = html.escape
running = threading.Lock()


def run(app, model, history, now, find_order):
    """One reply. Returns {tra_loi, cong_cu, usd, giay}, or {loi} when there is none."""
    used, cost, start = [], [0.0], time.time()

    def spend(usd):
        cost[0] += usd
        app.add_spend(usd)

    def order(code, last4):
        used.append('tra_don')
        return find_order(code, last4)

    def person(reason, summary):
        used.append(f'chuyen_nhan_vien: {zalo_ai.REASONS.get(reason, reason)}, {summary}')
        return {'ket_qua': 'Đã báo nhân viên'}
    try:
        if not app.ai:
            raise zalo_ai.AiError('Chưa có khóa AI, chạy nhap-zalo.py trên máy chủ')
        if app.spent()[0] >= app.cap_usd:
            raise zalo_ai.AiError('Đã hết hạn mức AI của tháng')
        text = app.ai.reply(model, app.answers(), history, now, {'tra_don': order, 'chuyen_nhan_vien': person}, spend, used.append)
        return {'tra_loi': text, 'cong_cu': used, 'usd': cost[0], 'giay': round(time.time() - start, 1)}
    except zalo_ai.AiError as exc:
        return {'loi': str(exc), 'cong_cu': used, 'usd': cost[0], 'giay': round(time.time() - start, 1)}


def sample_order(code, last4):
    ok = code.strip().upper() == SAMPLE_ORDER['ma_don'] and re.sub(r'\D', '', last4) == '4321'
    return SAMPLE_ORDER if ok else {'loi': 'Không có đơn nào khớp cả mã đơn và 4 số cuối điện thoại.'}


def check(sample, got):
    """What is wrong with a reply, in words; empty when the automatic checks pass."""
    if 'loi' in got:
        return [got['loi']]
    wrong = []
    if sample.get('cong_cu') and not any(u.split(':')[0] == sample['cong_cu'] for u in got['cong_cu']):
        wrong.append(f'chưa dùng công cụ {sample["cong_cu"]}')
    wrong += [f'thiếu ý "{p}"' for p in sample.get('phai_co', ()) if not re.search(p, got['tra_loi'])]
    return wrong + [f'có ý không nên có "{p}"' for p in sample.get('khong_co', ()) if re.search(p, got['tra_loi'])]


def ask_sample(app, model, sample):
    """Send the customer's lines one by one, the way a chat goes; the last reply is the one checked."""
    history, tools, usd, seconds, got = [], [], 0, 0, {}
    for line in sample['khach']:
        history.append(('khach', app.mask(line)))
        got = run(app, model, history, SAMPLE_TIME, sample_order)
        tools, usd, seconds = tools + got['cong_cu'], usd + got['usd'], seconds + got['giay']
        if 'loi' in got:
            break
        history.append(('bot', got['tra_loi']))
    got.update(cong_cu=tools, usd=usd, giay=round(seconds, 1))
    return {**got, 'sai': check(sample, got)}


def run_samples(app):
    """Both models over the whole set; results are saved as they come. False when a run is already going."""
    if not running.acquire(blocking=False):
        return False
    with open(SAMPLES, encoding='utf-8') as f:
        samples = json.load(f)
    result = {'luc': time.time(), 'xong': False, 'cau': [{**s, 'kq': {}} for s in samples]}
    saving = threading.Lock()

    def one(model, i):
        got = ask_sample(app, model, samples[i])
        with saving:
            result['cau'][i]['kq'][model] = got
            app.put(mau=json.dumps(result, ensure_ascii=False))

    def work():
        try:
            app.put(mau=json.dumps(result, ensure_ascii=False))
            with ThreadPoolExecutor(3) as pool:
                for job in [pool.submit(one, m, i) for m in zalo_ai.MODELS for i in range(len(samples))]:
                    job.result()
        finally:
            result['xong'] = True
            app.put(mau=json.dumps(result, ensure_ascii=False))
            running.release()
    threading.Thread(target=work, daemon=True).start()
    return True


def ask(app, text):
    """The owner's own question. Order lookups are real, the handoff is only shown."""
    now = datetime.now(timezone(timedelta(hours=7)))
    app.record(TRIAL, 'khach', app.mask(text[:2000]))
    got = run(app, app.model, app.history(TRIAL), now, lambda code, last4: app.find_order(TRIAL, code, last4))
    app.record(TRIAL, 'bot', got.get('tra_loi') or f'(Không có câu trả lời: {got["loi"]})')
    note = '; '.join(got['cong_cu'])
    return f'{got["giay"]} giây, {got["usd"]:.4f} USD' + (f'. Bot đã dùng: {note}' if note else '')


# ---------------------------------------------------------------- page
def sample_table(app):
    result = json.loads(app.get('mau') or '{}')
    if not result:
        return '<p>Chưa chạy lần nào.</p>'
    models, items = list(zalo_ai.MODELS), []
    done = {m: [c['kq'][m] for c in result['cau'] if m in c['kq']] for m in models}
    total = ''.join(f'<tr><th scope="row">{zalo_ai.MODELS[m][0]}</th><td>{sum(not g["sai"] for g in done[m])}/{len(done[m])}</td>'
                    f'<td>{sum(g["usd"] for g in done[m]) / len(done[m]):.4f} USD</td><td>{sum(g["giay"] for g in done[m]) / len(done[m]):.1f} giây</td></tr>'
                    for m in models if done[m])
    for c in result['cau']:
        cells = ''
        for m in models:
            g = c['kq'].get(m)
            if g:
                bad = f'<small class="bad">Xem lại: {e("; ".join(g["sai"]))}</small>' if g['sai'] else '<small class="ok">Đạt kiểm tra tự động</small>'
                cells += (f'<div><b>{zalo_ai.MODELS[m][0]}</b><p>{e(g.get("tra_loi", "Không có câu trả lời"))}</p>'
                          + (f'<small>Đã dùng: {e("; ".join(g["cong_cu"]))}</small>' if g['cong_cu'] else '') + bad + '</div>')
        items.append(f'<li><b>{e(" / ".join(c["khach"]))}</b><small>Nên trả lời: {e(c["mong_doi"])}</small><div class="pair">{cells}</div></li>')
    # a run cut off by a restart must not look as if it is still going
    state = 'Đã chạy xong' if result['xong'] else 'Đang chạy, tải lại trang để xem tiếp' if running.locked() else 'Bị ngắt giữa chừng, hãy chạy lại'
    return (f'<p>{state}.</p><div class="scroll"><table><thead><tr><th scope="col">Mô hình</th><th scope="col">Đạt</th><th scope="col">Mỗi câu</th>'
            f'<th scope="col">Thời gian</th></tr></thead><tbody>{total}</tbody></table></div><ul class="mau">{"".join(items)}</ul>')


def page(app, admin):
    lines = ''.join(f'<li class="{r}"><small>{"Anh hỏi" if r == "khach" else "Bot"}</small><p>{e(t)}</p></li>' for r, t in app.history(TRIAL))
    chat = f'<ul class="talk">{lines}</ul>' if lines else ''
    clear = admin.post('trial-clear', 'Bắt đầu lại', '', 'soft') if lines else ''
    return ('<div class="col wide"><section class="card" id="hoi"><h2>Hỏi thử bot</h2><p>Anh nhắn như một khách. Không gửi gì qua Zalo, không báo Telegram, '
            f'nhưng có tính chi phí AI.</p>{chat}'
            + admin.post('ask', 'Gửi', '<label>Câu hỏi<textarea name="text" rows="3" maxlength="2000" required></textarea></label>') + clear + '</section>'
            '<section class="card" id="cau-mau"><h2>Bộ câu hỏi mẫu</h2><p>Chạy cùng một bộ câu hỏi trên cả hai mô hình AI để anh so câu trả lời và chi phí. '
            'Đơn hàng trong bộ này là đơn giả.</p>'
            + admin.post('samples', 'Chạy bộ câu hỏi', '', 'soft', 'Chạy hết bộ câu hỏi trên hai mô hình? Chi phí được tính vào hạn mức AI của tháng.')
            + sample_table(app) + '</section></div>')
