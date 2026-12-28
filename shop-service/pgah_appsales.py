"""Money the app earns: Google Play and App Store sales read once in a while, and amounts typed in by the owner.

Google Play: the monthly sales files in the developer's Cloud Storage bucket name every order; the Orders API
then says what the developer gets for each. App Store: one Sales report a day from the App Store Connect API.
No buyer is stored: only day, plan, price and what is left after the store's share.

A Google refund shows up in the files as its own row. The Orders API only knows what an order is worth now, so
the refund row gets the difference to what the sale row already has: past days keep their figures.

Amounts are millionths of the currency. Other currencies count once the owner has typed a rate.
Keys live in files only root can write and only the service can read, see nhap-app.py; openssl signs with them.
"""
import base64
import csv
import gzip
import io
import json
import logging
import re
import subprocess
import threading
import time
import urllib.error
import urllib.request
import zipfile
from datetime import date, datetime, timedelta
from urllib.parse import quote, urlencode

from pgah_admin import VN, now_iso

log = logging.getLogger('pgah-shop.app')
SYNC_SECONDS = 6 * 3600
RETRY_SECONDS = 1800
FIRST_DAYS = 90                    # App Store days asked for on the first run
WAIT_DAYS = 4                      # an App Store day without a report is final after this long
CHUNK = 100                        # orders in one Orders API call
MAX_TRIES = 40                     # rounds in which Google may not know an order yet
MAX_FILE = 60_000_000
MICRO = 1_000_000
TIMEOUT = 30
PLANS = {'monthly': 1, 'quarterly': 3, 'half-yearly': 6, 'yearly': 12}
STORES = {'google': 'Google Play', 'apple': 'App Store'}
HAND = {'pro': 'PRO bán trực tiếp', 'admob': 'Quảng cáo AdMob', 'khac': 'Khoản thu khác'}

SCHEMA = """
CREATE TABLE IF NOT EXISTS app_sales (
  ref TEXT PRIMARY KEY,
  store TEXT NOT NULL,             -- google | apple
  day TEXT NOT NULL,
  kind TEXT NOT NULL,              -- new | renew | once | refund
  plan INTEGER,                    -- months, NULL when it is not a period
  units INTEGER NOT NULL,          -- negative for refunds
  cur TEXT NOT NULL,
  gross INTEGER NOT NULL,          -- what buyers paid, millionths
  net_cur TEXT NOT NULL,
  net INTEGER,                     -- what the store passes on, NULL while Google has not said
  order_id TEXT,
  tries INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS app_sales_day ON app_sales(day);
CREATE TABLE IF NOT EXISTS app_income (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  day TEXT NOT NULL,
  kind TEXT NOT NULL,              -- pro | admob | khac
  amount INTEGER NOT NULL,         -- dong
  note TEXT
);
"""


class StoreError(Exception):
    """Its text is shown to the owner; it never holds a key."""


def micros(text):
    """'59,000.00' in millionths. Zero when empty."""
    text = (text or '').strip().replace(',', '')
    return round(float(text) * MICRO) if text else 0


def dong(amount, cur, rates):
    """Millionths of a currency in dong, or None without a rate."""
    if cur == 'VND':
        return round(amount / MICRO)
    return round(amount * rates[cur] / MICRO) if cur in rates else None


# ---------------------------------------------------------------- signed requests
def _b64(raw):
    return base64.urlsafe_b64encode(raw).rstrip(b'=').decode()


def _raw_ecdsa(der):
    """openssl writes an ECDSA signature as DER; a token needs the two 32-byte numbers."""
    out, at = b'', 2
    for _ in range(2):
        size = der[at + 1]
        out += int.from_bytes(der[at + 2:at + 2 + size], 'big').to_bytes(32, 'big')
        at += 2 + size
    return out


def jwt(head, body, key_file):
    text = '.'.join(_b64(json.dumps(x, separators=(',', ':')).encode()) for x in (head, body))
    try:
        done = subprocess.run(['openssl', 'dgst', '-sha256', '-sign', key_file], input=text.encode(), capture_output=True, timeout=20)
    except (OSError, subprocess.TimeoutExpired) as exc:
        log.error('openssl: %s', type(exc).__name__)
        raise StoreError('Máy chủ chưa ký được yêu cầu.') from None
    if done.returncode or not done.stdout:
        raise StoreError('Không đọc được tệp khóa. Chạy lại nhap-app.py.')
    return text + '.' + _b64(_raw_ecdsa(done.stdout) if head['alg'] == 'ES256' else done.stdout)


