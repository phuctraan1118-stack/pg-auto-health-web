"""The chat on the website: /api/tu-van/ on the same service, Google keys and monthly limit as the Zalo assistant.

  GET  /api/tu-van/trang-thai   {bat}: whether the chat is shown
  POST /api/tu-van/chat         {phien, tin, don} -> {phien, tra_loi, phieu?, lien_he?}
  POST /api/tu-van/goi-lai      {phien, sdt}: a visitor asks to be called back

The assistant only opens the order form. The browser sends the filled form straight to /api/shop/orders, so names,
addresses and phone numbers in it never reach the AI service, and only the shop's payment webhooks can mark an order paid.
nginx must set X-Real-IP; the limits below rely on it.
"""
import json
import logging
import re
import secrets
import threading
import time
from datetime import datetime, timedelta, timezone

import zalo_ai

VN = timezone(timedelta(hours=7))
PREFIX = '/api/tu-van'
log = logging.getLogger('pgah-zalo.web')
MAX_TEXT = 1000
MAX_QTY = 50
PER_IP_HOUR = 40                # messages
PER_CHAT_DAY = 60
CALLS_PER_IP_HOUR = 3
AT_ONCE = 6                     # replies being written at the same time
SESSION = re.compile(r'^web-[0-9a-f]{32}$')
PHONE = re.compile(r'^(?:\+?84|0)[35789]\d{8}$')
TROUBLE = 'Em đang gặp trục trặc nên chưa trả lời được. Anh/chị thử lại sau ít phút, hoặc gọi 0965 000 068 giúp em.'
PAID = {'pending': 'đang chờ thanh toán, chưa được duyệt', 'paid': 'đã nhận đủ tiền, đơn đã được duyệt',
        'failed': 'thanh toán chưa thành công, chưa được duyệt', 'expired': 'hết hạn thanh toán, chưa được duyệt'}


def is_web(user_id):
    return user_id.startswith('web-')


