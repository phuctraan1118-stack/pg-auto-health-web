"""Google Gemini over plain HTTPS (Interactions API), with several API keys used in turn.

Google counts limits per project, not per key. A key that is refused or out of quota rests while the others work.
Keys are never logged or shown; people see the last four characters.
"""
import json
import logging
import re
import threading
import time
import urllib.error
import urllib.request

log = logging.getLogger('pgah-zalo.gemini')
BASE = 'https://generativelanguage.googleapis.com'
RATE_REST = 15                  # seconds after a per-minute limit; doubles while it keeps failing
RATE_REST_MAX = 600
LONG_REST = 3600                # daily quota, no credit, refused key: look again after an hour
BUSY_REST = 2                   # Google's side is overloaded


class AiError(Exception):
    """No usable reply; the customer goes to a person. Text is safe to log."""


class KeyFailed(Exception):
    """This key cannot answer now; another one may."""


class Key:
    def __init__(self, value):
        self.value, self.name = value, '…' + value[-4:]
        self.rest_until, self.problem, self.failures, self.told = 0, '', 0, False


class Gemini:
    def __init__(self, keys, base=BASE, notify=lambda text: None, timeout=60):
        self.keys = [Key(k) for k in dict.fromkeys(k.strip() for k in keys) if k]
        self.url, self.notify, self.timeout = base.rstrip('/') + '/v1beta/interactions', notify, timeout
        self.lock, self.turn = threading.Lock(), 0

    def pick(self, deadline):
        """The next key that is not resting. Waits for a short rest to end, but not past the deadline."""
        while True:
            with self.lock:
                now = time.time()
                for i in range(len(self.keys)):
                    key = self.keys[(self.turn + i) % len(self.keys)]
                    if key.rest_until <= now:
                        self.turn = (self.turn + i + 1) % len(self.keys)
                        return key
                ready = min(k.rest_until for k in self.keys)
            if ready > deadline:
                raise AiError('Không còn khóa Google nào dùng được: ' + ', '.join(f'{n} {p}' for n, _, p in self.status()))
            time.sleep(max(ready - now, 0.01))

    def create(self, key, body):
        req = urllib.request.Request(self.url, data=json.dumps(body, ensure_ascii=False).encode(),
                                     headers={'Content-Type': 'application/json', 'x-goog-api-key': key.value})
        try:
            with urllib.request.urlopen(req, timeout=self.timeout) as res:
                out = json.loads(res.read())
        except urllib.error.HTTPError as exc:
            self.failed(key, exc)
        except (OSError, ValueError):
            self.rest(key, BUSY_REST, 'không kết nối được')
        with self.lock:
            key.rest_until, key.problem, key.failures, key.told = 0, '', 0, False
        return out

    def rest(self, key, seconds, problem, tell=False):
        with self.lock:
            key.rest_until, key.problem = time.time() + seconds, problem
            key.failures += 1
            tell, key.told = tell and not key.told, key.told or tell
        log.warning('key %s: %s', key.name, problem)
        if tell:
            self.notify(f'Khóa Google {key.name} của bot Zalo {problem}. Bot dùng các khóa còn lại nếu có.')
        raise KeyFailed(problem)

    def failed(self, key, exc):
        # Two shapes exist: {"error": {"code": "quota_exceeded", ...}} and [{"error": {"code": 429, "status": ..., "details": ...}}]
        try:
            raw = exc.read().decode(errors='replace')
            error = json.loads(raw)
            text = str((error[0] if isinstance(error, list) else error)['error']['message'])
        except (OSError, ValueError, KeyError, IndexError, TypeError):
            raw = text = ''
        if exc.code == 429 and re.search(r'quota_exceeded|per ?day', raw, re.I):
            self.rest(key, LONG_REST, 'đã hết lượt trong ngày')
        if exc.code == 429:
            self.rest(key, min(RATE_REST * 2 ** min(key.failures, 10), RATE_REST_MAX), 'đang bị giới hạn lượt gọi')
        if exc.code == 402:
            self.rest(key, LONG_REST, 'đã hết tiền trả trước', tell=True)
        if exc.code in (401, 403) or exc.code == 400 and re.search(r'failed_precondition|api[ _]key', raw, re.I):
            self.rest(key, LONG_REST, f'bị Google từ chối (lỗi {exc.code})', tell=True)
        if exc.code >= 500:
            self.rest(key, BUSY_REST, f'gặp lỗi {exc.code} từ Google')
        raise AiError(f'Gemini báo lỗi {exc.code}: {text.replace(key.value, key.name)[:150]}')

    def status(self):
        """[(name, usable, words)] for the admin page."""
        now = time.time()
        with self.lock:
            return [(k.name, k.rest_until <= now, k.problem if k.rest_until > now else 'sẵn sàng') for k in self.keys]