def _open(url, headers=None, data=None):
    """(status, body). Network trouble is a StoreError; an HTTP refusal is not."""
    try:
        with urllib.request.urlopen(urllib.request.Request(url, data, headers or {}), timeout=TIMEOUT) as r:
            raw = r.read(MAX_FILE + 1)
            status = r.status
    except urllib.error.HTTPError as exc:
        return exc.code, exc.read(20000)
    except (OSError, ValueError) as exc:
        log.warning('app stores: %s', type(exc).__name__)
        raise StoreError('Chưa kết nối được, sẽ tự thử lại.') from None
    if len(raw) > MAX_FILE:
        raise StoreError('Tệp báo cáo lớn bất thường, chưa đọc.')
    return status, raw


# ---------------------------------------------------------------- Google Play
class Play:
    SCOPES = 'https://www.googleapis.com/auth/devstorage.read_only https://www.googleapis.com/auth/androidpublisher'

    def __init__(self, cfg):
        self.cfg, self.token, self.until = cfg, '', 0

    def _get(self, url):
        if time.time() > self.until:
            now = int(time.time())
            ask = jwt({'alg': 'RS256', 'typ': 'JWT'}, {'iss': self.cfg.play_email, 'scope': self.SCOPES, 'aud': 'https://oauth2.googleapis.com/token',
                                                       'iat': now, 'exp': now + 3600}, self.cfg.play_key)
            status, raw = _open(self.cfg.play_token_url, {'Content-Type': 'application/x-www-form-urlencoded'},
                                urlencode({'grant_type': 'urn:ietf:params:oauth:grant-type:jwt-bearer', 'assertion': ask}).encode())
            if status != 200:
                raise StoreError('Google không nhận tệp khóa. Tạo khóa mới rồi chạy lại nhap-app.py.' if status < 500 else 'Google đang bận, sẽ tự thử lại.')
            self.token, self.until = json.loads(raw)['access_token'], time.time() + 3000
        return _open(url, {'Authorization': 'Bearer ' + self.token})

    def files(self):
        """{file name: version} of the monthly sales files."""
        out, page = {}, ''
        while True:
            status, raw = self._get(f'{self.cfg.play_storage_url}/storage/v1/b/{quote(self.cfg.play_bucket, safe="")}/o?'
                                    + urlencode({'prefix': 'sales/salesreport_', **({'pageToken': page} if page else {})}))
            if status in (401, 403):
                raise StoreError('Google chưa cho xem doanh thu. Kiểm tra quyền Xem dữ liệu tài chính của tài khoản dịch vụ trong Play Console; quyền mới cấp có thể cần đến 24 giờ.')
            if status == 404:
                raise StoreError('Không có kho báo cáo này. Kiểm tra lại địa chỉ gs:// trong Play Console.')
            if status != 200:
                raise StoreError(f'Google trả lời lỗi {status}, sẽ tự thử lại.')
            data = json.loads(raw)
            out.update({x['name']: str(x.get('generation') or x.get('updated') or '') for x in data.get('items') or () if x['name'].endswith('.zip')})
            page = data.get('nextPageToken')
            if not page:
                return out

    def report(self, name):
        status, raw = self._get(f'{self.cfg.play_storage_url}/storage/v1/b/{quote(self.cfg.play_bucket, safe="")}/o/{quote(name, safe="")}?alt=media')
        if status != 200:
            raise StoreError(f'Chưa tải được báo cáo của Google (lỗi {status}).')
        with zipfile.ZipFile(io.BytesIO(raw)) as z:
            return [r for n in z.namelist() if n.endswith('.csv') for r in self.rows(z.read(n))]

    def rows(self, raw):
        text = raw.decode('utf-16' if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8-sig')
        out = []
        for r in csv.DictReader(io.StringIO(text)):
            if (r.get('Package ID') or r.get('Product ID')) != self.cfg.play_package:
                continue
            order, status, at = r['Order Number'].strip(), r['Financial Status'].strip().lower(), r['Order Charged Timestamp'].strip()
            back = 'refund' in status
            amount, plan = abs(micros(r['Charged Amount'])), (r.get('Base Plan or Purchase Option ID') or r.get('Base Plan ID') or '').strip().lower()
            if not amount:
                continue
            out.append({'ref': f'google|{order}|{status}|{at}|{r.get("SKU ID", "")}' + (f'|{amount}' if back else ''), 'store': 'google',
                        'day': datetime.fromtimestamp(int(at), VN).date().isoformat(), 'plan': PLANS.get(plan), 'units': -1 if back else 1,
                        'kind': 'refund' if back else 'renew' if '..' in order else 'new' if plan in PLANS else 'once',
                        'cur': r['Currency of Sale'].strip(), 'gross': -amount if back else amount,
                        'net_cur': r['Currency of Sale'].strip(), 'net': None, 'order_id': order})
        return out

    def worth(self, ids):
        """{order id: (currency, millionths the developer gets now)}. One unknown order refuses the whole call, so it is narrowed down."""
        status, raw = self._get(f'{self.cfg.play_api_url}/androidpublisher/v3/applications/{self.cfg.play_package}/orders:batchGet?' + urlencode([('orderIds', i) for i in ids]))
        if status in (400, 404):
            if len(ids) == 1:
                return {}
            half = len(ids) // 2
            return {**self.worth(ids[:half]), **self.worth(ids[half:])}
        if status in (401, 403):
            raise StoreError('Google chưa cho xem số tiền nhận về của từng đơn. Kiểm tra quyền Xem dữ liệu tài chính trong Play Console.')
        if status != 200:
            raise StoreError(f'Google trả lời lỗi {status}, sẽ tự thử lại.')
        out = {}
        for o in json.loads(raw).get('orders') or ():
            m = o.get('developerRevenueInBuyerCurrency')
            if m and m.get('currencyCode'):
                out[o['orderId']] = m['currencyCode'], int(m.get('units') or 0) * MICRO + int(m.get('nanos') or 0) // 1000
        return out


# ---------------------------------------------------------------- App Store
class Apple:
    def __init__(self, cfg):
        self.cfg = cfg

    def day(self, day):
        """Rows of one day, or None when Apple has no report for it."""
        now = int(time.time())
        token = jwt({'alg': 'ES256', 'kid': self.cfg.apple_key_id, 'typ': 'JWT'}, {'iss': self.cfg.apple_issuer, 'iat': now, 'exp': now + 900, 'aud': 'appstoreconnect-v1'}, self.cfg.apple_key)
        status, raw = _open(f'{self.cfg.apple_url}/v1/salesReports?' + urlencode({'filter[frequency]': 'DAILY', 'filter[reportType]': 'SALES', 'filter[reportSubType]': 'SUMMARY',
                                                                                 'filter[vendorNumber]': self.cfg.apple_vendor, 'filter[reportDate]': day.isoformat()}),
                            {'Authorization': 'Bearer ' + token, 'Accept': 'application/a-gzip, application/json'})
        if status == 404:
            return None
        if status == 401:
            raise StoreError('Apple không nhận khóa. Tạo khóa mới trong App Store Connect rồi chạy lại nhap-app.py.')
        if status == 403:
            raise StoreError('Khóa của Apple chưa có quyền xem doanh thu. Khóa phải là khóa của nhóm (Team Key) với vai trò Sales hoặc Finance.')
        if status != 200:
            raise StoreError('Apple không nhận yêu cầu. Kiểm tra lại số Vendor.' if status == 400 else f'Apple trả lời lỗi {status}, sẽ tự thử lại.')
        return self.rows(day, gzip.decompress(raw) if raw[:2] == b'\x1f\x8b' else raw)

    def rows(self, day, raw):
        out = []
        for i, r in enumerate(csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), delimiter='\t', quoting=csv.QUOTE_NONE)):
            sku, units = (r.get('SKU') or '').strip(), round(float(r['Units'] or 0))
            # The sign is in both the units and the price of a refund.
            price, gets = abs(micros(r['Customer Price'])), abs(micros(r['Developer Proceeds']))
            if not sku.startswith(self.cfg.play_package + '.') or not units or not price and not gets:
                continue
            plan = re.search(r'_(1|3|6|12)m$', sku)
            out.append({'ref': f'apple|{day}|{i}', 'store': 'apple', 'day': day.isoformat(), 'plan': int(plan[1]) if plan else None, 'units': units,
                        'kind': 'refund' if units < 0 else 'renew' if (r.get('Subscription') or '').strip().lower().startswith('renew') else 'new' if plan else 'once',
                        'cur': r['Customer Currency'].strip(), 'gross': units * price, 'net_cur': r['Currency of Proceeds'].strip(), 'net': units * gets, 'order_id': None})
        return out