class WebChat:
    def __init__(self, app):
        self.app, self.lock = app, threading.Lock()
        self.hits, self.busy = {}, set()

    @property
    def on(self):
        return bool(self.app.ai) and self.app.get('web_mode', 'on') == 'on'

    # ------------------------------------------------------------ limits
    @property
    def day_cap(self):
        """One day of the website may use a tenth of the monthly limit, so abuse here cannot silence Zalo."""
        return self.app.cap_usd / 10

    @staticmethod
    def today():
        return datetime.now(VN).strftime('web-%Y-%m-%d')

    def spent_today(self):
        with self.app.db() as db:
            row = db.execute('SELECT usd FROM spend WHERE month=?', (self.today(),)).fetchone()
        return row['usd'] if row else 0.0

    def spend(self, usd):
        self.app.add_spend(usd)
        with self.app.db() as db:
            db.execute('INSERT INTO spend(month,usd) VALUES(?,?) ON CONFLICT(month) DO UPDATE SET usd=usd+excluded.usd', (self.today(), usd))

    def allow(self, kind, ip, limit):
        now, key = time.time(), (kind, ip)
        with self.lock:
            stamps = [t for t in self.hits.get(key, ()) if t > now - 3600]
            allowed = len(stamps) < limit
            self.hits[key] = stamps + [now] if allowed else stamps
            if len(self.hits) > 5000:
                self.hits = {k: v for k, v in self.hits.items() if v and v[-1] > now - 3600}
        return allowed

    # ------------------------------------------------------------ requests
    def handle(self, name, raw, ip, same_site):
        if name not in ('chat', 'goi-lai'):
            return 404, {'loi': 'not_found'}
        if not same_site:
            return 403, {'loi': 'forbidden'}
        try:
            data = json.loads(raw)
            assert isinstance(data, dict)
        except (ValueError, AssertionError):
            return 400, {'loi': 'invalid_json'}
        if not self.on:
            return 503, {'loi': 'Khung chat đang tạm nghỉ. Anh/chị gọi 0965 000 068 giúp em.'}
        return self.chat(data, ip) if name == 'chat' else self.call_back(data, ip)

    def session(self, value):
        """The visitor's own chat, or a new one. Unknown ids are never adopted."""
        value = str(value or '')
        if SESSION.match(value):
            with self.app.db() as db:
                if db.execute('SELECT 1 FROM users WHERE id=?', (value,)).fetchone():
                    return value
        return 'web-' + secrets.token_hex(16)

    def add(self, user_id, role, text):
        with self.app.db() as db:
            self.app._add(db, user_id, role, 'text', text)

    def chat(self, data, ip):
        app, text = self.app, str(data.get('tin') or '').strip()
        if not text or len(text) > MAX_TEXT:
            return 422, {'loi': f'Tin nhắn dài từ 1 đến {MAX_TEXT} ký tự.'}
        if not self.allow('chat', ip, PER_IP_HOUR):
            return 429, {'loi': 'Anh/chị nhắn hơi nhanh. Đợi em một lát rồi nhắn tiếp, hoặc gọi 0965 000 068.', 'lien_he': True}
        user_id = self.session(data.get('phien'))
        with app.db() as db:
            sent = db.execute("SELECT COUNT(*) FROM messages WHERE user_id=? AND role='khach' AND at>?", (user_id, time.time() - 86400)).fetchone()[0]
        if sent >= PER_CHAT_DAY:
            return 429, {'loi': 'Hôm nay mình đã trao đổi khá nhiều. Anh/chị gọi 0965 000 068 để nhân viên hỗ trợ tiếp nhé.', 'lien_he': True}
        with self.lock:
            if user_id in self.busy:
                return 409, {'loi': 'Em đang trả lời câu trước, anh/chị đợi em một chút.'}
            if len(self.busy) >= AT_ONCE:
                return 503, {'loi': 'Đang có nhiều khách hỏi cùng lúc. Anh/chị thử lại sau ít giây giúp em.'}
            self.busy.add(user_id)
        try:
            self.add(user_id, 'khach', text)
            return self.answer(user_id, str(data.get('don') or ''))
        finally:
            with self.lock:
                self.busy.discard(user_id)

    def order_note(self, code):
        """What the assistant may know about the order placed in this chat. The code alone gives no personal data."""
        if not re.fullmatch(r'PG\d{8}', code):
            return ''
        row = self.app.order_row(code)
        if not row:
            return ''
        amount = f'{row["amount"]:,}đ'.replace(',', '.')
        return f'\n\nĐƠN TRONG KHUNG CHAT: mã {code}, {row["qty"]} bộ, {amount}, {PAID.get(row["status"], "chưa rõ trạng thái")}.'

    def answer(self, user_id, order):
        app, out, wanted = self.app, {'phien': user_id}, []

        def open_form(qty, ref, name, address, ward, province):
            n = int(qty)
            if not 1 <= n <= MAX_QTY:
                return {'loi': f'Mỗi đơn từ 1 đến {MAX_QTY} bộ. Cần nhiều hơn thì chuyển nhân viên.'}
            out['phieu'] = {'so_bo': n, 'ma': re.sub(r'[^A-Z0-9]', '', ref.upper())[:16], 'ten': name[:80], 'dia_chi': address[:200],
                            'xa': ward[:80], 'tinh': province[:80]}
            return {'ket_qua': 'Phiếu đặt hàng đã mở trong khung chat, chưa có đơn nào được tạo.'}

        def to_person(reason, summary):
            wanted.append(f'{zalo_ai.REASONS.get(reason, "Khác")}: {app.mask(summary)}'[:300])
            return {'ket_qua': 'Khung chat đã hiện nút gọi, nút Zalo của nhân viên và ô để lại số điện thoại'}
        try:
            if app.cap_reached():
                raise zalo_ai.AiError('Đã hết hạn mức AI của tháng')
            if self.spent_today() >= self.day_cap:
                raise zalo_ai.AiError('Website đã hết hạn mức AI của ngày')
            text = app.ai.reply(app.model, app.answers(), app.history(user_id), datetime.now(VN),
                                {'tra_don': lambda code, last4: app.find_order(user_id, code, last4), 'chuyen_nhan_vien': to_person,
                                 'mo_don_hang': open_form}, self.spend, channel='web', note=self.order_note(order), thinking='low')
        except zalo_ai.AiError as exc:
            log.warning('no AI reply: %s', exc)
            return 200, {'phien': user_id, 'tra_loi': TROUBLE, 'lien_he': True}
        self.add(user_id, 'bot', text)
        app.add_spend(0, 1)
        if wanted:
            out['lien_he'] = True
            with app.db() as db:
                db.execute('UPDATE users SET waiting=? WHERE id=?', (wanted[0], user_id))
        return 200, {**out, 'tra_loi': text}

    def call_back(self, data, ip):
        phone = re.sub(r'[\s.\-()]', '', str(data.get('sdt') or ''))
        if not PHONE.match(phone):
            return 422, {'loi': 'Số điện thoại Việt Nam chưa đúng.'}
        if not self.allow('call', ip, CALLS_PER_IP_HOUR):
            return 429, {'loi': 'Shop đã nhận số của anh/chị. Cần gấp, anh/chị gọi 0965 000 068.'}
        user_id = self.session(data.get('phien'))
        self.add(user_id, 'khach', '[khách để lại số điện thoại để shop gọi lại]')
        with self.app.db() as db:
            db.execute('INSERT INTO callbacks(at,user_id,phone) VALUES(?,?,?)', (time.time(), user_id, phone))
            why = db.execute('SELECT waiting FROM users WHERE id=?', (user_id,)).fetchone()['waiting']
            if not why:
                db.execute("UPDATE users SET waiting='Khách web muốn shop gọi lại' WHERE id=?", (user_id,))
        base = self.app.cfg.public_base
        self.app.telegram('Khách trên website muốn shop gọi lại' + (f'\n{why}' if why else '') + '\nSố điện thoại xem trong trang quản trị.',
                          [{'text': 'Xem số và hội thoại', 'url': f'{base}/api/zalo/admin?u={user_id}#chat'}])
        return 200, {'phien': user_id, 'ok': True}
