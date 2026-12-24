#!/usr/bin/env python3
"""Zalo OA assistant for the PG Auto Health shop. Separate from the shop service: if this stops, orders still work.

Behind nginx at /api/zalo/ (proxy_pass http://127.0.0.1:8791; keeps the prefix). Python 3.10+, standard
library only. Secrets come from /etc/pgah-zalo.env only; the OA token pair lives in the bot's database, because
Zalo replaces the refresh token on every use.

  GET  /api/zalo/health          liveness, no secrets
  POST /api/zalo/webhook         Zalo events (X-ZEvent-Signature)
  *    /api/tu-van/...           the chat on the website, see zalo_web.py
  GET  /api/zalo/admin[...]      settings, conversations, shop answers (Basic auth, same password as the shop admin)

Customer phone numbers and email addresses are masked before anything is stored or sent to the AI service.
"""
import base64
import contextlib
import hashlib
import hmac
import json
import logging
import os
import re
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import zalo_admin
import zalo_ai
import zalo_gemini
import zalo_trial
import zalo_web

VN = timezone(timedelta(hours=7))
PREFIX = '/api/zalo'
log = logging.getLogger('pgah-zalo')

QUIET_SECONDS = 4               # wait for the customer to finish typing several messages
SHOP_PAUSE = 12 * 3600          # the bot keeps quiet after a person answered in OA Manager
HANDOFF_EVERY = 30 * 60         # at most one Telegram message per customer in this time
SORRY_EVERY = 12 * 3600
MAX_AGE = 24 * 3600             # older questions (long outage) go to a person
INTRO_AGAIN = 30 * 86400
KEEP_DAYS = 90
HISTORY_DAYS = 7
HISTORY_MESSAGES = 30
REPLIES_PER_DAY = 40            # per customer
LOOKUPS_PER_DAY = 5             # failed order lookups, per customer and per order code
TOKEN_AGE = 20 * 3600           # Zalo access tokens last 25 hours
ZALO_LIMIT = 1900               # Zalo accepts 2,000 characters

INTRO = 'Em là trợ lý tự động của PG Auto Health. Câu nào em chưa trả lời được, nhân viên shop sẽ vào trả lời ngay tại đây.'
SORRY = ('Em đã nhận được tin và báo nhân viên shop. Shop sẽ trả lời anh/chị tại đây trong giờ làm việc '
         '(8:00–17:30, thứ Hai đến thứ Bảy). Cần gấp, anh/chị gọi 0965 000 068 giúp em.')
ONLY_TEXT = 'Em chưa xem được loại tin này nên đã báo nhân viên shop. Anh/chị gõ giúp em câu hỏi bằng chữ thì em trả lời được ngay ạ.'