# ---------------------------------------------------------------- reading them
class AppSalesMixin:
    """Needs cfg, store, _setting, _keep, app_lock and app_wake from App."""

    def app_sources(self):
        return [s for s, ok in (('google', self.cfg.play_ready), ('apple', self.cfg.apple_ready)) if ok]

    @staticmethod
    def _app_rows(db, rows):
        for r in rows:
            db.execute(f'INSERT INTO app_sales({",".join(r)}) VALUES({",".join("?" * len(r))}) ON CONFLICT(ref) DO UPDATE SET '
                       'day=excluded.day, kind=excluded.kind, plan=excluded.plan, gross=excluded.gross, cur=excluded.cur', list(r.values()))

    def _google_sync(self):
        play = Play(self.cfg)
        with self.store.connect() as db:
            seen = self._setting(db, 'play_files') or {}
        for name, version in sorted(play.files().items()):
            if seen.get(name) == version:
                continue
            rows = play.report(name)
            with self.store.connect() as db:
                self._app_rows(db, rows)
                seen[name] = version
                self._keep(db, 'play_files', seen)
        with self.store.connect() as db:
            ids = [r[0] for r in db.execute("SELECT DISTINCT order_id FROM app_sales WHERE store='google' AND net IS NULL AND tries<? ORDER BY day", (MAX_TRIES,))]
        for i in range(0, len(ids), CHUNK):
            part = ids[i:i + CHUNK]
            worth = play.worth(part)
            with self.store.connect() as db:
                for order in part:
                    self._share(db, order, worth.get(order))

    @staticmethod
    def _share(db, order, worth):
        """Give an order's present worth to its rows without a figure; what other rows already hold is taken off."""
        if worth is None:
            db.execute('UPDATE app_sales SET tries=tries+1 WHERE order_id=? AND net IS NULL', (order,))
            return
        rows = db.execute("SELECT ref, net FROM app_sales WHERE order_id=? ORDER BY kind='refund', day, ref", (order,)).fetchall()
        left = worth[1] - sum(r['net'] or 0 for r in rows)
        for r in rows:
            if r['net'] is None:
                db.execute('UPDATE app_sales SET net=?, net_cur=? WHERE ref=?', (left, worth[0], r['ref']))
                left = 0

    def _apple_sync(self):
        apple, today = Apple(self.cfg), datetime.now(VN).date()
        with self.store.connect() as db:
            start = self._setting(db, 'apple_next')
        day = first = date.fromisoformat(start) if start else today - timedelta(days=FIRST_DAYS)
        waiting = False
        while day < today:
            rows = apple.day(day)
            waiting = waiting or rows is None and (today - day).days <= WAIT_DAYS
            with self.store.connect() as db:
                if rows is not None:
                    db.execute("DELETE FROM app_sales WHERE store='apple' AND day=?", (day.isoformat(),))
                    self._app_rows(db, rows)
                    self._keep(db, 'apple_last', day.isoformat())
                if not waiting:
                    first = day + timedelta(days=1)
                    self._keep(db, 'apple_next', first.isoformat())
            day += timedelta(days=1)

    def app_sync(self):
        """Read both stores. Returns the errors to show."""
        with self.app_lock:
            errors = []
            for source in self.app_sources():
                error = ''
                try:
                    self._google_sync() if source == 'google' else self._apple_sync()
                except StoreError as exc:
                    error = str(exc)
                except (KeyError, TypeError, ValueError, OSError, EOFError, zipfile.BadZipFile, csv.Error):
                    log.exception('%s: unexpected answer', source)
                    error = f'{STORES[source]} trả lời khác với tài liệu, cần xem lại kết nối.'
                with self.store.connect() as db:
                    self._keep(db, 'app_' + source, {'at': now_iso(), 'error': error})
                if error:
                    errors.append(f'{STORES[source]}: {error}')
            return ' '.join(errors)

    def start_app_sales(self):
        def loop():
            wait = 20
            while True:
                self.app_wake.wait(wait)
                self.app_wake.clear()
                wait = SYNC_SECONDS
                try:
                    if self.app_sources() and self.app_sync():
                        wait = RETRY_SECONDS
                except Exception:
                    wait = RETRY_SECONDS
                    log.exception('app sales worker failed')
        threading.Thread(target=loop, daemon=True).start()

    # ------------------------------------------------------------ figures
    def app_rates(self, db):
        return self._setting(db, 'app_rates') or {}

    def app_money(self, a, b):
        """Every income of the app in [a, b] as dicts in dong; `net` None is not known yet, `gross` None has no rate."""
        with self.store.connect() as db:
            rates = self.app_rates(db)
            rows = db.execute('SELECT * FROM app_sales WHERE day BETWEEN ? AND ? ORDER BY day, ref', (a.isoformat(), b.isoformat())).fetchall()
            hand = db.execute('SELECT * FROM app_income WHERE day BETWEEN ? AND ? ORDER BY day, id', (a.isoformat(), b.isoformat())).fetchall()
        out = [{'day': date.fromisoformat(r['day']), 'source': STORES[r['store']], 'kind': r['kind'], 'plan': r['plan'], 'units': r['units'], 'cur': r['cur'],
                'gross': dong(r['gross'], r['cur'], rates), 'net': None if r['net'] is None else dong(r['net'], r['net_cur'], rates),
                'missing': [c for c, there in ((r['cur'], True), (r['net_cur'], r['net'] is not None)) if there and c != 'VND' and c not in rates]} for r in rows]
        return out + [{'day': date.fromisoformat(r['day']), 'source': HAND[r['kind']], 'kind': 'hand', 'plan': None, 'units': int(r['kind'] == 'pro'), 'cur': 'VND',
                       'gross': r['amount'], 'net': r['amount'], 'missing': []} for r in hand]