PHONE = re.compile(r'(?<![A-Za-z0-9])(?:\+?84|0)(?:[\s.\-]?\d){8}[\s.\-]?\d(?!\d)')
EMAIL = re.compile(r'[^\s@<>()]+@[^\s@<>()]+\.[A-Za-z]{2,}')
ORDER_CODE = re.compile(r'^PG[A-Z0-9]{6,16}$')
PAY = {'pending': 'Chờ thanh toán', 'paid': 'Đã thanh toán', 'failed': 'Thanh toán lỗi', 'expired': 'Hết hạn thanh toán'}
SHIP = {'new': 'Shop đang chuẩn bị hàng', 'shipped': 'Đang giao', 'done': 'Đã giao', 'cancelled': 'Đã hủy', 'returned': 'Đã hoàn hàng'}

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
  id TEXT PRIMARY KEY,
  tester INTEGER NOT NULL DEFAULT 0,
  last_at REAL NOT NULL,              -- unix time of the last message, either side
  paused_until REAL NOT NULL DEFAULT 0,
  intro_at REAL NOT NULL DEFAULT 0,
  handoff_at REAL NOT NULL DEFAULT 0, -- last Telegram message about this customer
  sorry_at REAL NOT NULL DEFAULT 0,
  waiting TEXT                        -- why a person is needed; cleared when the shop answers
);
CREATE TABLE IF NOT EXISTS messages (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  zalo_id TEXT UNIQUE,                -- Zalo resends events; the second copy is ignored
  user_id TEXT NOT NULL,
  at REAL NOT NULL,
  role TEXT NOT NULL,                 -- khach | bot | shop
  kind TEXT NOT NULL DEFAULT 'text',
  text TEXT NOT NULL,                 -- masked
  todo INTEGER NOT NULL DEFAULT 0,    -- 1 = waiting for the bot
  tries INTEGER NOT NULL DEFAULT 0,
  error TEXT
);
CREATE INDEX IF NOT EXISTS messages_user ON messages(user_id, id);
CREATE TABLE IF NOT EXISTS answers (id INTEGER PRIMARY KEY AUTOINCREMENT, question TEXT NOT NULL, answer TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS settings (key TEXT PRIMARY KEY, value TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS spend (month TEXT PRIMARY KEY, usd REAL NOT NULL, replies INTEGER NOT NULL DEFAULT 0);
CREATE TABLE IF NOT EXISTS callbacks (  -- numbers website visitors left on purpose, to be called back
  id INTEGER PRIMARY KEY AUTOINCREMENT, at REAL NOT NULL, user_id TEXT NOT NULL, phone TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS lookups (at REAL NOT NULL, user_id TEXT NOT NULL, code TEXT NOT NULL);
"""


def env(name, default=''):
    return os.environ.get(name, default).strip()


def mask(text):
    """Phone numbers keep the last four digits (needed to look up an order); email addresses go entirely."""
    text = PHONE.sub(lambda m: '[SĐT ***' + re.sub(r'\D', '', m.group(0))[-4:] + ']', text)
    return EMAIL.sub('[email]', text)


def split_text(text):
    parts = []
    while len(text) > ZALO_LIMIT:
        cut = max(text.rfind('\n', 0, ZALO_LIMIT), text.rfind('. ', 0, ZALO_LIMIT) + 1)
        cut = cut if cut > ZALO_LIMIT // 2 else ZALO_LIMIT
        parts.append(text[:cut].strip())
        text = text[cut:].strip()
    return [p for p in parts + [text] if p]


class Config:
    def __init__(self):
        self.port = int(env('LISTEN_PORT', '8791'))
        self.data_dir = env('DATA_DIR', '/var/lib/pgah-zalo')
        self.orders_db = env('ORDERS_DB', '/var/lib/pgah-shop/orders.db')
        self.public_base = env('PUBLIC_BASE', 'https://pgautohealth.com').rstrip('/')
        self.admin_password = env('ADMIN_PASSWORD')
        self.shop_base = env('SHOP_BASE', 'http://127.0.0.1:8790').rstrip('/')
        self.app_id = env('ZALO_APP_ID')
        self.app_secret = env('ZALO_APP_SECRET')
        self.oa_secret = env('ZALO_OA_SECRET')
        self.api_base = env('ZALO_API_BASE', 'https://openapi.zalo.me').rstrip('/')
        self.oauth_base = env('ZALO_OAUTH_BASE', 'https://oauth.zaloapp.com').rstrip('/')
        self.ai_keys = [k for k in env('GOOGLE_API_KEYS').split(',') if k.strip()]
        self.ai_base = env('GEMINI_BASE') or zalo_gemini.BASE
        self.ai_effort = env('AI_EFFORT') or 'medium'
        self.tg_base = env('TELEGRAM_ENDPOINT') or 'https://api.telegram.org'
        self.tg_token = env('TELEGRAM_BOT_TOKEN')
        self.tg_chat = env('TELEGRAM_CHAT_ID')


class ZaloError(Exception):
    """Safe to show and log: never contains a token."""

    def __init__(self, text, code=None):
        super().__init__(text)
        self.code = code


def http_json(url, data, headers, timeout=15):
    req = urllib.request.Request(url, data=data, headers={'User-Agent': 'pgah-zalo/1.0', **headers})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as res:
            body = res.read()
    except urllib.error.HTTPError as exc:
        body = exc.read()
    value = json.loads(body)
    if not isinstance(value, dict):
        raise ValueError('not an object')
    return value


class App:
    def __init__(self, cfg, quiet=QUIET_SECONDS):
        self.cfg, self.quiet = cfg, quiet
        os.makedirs(cfg.data_dir, exist_ok=True)
        self.db_path = os.path.join(cfg.data_dir, 'zalo.db')
        with self.db() as db:
            db.executescript(SCHEMA)
        self.gemini = zalo_gemini.Gemini(cfg.ai_keys, cfg.ai_base, self.telegram)
        self.ai = zalo_ai.Assistant(self.gemini, cfg.ai_effort) if self.gemini.keys else None
        self.token_lock = threading.Lock()
        self.busy, self.busy_lock = set(), threading.Lock()
        self.wake = threading.Event()
        self.pool = ThreadPoolExecutor(4)
        self.cleaned_at = 0
        self.take_new_refresh_token()
        self.web = zalo_web.WebChat(self)

    # ------------------------------------------------------------ storage
    @contextlib.contextmanager
    def db(self):
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        try:
            db.execute('PRAGMA journal_mode=WAL')
            with db:
                yield db
        finally:
            db.close()

    def get(self, key, default=''):
        with self.db() as db:
            row = db.execute('SELECT value FROM settings WHERE key=?', (key,)).fetchone()
        return row['value'] if row else default

    def put(self, **values):
        with self.db() as db:
            db.executemany('INSERT OR REPLACE INTO settings(key,value) VALUES(?,?)', [(k, str(v)) for k, v in values.items()])

    @property
    def mode(self):
        return self.get('mode', 'test')         # off | test | on

    @property
    def model(self):
        model = self.get('model', zalo_ai.DEFAULT_MODEL)
        return model if model in zalo_ai.MODELS else zalo_ai.DEFAULT_MODEL

    @property
    def cap_usd(self):
        return float(self.get('cap_usd', '10'))

    @staticmethod
    def month():
        return datetime.now(VN).strftime('%Y-%m')

    def spent(self):
        with self.db() as db:
            row = db.execute('SELECT usd, replies FROM spend WHERE month=?', (self.month(),)).fetchone()
        return (row['usd'], row['replies']) if row else (0.0, 0)

    def add_spend(self, usd, replies=0):
        with self.db() as db:
            db.execute('INSERT INTO spend(month,usd,replies) VALUES(?,?,?) ON CONFLICT(month) DO UPDATE SET'
                       ' usd=usd+excluded.usd, replies=replies+excluded.replies', (self.month(), usd, replies))

    # ------------------------------------------------------------ Zalo token
    def take_new_refresh_token(self):
        """nhap-zalo.py leaves a new refresh token in a file; it moves into the database and the file goes away."""
        path = os.path.join(self.cfg.data_dir, 'refresh-moi')
        try:
            with open(path, encoding='utf-8') as f:
                token = f.read().strip()
        except FileNotFoundError:
            return
        if token:
            self.put(refresh_token=token, access_token='', token_at=0, token_error='')
        os.remove(path)

    def access_token(self, refused=None):
        """Current token. `refused`: the token Zalo just rejected, so a new one is needed."""
        with self.token_lock:                  # a refresh token works once, so only one refresh at a time
            token = self.get('access_token')
            if token and token != refused and time.time() - float(self.get('token_at', '0')) < TOKEN_AGE:
                return token
            refresh = self.get('refresh_token')
            if not (refresh and self.cfg.app_id and self.cfg.app_secret):
                raise ZaloError('Chưa nối Zalo OA.')
            data = urllib.parse.urlencode({'refresh_token': refresh, 'app_id': self.cfg.app_id, 'grant_type': 'refresh_token'}).encode()
            try:
                res = http_json(self.cfg.oauth_base + '/v4/oa/access_token', data,
                                {'secret_key': self.cfg.app_secret, 'Content-Type': 'application/x-www-form-urlencoded'})
            except Exception as exc:
                raise ZaloError(f'Không gọi được Zalo để lấy mã mới ({type(exc).__name__}).') from None
            if not res.get('access_token') or not res.get('refresh_token'):
                error = f'Zalo không cấp mã mới (lỗi {res.get("error", "?")}). Cần chạy lại nhap-zalo.py.'
                if self.get('token_error') != error:
                    self.put(token_error=error)
                    self.telegram('Bot Zalo mất kết nối với OA. ' + error)
                raise ZaloError(error)
            self.put(access_token=res['access_token'], refresh_token=res['refresh_token'], token_at=time.time(), token_error='')
            return res['access_token']

    def send_zalo(self, user_id, text):
        body = json.dumps({'recipient': {'user_id': user_id}, 'message': {'text': text}}).encode()
        token = self.access_token()
        for attempt in (1, 2):
            try:
                res = http_json(self.cfg.api_base + '/v3.0/oa/message/cs', body, {'access_token': token, 'Content-Type': 'application/json'})
            except Exception as exc:            # may have been delivered, so never sent again
                raise ZaloError(f'Không gọi được Zalo ({type(exc).__name__}).') from None
            code = res.get('error')
            if code == 0:
                return (res.get('data') or {}).get('message_id')
            if code in (-216, -220, -124) and attempt == 1:
                token = self.access_token(refused=token)
                continue
            raise ZaloError(f'Zalo báo lỗi {code}: {str(res.get("message") or "")[:120]}', code)

    # ------------------------------------------------------------ Telegram
    def telegram(self, text, buttons=None):
        c = self.cfg
        if not (c.tg_token and c.tg_chat):
            return False
        payload = {'chat_id': c.tg_chat, 'text': text, 'reply_markup': {'inline_keyboard': [buttons or [
            {'text': 'Trả lời trong Zalo OA', 'url': 'https://oa.zalo.me/chatv2'},
            {'text': 'Xem hội thoại', 'url': c.public_base + PREFIX + '/admin'}]]}}
        try:
            if http_json(f'{c.tg_base.rstrip("/")}/bot{c.tg_token}/sendMessage', json.dumps(payload).encode(),
                         {'Content-Type': 'application/json'}).get('ok'):
                return True
            log.warning('telegram refused the message')
        except Exception as exc:
            log.warning('telegram failed: %s', type(exc).__name__)
        return False

    def handoff(self, user_id, reason, summary):
        """Ask the owner to answer. The customer stays marked as waiting even when Telegram is quiet."""
        now = time.time()
        with self.db() as db:
            last = db.execute('SELECT handoff_at FROM users WHERE id=?', (user_id,)).fetchone()['handoff_at']
            db.execute('UPDATE users SET waiting=? WHERE id=?', (f'{reason}: {summary}'[:300], user_id))
        if now - last < HANDOFF_EVERY:
            return
        if self.telegram(f'Khách Zalo cần anh trả lời (khách {user_id[-4:]})\n{reason}: {mask(summary)[:400]}'):
            with self.db() as db:
                db.execute('UPDATE users SET handoff_at=? WHERE id=?', (now, user_id))

    # ------------------------------------------------------------ orders (read only)
    def order_row(self, code):
        orders = sqlite3.connect(f'file:{urllib.parse.quote(self.cfg.orders_db)}?mode=rw', uri=True, timeout=5)
        try:
            orders.row_factory = sqlite3.Row
            orders.execute('PRAGMA query_only=ON')
            return orders.execute('SELECT created_at, status, fulfilment, qty, amount, ship_label, phone FROM orders WHERE code=?', (code,)).fetchone()
        finally:
            orders.close()

    def find_order(self, user_id, code, last4):
        code, last4 = re.sub(r'\s', '', code).upper(), re.sub(r'\D', '', last4)
        wrong = {'loi': 'Không có đơn nào khớp cả mã đơn và 4 số cuối điện thoại. Nhờ khách xem lại mã đơn trong email hoặc trang kết quả đặt hàng.'}
        if not ORDER_CODE.match(code) or len(last4) != 4:
            return wrong
        since = time.time() - 86400
        with self.db() as db:
            tried = db.execute('SELECT COALESCE(SUM(user_id=?),0) a, COALESCE(SUM(code=?),0) b FROM lookups WHERE at>?',
                               (user_id, code, since)).fetchone()
        if max(tried['a'], tried['b']) >= LOOKUPS_PER_DAY:
            return {'loi': 'Đã thử sai nhiều lần, hôm nay không tra được nữa. Chuyển nhân viên.'}
        row = self.order_row(code)
        if not row or not hmac.compare_digest(re.sub(r'\D', '', row['phone'])[-4:], last4):
            with self.db() as db:
                db.execute('INSERT INTO lookups(at,user_id,code) VALUES(?,?,?)', (time.time(), user_id, code))
            return wrong
        out = {'ma_don': code, 'ngay_dat': row['created_at'][:10], 'so_bo': row['qty'], 'tong_tien': f'{row["amount"]:,}đ'.replace(',', '.'),
               'thanh_toan': PAY.get(row['status'], 'Chưa rõ')}
        if row['status'] == 'paid':
            out['giao_hang'] = SHIP.get(row['fulfilment'], 'Chưa rõ')
            if row['ship_label'] and row['fulfilment'] in ('new', 'shipped'):
                out['ma_van_don_GHTK'] = row['ship_label']
        return out

    # ------------------------------------------------------------ incoming events
    def signature_ok(self, raw, timestamp, header):
        c = self.cfg
        if not (c.app_id and c.oa_secret and header):
            return False
        expected = hashlib.sha256(c.app_id.encode() + raw + str(timestamp).encode() + c.oa_secret.encode()).hexdigest()
        return hmac.compare_digest(expected.encode(), header.strip().lower().removeprefix('mac').lstrip(' =').encode())

    def handle_event(self, raw, header):
        """True when the event was genuine. Zalo wants 200 within two seconds, so replies happen in the worker."""
        try:
            ev = json.loads(raw)
            name, stamp = ev['event_name'], ev['timestamp']
        except (ValueError, KeyError, TypeError):
            return False
        if not self.signature_ok(raw, stamp, header) or str(ev.get('app_id')) != self.cfg.app_id:
            self.put(bad_signature_at=time.time())
            log.warning('event with a wrong signature ignored')
            return False
        self.put(event_at=time.time())
        message = ev.get('message') if isinstance(ev.get('message'), dict) else {}
        if name == 'user_withdraw':             # Zalo passes on a customer's request to delete their data
            if ev.get('user_id'):
                self.forget(str(ev['user_id']))
        elif name.startswith('user_send_'):
            self.incoming(str(ev['sender']['id']), name[10:], message)
        elif name.startswith('oa_send_') and (ev.get('sender') or {}).get('admin_id'):
            self.shop_answered(str(ev['recipient']['id']), name[8:], message)
        return True

    def _add(self, db, user_id, role, kind, text, zalo_id=None, todo=0):
        now = time.time()
        added = db.execute('INSERT OR IGNORE INTO messages(zalo_id,user_id,at,role,kind,text,todo) VALUES(?,?,?,?,?,?,?)',
                           (zalo_id, user_id, now, role, kind, mask(text)[:4000], todo)).rowcount
        if added:
            db.execute('INSERT INTO users(id,last_at) VALUES(?,?) ON CONFLICT(id) DO UPDATE SET last_at=excluded.last_at', (user_id, now))
        return added

    def allowed(self, user):
        mode = self.mode
        return mode == 'on' or (mode == 'test' and bool(user and user['tester']))

    def incoming(self, user_id, kind, message):
        text = str(message.get('text') or '') if kind in ('text', 'link') else ''
        with self.db() as db:
            user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
        mine = self.allowed(user) and not (user and user['paused_until'] > time.time())
        with self.db() as db:
            self._add(db, user_id, 'khach', kind, text or f'[khách gửi {kind}]', message.get('msg_id'), int(mine))
        self.wake.set()

    def shop_answered(self, user_id, kind, message):
        with self.db() as db:
            if self._add(db, user_id, 'shop', kind, str(message.get('text') or f'[shop gửi {kind}]'), message.get('msg_id')):
                db.execute('UPDATE users SET paused_until=?, waiting=NULL WHERE id=?', (time.time() + SHOP_PAUSE, user_id))
                db.execute('UPDATE messages SET todo=0 WHERE user_id=?', (user_id,))

    def forget(self, user_id):
        with self.db() as db:
            for table, column in (('messages', 'user_id'), ('callbacks', 'user_id'), ('lookups', 'user_id'), ('users', 'id')):
                db.execute(f'DELETE FROM {table} WHERE {column}=?', (user_id,))

    # ------------------------------------------------------------ answering
    mask = staticmethod(mask)

    def record(self, user_id, role, text):
        with self.db() as db:
            db.execute('INSERT INTO messages(user_id,at,role,text) VALUES(?,?,?,?)', (user_id, time.time(), role, text))

    def history(self, user_id, last_id=2 ** 62):
        """[(role, text)] oldest first: what the assistant gets to read."""
        with self.db() as db:
            return [tuple(r) for r in db.execute(
                'SELECT role, text FROM (SELECT id, role, text FROM messages WHERE user_id=? AND id<=? AND at>? AND error IS NULL'
                ' ORDER BY id DESC LIMIT ?) ORDER BY id', (user_id, last_id, time.time() - HISTORY_DAYS * 86400, HISTORY_MESSAGES))]

    def answers(self):
        with self.db() as db:
            return [(r['question'], r['answer']) for r in db.execute('SELECT * FROM answers ORDER BY id')]

    def cap_reached(self):
        """The monthly limit covers Zalo and the website together. Tells the owner once a month."""
        if self.spent()[0] < self.cap_usd:
            return False
        if self.get('cap_told') != self.month():
            self.put(cap_told=self.month())
            self.telegram(f'Bot tư vấn (Zalo và website) đã dùng hết hạn mức AI tháng này ({self.cap_usd:g} USD) và ngừng trả lời. Tăng hạn mức trong trang quản trị.')
        return True

    def due(self):
        with self.db() as db:
            rows = db.execute('SELECT user_id, MAX(at) newest FROM messages WHERE todo=1 GROUP BY user_id').fetchall()
        return [r['user_id'] for r in rows if time.time() - r['newest'] >= self.quiet]

    def say(self, user_id, text):
        """Send and record. False when Zalo did not take it."""
        for part in split_text(text):
            try:
                zalo_id = self.send_zalo(user_id, part)
                error = None
            except ZaloError as exc:
                zalo_id, error = None, str(exc)
                log.warning('reply not sent: %s', error)
            with self.db() as db:
                self._add(db, user_id, 'bot', 'text', part, zalo_id)
                if error:
                    db.execute('UPDATE messages SET error=? WHERE id=(SELECT MAX(id) FROM messages WHERE user_id=?)', (error, user_id))
            if error:
                self.handoff(user_id, 'Bot không gửi được tin', error)
                return False
        return True

    def sorry(self, user_id, why, text=SORRY):
        self.handoff(user_id, why, 'xem tin của khách trong Zalo OA')
        if text is SORRY:
            with self.db() as db:
                last = db.execute('SELECT sorry_at FROM users WHERE id=?', (user_id,)).fetchone()['sorry_at']
                if time.time() - last < SORRY_EVERY:
                    return
                db.execute('UPDATE users SET sorry_at=? WHERE id=?', (time.time(), user_id))
        self.say(user_id, text)

    def answer(self, user_id):
        with self.db() as db:
            todo = db.execute('SELECT * FROM messages WHERE user_id=? AND todo=1 ORDER BY id', (user_id,)).fetchall()
            user = db.execute('SELECT * FROM users WHERE id=?', (user_id,)).fetchone()
            if not todo or not user:
                return
            last_id = todo[-1]['id']
            db.execute('UPDATE messages SET tries=tries+1 WHERE user_id=? AND todo=1', (user_id,))
            sent_today = db.execute("SELECT COUNT(*) FROM messages WHERE user_id=? AND role='bot' AND at>?",
                                    (user_id, time.time() - 86400)).fetchone()[0]

        def close():
            """Take the messages off the list. False when a person answered or the bot was switched off meanwhile."""
            with self.db() as db:
                taken = db.execute('UPDATE messages SET todo=0 WHERE user_id=? AND id<=? AND todo=1', (user_id, last_id)).rowcount
            return bool(taken)

        if not self.allowed(user) or user['paused_until'] > time.time():
            close()
            return
        problem = text = None
        if not any(m['kind'] in ('text', 'link') for m in todo):
            # a sticker alone is a thank-you, not a question
            if close() and sent_today < REPLIES_PER_DAY and any(m['kind'] != 'sticker' for m in todo):
                self.sorry(user_id, 'Khách gửi ảnh hoặc tệp', ONLY_TEXT)
            return
        if todo[0]['tries'] >= 2:
            problem = 'Bot lỗi khi trả lời'
        elif time.time() - todo[0]['at'] > MAX_AGE:
            problem = 'Tin cũ hơn một ngày'
        elif sent_today >= REPLIES_PER_DAY:
            problem = 'Khách nhắn quá nhiều trong ngày'
        elif not self.ai:
            problem = 'Chưa có khóa AI'
        elif self.cap_reached():
            problem = 'Đã hết hạn mức chi phí AI của tháng'
        else:
            wanted = []

            def to_person(reason, summary):
                wanted.append((zalo_ai.REASONS.get(reason, 'Khác'), summary))
                return {'ket_qua': 'Đã báo nhân viên'}
            try:
                text = self.ai.reply(self.model, self.answers(), self.history(user_id, last_id), datetime.now(VN),
                                     {'tra_don': lambda code, last4: self.find_order(user_id, code, last4), 'chuyen_nhan_vien': to_person},
                                     self.add_spend)
            except zalo_ai.AiError as exc:
                log.warning('no AI reply: %s', exc)
                problem = str(exc)
        if not close():
            return
        if problem:
            self.sorry(user_id, problem)
            return
        for reason, summary in wanted[:1]:
            self.handoff(user_id, reason, summary)
        now = time.time()
        if now - user['intro_at'] > INTRO_AGAIN:
            text = f'{INTRO}\n\n{text}'
            with self.db() as db:
                db.execute('UPDATE users SET intro_at=? WHERE id=?', (now, user_id))
        if self.say(user_id, text):
            self.add_spend(0, 1)

    def work_once(self):
        """Start an answer for each customer who is waiting. One at a time per customer."""
        jobs = []
        for user_id in self.due():
            with self.busy_lock:
                if user_id in self.busy:
                    continue
                self.busy.add(user_id)
            jobs.append(self.pool.submit(self._guarded, user_id))
        if time.time() - self.cleaned_at > 3600:
            self.cleaned_at = time.time()
            self.clean()
        return jobs

    def _guarded(self, user_id):
        try:
            self.answer(user_id)
        except Exception:
            log.exception('answer failed')
        finally:
            with self.busy_lock:
                self.busy.discard(user_id)

    def clean(self):
        old = time.time() - KEEP_DAYS * 86400
        with self.db() as db:
            db.execute('DELETE FROM messages WHERE at<?', (old,))
            db.execute('DELETE FROM callbacks WHERE at<?', (old,))
            db.execute('DELETE FROM users WHERE last_at<? AND tester=0', (old,))
            db.execute('DELETE FROM lookups WHERE at<?', (time.time() - 2 * 86400,))

    def keep_connected(self):
        """Renew the token pair even when nobody writes: an unused refresh token dies after three months."""
        if self.get('refresh_token') and not self.get('token_error') and time.time() - float(self.get('token_at', '0')) > TOKEN_AGE:
            try:
                self.access_token()
            except ZaloError as exc:
                log.warning('%s', exc)

    def start(self):
        def loop():
            check_at = 0
            while True:
                try:
                    self.work_once()
                    if time.time() > check_at:
                        check_at = time.time() + 300
                        self.keep_connected()
                except Exception:
                    log.exception('worker failed')
                self.wake.wait(1)
                self.wake.clear()
        threading.Thread(target=loop, daemon=True).start()

    def shop_session(self, cookie):
        """Ask the shop service, which owns the admin login: 204 signed in, 401 not, 404 no login page yet, 0 no answer."""
        req = urllib.request.Request(self.cfg.shop_base + '/api/shop/admin/session', headers={'Cookie': cookie or ''})
        try:
            with urllib.request.urlopen(req, timeout=5) as res:
                return res.status
        except urllib.error.HTTPError as exc:
            return exc.code
        except OSError:
            return 0

    def admin_ok(self, header):
        if not self.cfg.admin_password or not (header or '').startswith('Basic '):
            return False
        try:
            user, _, password = base64.b64decode(header[6:]).decode().partition(':')
        except Exception:
            return False
        return user == 'admin' and hmac.compare_digest(password.encode(), self.cfg.admin_password.encode())

    def health(self):
        return {'ok': True, 'zalo': bool(self.get('access_token')) and not self.get('token_error'), 'ai': bool(self.ai), 'mode': self.mode, 'web': self.web.on}


def make_handler(app):
    class Handler(BaseHTTPRequestHandler):
        server_version, sys_version = 'pgah-zalo', ''

        def log_message(self, fmt, *args):
            log.info('%s', re.sub(r'\?\S*', '', fmt % args))

        def send(self, status, body=b'', kind='application/json; charset=utf-8', extra=()):
            if isinstance(body, dict):
                body = json.dumps(body, ensure_ascii=False)
            body = body.encode() if isinstance(body, str) else body
            self.send_response(status)
            for key, value in (('Content-Type', kind), ('Content-Length', str(len(body))), ('Cache-Control', 'no-store'),
                               ('X-Content-Type-Options', 'nosniff'), ('X-Frame-Options', 'DENY'), *extra):
                self.send_header(key, value)
            self.end_headers()
            self.wfile.write(body)

        def denied(self):
            """True when the answer (login page, password prompt or error) has been sent."""
            state = app.shop_session(self.headers.get('Cookie'))
            if state == 204:
                return False
            if state == 401:
                page = self.path.partition('?')[0] if self.command == 'GET' else PREFIX + '/admin'
                self.send(303, b'', extra=[('Location', '/api/shop/admin/login?' + urllib.parse.urlencode({'next': page}))])
                return True
            if state != 404:        # never fall back to the plain password while the shop is down
                self.send(503, 'Dịch vụ shop chưa trả lời, thử lại sau ít phút.', 'text/plain; charset=utf-8')
                return True
            if app.admin_ok(self.headers.get('Authorization')):     # the shop has no login page yet
                return False
            self.send(401, 'Unauthorized', 'text/plain', [('WWW-Authenticate', 'Basic realm="pgah-shop"')])
            return True

        def do_GET(self):
            path, _, query = self.path.partition('?')
            query = {k: v[0] for k, v in urllib.parse.parse_qs(query).items()}
            if path == PREFIX + '/health':
                return self.send(200, app.health())
            if path == PREFIX + '/webhook':
                return self.send(200, {'ok': True})
            if path == zalo_web.PREFIX + '/trang-thai':
                return self.send(200, {'bat': app.web.on})
            if path == PREFIX + '/admin':
                return self.denied() or self.send(200, zalo_admin.page(app, query), 'text/html; charset=utf-8')
            if path == PREFIX + '/admin/thu':
                return self.denied() or self.send(200, zalo_admin.page(app, query, trial=True), 'text/html; charset=utf-8')
            return self.send(404, {'error': 'not_found'})

        def do_POST(self):
            path = self.path.partition('?')[0]
            length = int(self.headers.get('Content-Length') or 0)
            if length > 65536:
                return self.send(413, {'error': 'too_large'})
            raw = self.rfile.read(length)
            if path == PREFIX + '/webhook':
                try:
                    app.handle_event(raw, self.headers.get('X-ZEvent-Signature'))
                except Exception:
                    log.exception('event failed')
                    return self.send(500, {'ok': False})
                return self.send(200, {'ok': True})      # Zalo switches the webhook off after other answers
            if path.startswith(zalo_web.PREFIX + '/'):
                try:
                    same_site = (self.headers.get('Origin') or '').rstrip('/') == app.cfg.public_base
                    status, body = app.web.handle(path[len(zalo_web.PREFIX) + 1:], raw, self.headers.get('X-Real-IP') or '', same_site)
                except Exception:
                    log.exception('web chat failed')
                    status, body = 500, {'loi': zalo_web.TROUBLE}
                return self.send(status, body)
            if path.startswith(PREFIX + '/admin/'):
                if self.denied():
                    return None
                if (self.headers.get('Origin') or '').rstrip('/') != app.cfg.public_base:
                    return self.send(403, 'Forbidden', 'text/plain')
                form = {k: v[0].strip() for k, v in urllib.parse.parse_qs(raw.decode()).items()}
                page, target = zalo_admin.action(app, path.rsplit('/', 1)[1], form)
                return self.send(303, b'', extra=[('Location', f'{PREFIX}/admin{page}?' + urllib.parse.urlencode(target))])
            return self.send(404, {'error': 'not_found'})

    return Handler


def main():
    logging.basicConfig(level=logging.INFO, format='%(levelname)s %(name)s %(message)s')
    app = App(Config())
    app.start()
    log.info('pgah-zalo on 127.0.0.1:%s %s', app.cfg.port, app.health())
    ThreadingHTTPServer(('127.0.0.1', app.cfg.port), make_handler(app)).serve_forever()


if __name__ == '__main__':
    main()
