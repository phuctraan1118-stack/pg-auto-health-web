"""Order admin for pgautohealth.com: work queues, GHTK shipping, order detail.

Mixed into pgah_shop.App. Pages are server-rendered and work without JavaScript.
Anything that costs money or changes a shipment is a POST the owner confirms.
"""
import html
import logging
import re
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode

import pgah_address
import pgah_email
import pgah_ghtk
import pgah_pages
from pgah_icons import icon
from pgah_ui import CSS, JS, LOGO
from pgah_ghtk import GhtkError, GhtkUnknown

VN = timezone(timedelta(hours=7))
PREFIX = '/api/shop'
ADMIN = PREFIX + '/admin'
log = logging.getLogger('pgah-shop.admin')

LABEL_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._\-]{4,59}$')
ORDER_CODE_RE = re.compile(r'^PG[A-Z0-9]{6,16}$')
EMAIL_RE = re.compile(r'^[^@\s]{1,64}@[^@\s]{1,190}\.[^@\s]{2,}$')
PHONE_DIGITS = re.compile(r'\D')
CLAIM_SECONDS = 120        # a "creating" claim older than this means the service stopped midway
UNPAID_DAYS = 3            # older unpaid orders move out of the daily queue
MAX_BULK = 20
PAYABLE = ('paid', 'cod')      # orders to be shipped: money received, or collected on delivery

SHIP_COLUMNS = {
    'ship_label': 'TEXT', 'ship_partner_id': 'TEXT', 'ship_state': 'TEXT', 'ship_claimed_at': 'REAL',
    'ship_status': 'INTEGER', 'ship_status_at': 'TEXT', 'ship_reason': 'TEXT', 'ship_reason_code': 'TEXT',
    'ship_fee': 'INTEGER', 'ship_weight': 'INTEGER', 'ship_created_at': 'TEXT',
    'ship_attempt': 'INTEGER NOT NULL DEFAULT 0', 'ship_mailed': 'TEXT',
    'ship_cod': 'INTEGER',     # what the courier collects from the buyer
    'ward_picked': 'INTEGER NOT NULL DEFAULT 0',       # the ward was chosen from the list, so it is a present name
    'ship_seen': 'TEXT',       # ship_status_at of the delivery problem the owner has dealt with
}
TABS = (('todo', 'Cần xử lý', ('trouble', 'hand', 'ship')), ('run', 'Đang giao', ('label', 'moving')), ('done', 'Đã giao', ('done',)),
        ('unpaid', 'Chưa thanh toán', ('unpaid',)), ('closed', 'Hủy, hoàn, bỏ dở', ('closed', 'dropped')))
TAB_OF = {b: tab for tab, _, buckets in TABS for b in buckets}       # links and redirects name the bucket
FULFILMENT_VI = {'new': 'Chưa gửi', 'shipped': 'Đang giao', 'done': 'Đã giao',
                 'cancelled': 'Đã hủy', 'returned': 'Đã hoàn hàng'}
PAY_VI = {'pending': 'Chờ thanh toán', 'paid': 'Đã thanh toán', 'cod': 'Thu khi nhận hàng', 'failed': 'Thanh toán lỗi',
          'expired': 'Hết hạn thanh toán'}


def now_iso():
    return datetime.now(VN).isoformat(timespec='seconds')


def money(n):
    return f'{int(n):,}'.replace(',', '.') + 'đ'


def when(iso):
    try:
        t = datetime.fromisoformat(iso).astimezone(VN)
    except (TypeError, ValueError):
        return iso or ''
    days = (datetime.now(VN).date() - t.date()).days
    if days == 0:
        return t.strftime('%H:%M hôm nay')
    if days == 1:
        return t.strftime('%H:%M hôm qua')
    return t.strftime('%H:%M %d/%m/%Y')


def refusal(message):
    """What GHTK said, in words the owner can act on."""
    if re.search(r'thiếu thông tin địa chỉ|Đường hoặc Phường', str(message), re.I):
        return 'GHTK không nhận ra địa chỉ này. Chọn lại phường/xã trong danh sách rồi gửi lại.'
    return f'GHTK từ chối: {message}'


def uncertain(r):
    """GHTK may already hold this order although we have no tracking code for it."""
    return not r['ship_label'] and (r['ship_state'] == 'unknown' or (
        r['ship_state'] == 'creating' and time.time() - (r['ship_claimed_at'] or 0) > CLAIM_SECONDS))


MARKETS = {'tiktok': 'TikTok', 'shopee': 'Shopee'}      # order methods whose marketplace delivers and collects
MARKET_SQL = "('tiktok','shopee')"
PAY_WAYS = {'bank': 'Chuyển khoản', 'momo': 'MoMo', 'cod': 'COD', 'tiktok': 'TikTok Shop', 'shopee': 'Shopee'}      # how the money comes in


def bucket(r):
    """Which queue an order belongs to."""
    if r['fulfilment'] == 'done':
        return 'done'
    if r['fulfilment'] in ('cancelled', 'returned'):
        return 'closed'
    if r['ship_label']:
        s = r['ship_status']
        if s in pgah_ghtk.FAILED or (s == 10 and (r['ship_reason_code'] or '') in pgah_ghtk.ACTION_REASONS
                                     and r['ship_seen'] != (r['ship_status_at'] or '-')):
            return 'trouble'
        if s in pgah_ghtk.MOVING or s in pgah_ghtk.DELIVERED or r['fulfilment'] == 'shipped':
            return 'moving'
        return 'label'
    if uncertain(r):
        return 'trouble'
    if r['ship_state'] == 'creating':
        return 'label'
    if r['fulfilment'] == 'shipped':
        return 'moving'
    if r['method'] in MARKETS:
        return 'hand'              # packed by us, sent by the marketplace's courier
    if r['status'] in PAYABLE:
        return 'ship'
    if r['status'] == 'pending':
        limit = (datetime.now(VN) - timedelta(days=UNPAID_DAYS)).isoformat(timespec='seconds')
        return 'unpaid' if r['created_at'] >= limit else 'dropped'
    return 'dropped'


def same_phone(theirs, ours):
    theirs, ours = PHONE_DIGITS.sub('', str(theirs or '')), PHONE_DIGITS.sub('', ours or '')
    return len(theirs) >= 9 and theirs[-9:] == ours[-9:]


def same_name(theirs, ours):
    clean = lambda text: ' '.join(unicodedata.normalize('NFC', str(text or '')).casefold().split())
    return bool(clean(theirs)) and clean(theirs) == clean(ours)


def order_matches(r, q):
    digits = PHONE_DIGITS.sub('', q)
    return plain(q) in plain(f'{r["code"]} {r["name"]} {r["ship_label"] or ""} {r["channel_ref"] or ""} {r["carrier_code"] or ""}') or (len(digits) >= 4 and digits in r['phone'])


def plain(text):
    """Lower case without accents, for searching."""
    text = unicodedata.normalize('NFD', str(text or '').casefold().replace('đ', 'd'))
    return ' '.join(''.join(ch for ch in text if not unicodedata.combining(ch)).split())


def paid_text(r):
    if r['method'] in MARKETS:
        site = MARKETS[r['method']]
        return f'Qua {site}' if r['status'] == 'paid' else f'{site} thu hộ'
    if r['status'] == 'paid':
        return {'bank': 'Chuyển khoản', 'momo': 'MoMo', 'cod': 'COD đã thu'}.get(r['method'], r['method'])
    return 'COD chưa thu' if r['status'] == 'cod' else 'Chưa trả tiền'


def facts(rows):
    """Name and value pairs; the values are HTML."""
    return '<dl>' + ''.join(f'<dt>{k}</dt><dd>{x}</dd>' for k, x in rows) + '</dl>' if rows else ''


def ward_picker(f, v=None):
    """The address part of a form: one box that finds a ward by its present or old name, and the street.
    f: the typed address; v: its address_review when it is an order. The script in pgah_ui.py runs it."""
    e, get = html.escape, lambda k: str((f[k] if k in f.keys() else '') or '')
    ward, province, was = get('ward'), get('province'), get('was')
    hits = v['order']['hits'] if v else pgah_address.resolve(ward, province, get('address'), get('ward_picked') == '1')
    sure = len(hits) == 1
    if sure:
        ward, province, was = hits[0].ward, hits[0].province, was or hits[0].was
    typed = '' if sure else ' '.join(x for x in (ward, province) if x)
    return (f'<div class="ad"><div><label for="ad-q">Phường/Xã</label><div class="sure"{"" if sure else " hidden"}><span><b>{e(f"{ward}, {province}") if sure else ""}</b>'
            f'<small>{e(f"Trước là {was}") if was and sure else ""}</small></span><button type="button" class="soft">Đổi</button></div>'
            f'<input id="ad-q" autocomplete="off" role="combobox" aria-expanded="false" aria-controls="ad-list" maxlength="120" placeholder="Gõ tên phường/xã, tên cũ cũng được" value="{e(typed)}"{" hidden" if sure else ""}>'
            '<div class="sug" id="ad-list" role="listbox" hidden></div>'
            '<div class="hand grid" hidden>' + ''.join(f'<div><label for="ad-{k}">{t}</label><input id="ad-{k}" name="{k}" value="{e(x)}" maxlength="80"></div>'
                                                       for k, t, x in (('ward', 'Phường/Xã, ghi tay', ward if sure or v else ''), ('province', 'Tỉnh/Thành phố', province if sure or v else '')))
            + f'</div><input type="hidden" name="ward_picked" value="{"1" if sure else ""}"></div>'
            f'<div><label for="ad-s">Số nhà, đường, thôn/ấp</label><input id="ad-s" name="address" value="{e(get("address"))}" maxlength="200" autocomplete="off" required></div></div>')


class AdminMixin:
    """Needs self.cfg, self.store, self.ghtk and self.deliver_message from App."""

    # ------------------------------------------------------------ shipping data
    def order_row(self, code):
        if not ORDER_CODE_RE.match(code or ''):
            return None
        with self.store.connect() as db:
            return db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()

    def parcel_weight(self, r, value=None):
        try:
            w = int(value)
        except (TypeError, ValueError):
            w = r['ship_weight'] or r['qty'] * self.cfg.ghtk_unit_weight
        return max(1, min(w, 20000))

    @staticmethod
    def collect(r):
        """Cash the courier takes from the buyer."""
        return r['amount'] if r['status'] == 'cod' else 0

    def goods_value(self, r):
        return max(r['amount'] - r['shipping_fee'], 0)

    def quote_fee(self, r, weight):
        """(fee or None, message, corrected delivery address or ''). Cached for ten minutes; asking
        GHTK for a price is free."""
        if not self.cfg.ghtk_ready:
            return None, 'Chưa nối GHTK.', ''
        sent = pgah_ghtk.clean_order(r)
        key = (r['code'], weight, sent['address'], sent['ward'], sent['province'])
        with self.lock:
            hit = self.fee_cache.get(key)
        if hit and time.time() - hit[0] < 600:
            fee = hit[1]
        else:
            try:
                fee = self.ghtk.fee(sent, weight, self.goods_value(r))
            except GhtkError as exc:
                return None, str(exc), ''
            except GhtkUnknown:
                return None, 'GHTK chưa trả lời. Tải lại trang để thử lại.', ''
            with self.lock:
                if len(self.fee_cache) > 500:
                    self.fee_cache.clear()
                self.fee_cache[key] = (time.time(), fee)
        changed = any(sent[k] != (r[k] or '') for k in ('phone', 'address', 'ward', 'province'))
        return fee, '', f'{sent["phone"]}, {pgah_email.address(sent)}' if changed else ''

    def fee_known(self, r):
        """The fee GHTK gave in the last ten minutes, or None. Never asks GHTK."""
        sent = pgah_ghtk.clean_order(r)
        with self.lock:
            hit = self.fee_cache.get((r['code'], self.parcel_weight(r), sent['address'], sent['ward'], sent['province']))
        return hit[1] if hit and time.time() - hit[0] < 600 else None

    def fee_text(self, rows):
        """Shipping fee of the orders for a list; the page's script asks for what is not known yet."""
        known = [self.fee_known(r) for r in rows]
        if None in known:
            return f'<small data-fee="{" ".join(html.escape(r["code"]) for r in rows)}">&nbsp;</small>'
        one = f' data-got="{html.escape(rows[0]["code"])} {known[0]}"' if len(rows) == 1 else ''      # for the total of picked orders
        return f'<small{one}>{"Tổng phí GHTK" if len(rows) > 1 else "Phí gửi"} {money(sum(known))}</small>'

    def ship_create(self, code, weight=None):
        """Create one GHTK shipment. Returns (ok, message). Safe to repeat: the claim stops a
        double click, and GHTK refuses an order id it already holds."""
        if not self.cfg.ghtk_ready:
            return False, 'Chưa nối GHTK.'
        r = self.order_row(code)
        if r is None:
            return False, f'Không tìm thấy đơn {code}.'
        if r['ship_label']:
            return False, f'{code} đã có vận đơn {r["ship_label"]}.'
        if r['method'] in MARKETS:
            return False, f'{code} là đơn {MARKETS[r["method"]]}, hãng của sàn giao, không gửi GHTK.'
        if r['status'] not in PAYABLE or r['fulfilment'] != 'new':
            return False, f'{code} không ở mục Cần gửi.'
        if not r['ship_state']:          # an unclear earlier attempt is only asked about again
            review = self.address_review(r)
            if review['locked']:
                return False, f'{code}: địa chỉ cần xem lại trước khi gửi. ' + ' '.join(review['reasons'])
        weight, collect = self.parcel_weight(r, weight), self.collect(r)
        sent = pgah_ghtk.clean_order(r)
        partner = r['ship_partner_id'] or (code if not r['ship_attempt'] else f'{code}-{r["ship_attempt"] + 1}')
        with self.store.connect() as db:
            claimed = db.execute(
                "UPDATE orders SET ship_state='creating', ship_claimed_at=?, ship_partner_id=?, ship_weight=?,"
                " updated_at=? WHERE code=? AND ship_label IS NULL AND status=? AND fulfilment='new'"
                " AND (ship_state IS NULL OR ship_state='unknown' OR (ship_state='creating' AND ship_claimed_at<?))",
                (time.time(), partner, weight, now_iso(), code, r['status'], time.time() - CLAIM_SECONDS)).rowcount
        if not claimed:
            return False, f'{code} đang được tạo vận đơn, chờ một chút rồi tải lại trang.'
        try:
            create = lambda o: self.ghtk.create(partner, o, weight, self.goods_value(r), self.cfg.product_name, collect)
            earlier = pgah_address.earlier_type(sent['ward'], sent['province'])
            try:
                res = create(sent)
            except GhtkError as exc:            # a refusal creates nothing, so the older name can be tried safely
                if not earlier or exc.code in ('ORDER_ID_EXIST', 'AUTH'):
                    raise
                res = create({**sent, 'ward': earlier})
            label, fee, status = str(res['label']), pgah_ghtk.to_int(res.get('fee')), pgah_ghtk.to_int(res.get('status_id'), 1)
        except GhtkError as exc:
            if exc.code == 'ORDER_ID_EXIST' and exc.data.get('ghtk_label'):
                # An earlier request did go through; take over its tracking code.
                label, fee, status = str(exc.data['ghtk_label']), None, pgah_ghtk.to_int(exc.data.get('status'), 1)
            else:
                with self.store.connect() as db:
                    db.execute('UPDATE orders SET ship_state=NULL, ship_partner_id=NULL WHERE code=? AND ship_label IS NULL',
                               (code,))
                    self.store.event(db, code, 'ghtk_refused', str(exc))
                    if exc.code != 'AUTH':
                        self.address_refused(db, r, str(exc))
                return False, f'{code}: ' + refusal(exc)
        except Exception as exc:  # no clear answer: never assume it failed
            log.warning('GHTK create unclear for %s: %s', code, exc)
            with self.store.connect() as db:
                db.execute("UPDATE orders SET ship_state='unknown' WHERE code=? AND ship_label IS NULL", (code,))
                self.store.event(db, code, 'ghtk_unknown', str(exc))
            return False, f'{code}: GHTK chưa trả lời rõ, đơn nằm ở mục Cần xử lý để kiểm tra lại.'
        with self.store.connect() as db:
            self._set_label(db, code, label, status, fee, collect, 'ghtk_created')
            fixed = {k: sent[k] for k in ('phone', 'address', 'ward', 'province') if sent[k] != (r[k] or '')}
            if fixed:
                self.store.event(db, code, 'address_fixed', fixed)
        self._mail_shipped(code)
        return True, f'{code}: đã tạo vận đơn {label}.'

    def _set_label(self, db, code, label, status, fee, collect, kind):
        db.execute("UPDATE orders SET ship_label=?, ship_state='created', ship_fee=COALESCE(?,ship_fee), ship_cod=?,"
                   ' ship_created_at=?, updated_at=?, ship_status_at=NULL, ship_reason=NULL, ship_reason_code=NULL'
                   ' WHERE code=?', (label, fee, collect, now_iso(), now_iso(), code))
        self.store.event(db, code, kind, {'label': label, 'status': status, 'fee': fee, 'cod': collect})
        self._apply_status(db, code, status, None, '', '', None, kind)

    def ship_create_many(self, codes, weights):
        codes = list(dict.fromkeys(codes))[:MAX_BULK]
        with ThreadPoolExecutor(max_workers=4) as pool:
            return list(pool.map(lambda c: self.ship_create(c, weights.get(c)), codes))

    def _apply_status(self, db, code, status, at, reason, reason_code, fee, source):
        """Record a GHTK status. Older reports never overwrite newer ones."""
        if status not in pgah_ghtk.STATUS:     # courier hints such as 45, 123: not a state change
            return False
        r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
        now = now_iso()
        if at:
            at = min(at, now)
            if r['ship_status_at'] and at < r['ship_status_at']:
                return False
        if fee is not None and fee > 0:
            db.execute('UPDATE orders SET ship_fee=? WHERE code=?', (fee, code))
        if (status, reason_code or None) != (r['ship_status'], r['ship_reason_code'] or None):
            self.store.event(db, code, 'ghtk_status', {'status': status, 'reason': reason, 'at': at, 'from': source})
        db.execute('UPDATE orders SET ship_status=?, ship_status_at=COALESCE(?,ship_status_at), ship_reason=?,'
                   ' ship_reason_code=?, updated_at=? WHERE code=?',
                   (status, at, reason or None, reason_code or None, now, code))
        f = r['fulfilment']
        if status in pgah_ghtk.DELIVERED and f in ('new', 'shipped'):
            # done_at starts the return window used for KOL commission.
            db.execute("UPDATE orders SET fulfilment='done', done_at=COALESCE(done_at,?) WHERE code=?", (at or now, code))
            self.mail_delivered(db, r, at or now)
        elif status in pgah_ghtk.MOVING and f == 'new':
            db.execute("UPDATE orders SET fulfilment='shipped' WHERE code=?", (code,))
        elif status in pgah_ghtk.FAILED and f == 'done' and r['ship_status'] in pgah_ghtk.DELIVERED:
            # GHTK took back "delivered": reopen the order and hold the commission.
            db.execute("UPDATE orders SET fulfilment='shipped', done_at=NULL WHERE code=?", (code,))
        self.cod_sync(db, code, at or now)
        return True

    def handle_ghtk(self, secret, data):
        """GHTK webhook. The secret in the callback address is the only proof of origin GHTK offers."""
        import hmac
        expected = self.cfg.ghtk_webhook_secret
        if len(expected) < 16 or not hmac.compare_digest((secret or '').encode(), expected.encode()):
            return 401, {'success': False}
        label = str(data.get('label_id') or '').strip()[:60]
        partner = str(data.get('partner_id') or '').strip()[:40]
        status = pgah_ghtk.to_int(data.get('status_id'))
        if status is None or not (label or partner):
            return 200, {'success': True}
        with self.store.connect() as db:
            r = None
            if label:
                r = db.execute('SELECT * FROM orders WHERE ship_label=?', (label,)).fetchone()
            if r is None and partner:
                r = db.execute('SELECT * FROM orders WHERE ship_partner_id=?', (partner,)).fetchone()
                if r is not None and r['ship_label'] is None and LABEL_RE.match(label):
                    self._set_label(db, r['code'], label, 1, None, self.collect(r), 'ghtk_adopted')
            if r is None:
                self.store.event(db, None, 'ghtk_unmatched', {'label': label, 'partner': partner, 'status': status})
                return 200, {'success': True}
            self._apply_status(db, r['code'], status, pgah_ghtk.parse_time(data.get('action_time')),
                               str(data.get('reason') or '')[:200], str(data.get('reason_code') or '')[:10],
                               pgah_ghtk.to_int(data.get('fee')), 'webhook')
        return 200, {'success': True}

    def ship_refresh(self, code):
        r = self.order_row(code)
        if r is None or not r['ship_label']:
            return False, 'Đơn chưa có vận đơn.'
        if not self.cfg.ghtk_ready:
            return False, 'Chưa nối GHTK.'
        try:
            t = self.ghtk.track(r['ship_label'])
        except GhtkError as exc:
            return False, f'{code}: {exc}'
        except GhtkUnknown:
            return False, 'GHTK chưa trả lời, thử lại sau.'
        status = pgah_ghtk.to_int(t.get('status'))
        with self.store.connect() as db:
            now_label = db.execute('SELECT ship_label, ship_status, ship_reason, ship_reason_code FROM orders WHERE code=?',
                                   (code,)).fetchone()
            if now_label['ship_label'] != r['ship_label']:
                return False, 'Vận đơn vừa thay đổi, tải lại trang.'
            # Tracking has no reason: keep the one the webhook gave while the status is the same.
            same = now_label['ship_status'] == status
            self._apply_status(db, code, status, pgah_ghtk.parse_time(t.get('modified')),
                               (now_label['ship_reason'] if same else '') or '',
                               (now_label['ship_reason_code'] if same else '') or '',
                               pgah_ghtk.to_int(t.get('ship_money')), 'tracking')
        return True, f'{code}: {pgah_ghtk.STATUS.get(status, t.get("status_text") or "không rõ")}.'

    def ship_poll_once(self):
        """Ask GHTK about every open shipment, in case a webhook never arrives."""
        with self.store.connect() as db:
            codes = [r['code'] for r in db.execute(
                "SELECT code FROM orders WHERE ship_label IS NOT NULL AND fulfilment IN ('new','shipped')"
                ' AND COALESCE(ship_status,1) NOT IN (-1,7,11,21) ORDER BY updated_at LIMIT 100')]
        for code in codes:
            try:
                self.ship_refresh(code)
            except Exception:
                log.exception('GHTK poll failed for %s', code)
            time.sleep(0.3)
        return len(codes)

    def start_polling(self):
        if not self.cfg.ghtk_ready or self.cfg.ghtk_poll_minutes <= 0:
            return

        def loop():
            while True:
                time.sleep(self.cfg.ghtk_poll_minutes * 60)
                try:
                    self.ship_poll_once()
                except Exception:
                    log.exception('GHTK poll failed')
        threading.Thread(target=loop, daemon=True).start()

    def _label_lookup(self, code, r, label, collect, force):
        """Ask GHTK about a shipment made by hand. Returns (error, label, status, fee, collected cash)."""
        if not self.cfg.ghtk_ready:
            return '', label, 1, None, collect
        try:
            t = self.ghtk.track(label)
        except GhtkError as exc:
            return f'GHTK không thấy vận đơn này. {exc}', label, 1, None, collect
        except GhtkUnknown:
            return 'GHTK chưa trả lời, thử lại sau.', label, 1, None, collect
        theirs, error = pgah_ghtk.to_int(t.get('pick_money')), ''
        # GHTK's API may report another phone than the one on the shipment, so the phone alone never refuses.
        partner = str(t.get('partner_id') or '').strip()
        if partner != code and not force:
            other = ORDER_CODE_RE.match(partner[:len(code)])
            if other or not (same_name(t.get('customer_fullname'), r['name']) or same_phone(t.get('customer_tel'), r['phone'])):
                who = ', '.join(str(t[k]).strip()[:120] for k in ('partner_id', 'customer_fullname', 'address') if t.get(k))
                error = (f'Chưa gắn vì vận đơn không khớp đơn {code}. GHTK ghi: {who or "không có tên người nhận"}. '
                         'Nếu đúng là đơn này, đánh dấu "Gắn dù GHTK ghi khác" rồi gắn lại.')
        if not error and not force and collect and theirs is not None and theirs != collect:
            error = (f'Chưa gắn vì GHTK ghi thu hộ {money(theirs)}, còn đơn này cần thu {money(collect)}. '
                     'Nếu vẫn đúng, đánh dấu "Gắn dù GHTK ghi khác" rồi gắn lại.')
        return (error, str(t.get('label_id') or label), pgah_ghtk.to_int(t.get('status'), 1), pgah_ghtk.to_int(t.get('ship_money')),
                collect if theirs is None else theirs)

    def ship_link(self, code, label, force=False):
        """Attach a shipment the owner created by hand on the GHTK website."""
        label = (label or '').strip()
        r = self.order_row(code)
        if r is None or not LABEL_RE.match(label):
            return False, 'Mã vận đơn chưa đúng.'
        if r['ship_label'] or r['method'] in MARKETS or r['status'] not in PAYABLE or r['fulfilment'] not in ('new', 'shipped'):
            return False, f'{code} không gắn thêm vận đơn được.'
        error, label, status, fee, collect = self._label_lookup(code, r, label, self.collect(r), force)
        if error:
            return False, error
        with self.store.connect() as db:
            used = db.execute('SELECT code FROM orders WHERE ship_label=?', (label,)).fetchone()
            if used:
                return False, f'Vận đơn này đã gắn với đơn {used["code"]}.'
            self._set_label(db, code, label, status, fee, collect, 'ghtk_linked')
        self._mail_shipped(code)
        return True, f'{code}: đã gắn vận đơn {label}.'

    def _release_label(self, db, code, kind):
        db.execute("UPDATE orders SET ship_label=NULL, ship_partner_id=NULL, ship_state=NULL, ship_status=NULL,"
                   " ship_status_at=NULL, ship_reason=NULL, ship_reason_code=NULL, ship_fee=NULL, ship_mailed=NULL, ship_cod=NULL,"
                   " ship_attempt=ship_attempt+1, fulfilment='new', updated_at=? WHERE code=?", (now_iso(), code))
        self.store.event(db, code, kind)

    def ship_cancel(self, code):
        r = self.order_row(code)
        if r is None or not r['ship_label'] or bucket(r) != 'label':
            return False, 'Vận đơn này không hủy được nữa.'
        if not self.cfg.ghtk_ready:
            return False, 'Chưa nối GHTK.'
        try:
            self.ghtk.cancel(r['ship_label'])
        except GhtkError as exc:
            try:  # already cancelled on GHTK's side counts as done
                gone = pgah_ghtk.to_int(self.ghtk.track(r['ship_label']).get('status')) == -1
            except (GhtkError, GhtkUnknown):
                gone = False
            if not gone:
                return False, f'{code}: GHTK không cho hủy. {exc}'
        except GhtkUnknown:
            return False, 'GHTK chưa trả lời. Bấm Cập nhật trạng thái để xem đã hủy chưa.'
        with self.store.connect() as db:
            self._release_label(db, code, 'ghtk_cancelled')
        return True, f'{code}: đã hủy vận đơn, đơn về lại mục Cần gửi.'

    def ship_again(self, code):
        r = self.order_row(code)
        if r is None or not r['ship_label'] or r['ship_status'] not in (-1, 7, 11, 13, 21) \
                or r['fulfilment'] not in ('new', 'shipped'):
            return False, 'Đơn này chưa gửi lại được.'
        with self.store.connect() as db:
            self._release_label(db, code, 'ship_again')
        return True, f'{code}: đã đưa về mục Cần gửi để tạo vận đơn mới.'

    def edit_address(self, code, form):
        r = self.order_row(code)
        if r is None or r['ship_label'] or r['ship_state'] or r['fulfilment'] != 'new':
            return False, 'Đơn đã có vận đơn, không sửa địa chỉ được.'
        new = {k: re.sub(r'\s+', ' ', re.sub(r'[\x00-\x1f\x7f]', ' ', form.get(k, ''))).strip()[:n]
               for k, n in (('name', 80), ('phone', 20), ('address', 200), ('ward', 80), ('province', 80))}
        picked = int(form.get('ward_picked') == '1')
        new['phone'] = re.sub(r'[\s.\-()]', '', new['phone'])
        if len(new['name']) < 2 or not self.phone_ok(new['phone']) or len(new['address']) < 5 \
                or len(new['ward']) < 2 or len(new['province']) < 2:
            return False, 'Chưa lưu: ' + ('chọn phường/xã trong danh sách.' if len(new['ward']) < 2 or len(new['province']) < 2 else 'tên, số điện thoại hoặc số nhà, đường chưa đủ.')
        with self.store.connect() as db:
            before = {k: r[k] for k in new}
            db.execute('UPDATE orders SET name=?, phone=?, address=?, ward=?, province=?, ward_picked=?, updated_at=? WHERE code=?',
                       (new['name'], new['phone'], new['address'], new['ward'], new['province'], picked, now_iso(), code))
            self.store.event(db, code, 'address_edited', before)
        self.telegram_wake.set()
        return True, 'Đã lưu địa chỉ.'

    # ------------------------------------------------------------ admin actions
    def admin_ship_action(self, action, form, lists):
        """Returns (message, tab, code to open)."""
        code = form.get('code', '')
        if action == 'create':
            codes = lists.get('code', [])
            results = self.ship_create_many(codes, {c: form.get('weight_' + c) for c in codes})
            if not results:
                return 'Chưa chọn đơn nào.', 'ship', ''
            good = sum(1 for ok, _ in results if ok)
            if len(results) == 1:
                r = self.order_row(codes[0])
                return results[0][1], bucket(r) if r else 'ship', codes[0] if r else ''
            lines = [f'Đã tạo {good}/{len(results)} vận đơn.'] + [m for ok, m in results if not ok]
            return ' '.join(lines), 'label' if good else 'ship', ''
        handlers = {'link': lambda: self.ship_link(code, form.get('label'), form.get('force') == '1'),
                    'cancel': lambda: self.ship_cancel(code), 'again': lambda: self.ship_again(code),
                    'refresh': lambda: self.ship_refresh(code), 'address': lambda: self.edit_address(code, form),
                    'approve': lambda: self.address_approve(code, form.get('mark'), form.get('choice')),
                    'mail': lambda: self.mail_again(code, form.get('kind'), form.get('email')),
                    'seen': lambda: self.trouble_seen(code)}
        if action not in handlers:
            return 'Thao tác không hợp lệ.', 'ship', ''
        _, message = handlers[action]()
        r = self.order_row(code)
        return message, bucket(r) if r else 'ship', code if r else ''

    def trouble_seen(self, code):
        """The owner has dealt with a delayed delivery; GHTK's next report about it asks again."""
        r = self.order_row(code)
        if r is None or bucket(r) != 'trouble' or r['ship_status'] != 10:
            return False, 'Đơn này không còn chờ xử lý.'
        with self.store.connect() as db:
            db.execute("UPDATE orders SET ship_seen=COALESCE(ship_status_at,'-') WHERE code=?", (code,))
            self.store.event(db, code, 'trouble_seen')
        return True, f'{code}: đã xử lý, chờ GHTK giao lại.'

    def admin_set_fulfilment(self, code, value):
        r = self.order_row(code)
        if r is None:
            return 'Không tìm thấy đơn.', 'ship', ''
        if value in ('cancelled', 'new') and r['ship_label'] and bucket(r) in ('label', 'moving'):
            return 'Đơn đang có vận đơn GHTK. Hủy vận đơn trước.', bucket(r), code
        if value != 'new' and (uncertain(r) or r['ship_state'] == 'creating') and not r['ship_label']:
            return 'Bấm Kiểm tra lại với GHTK trước khi đổi trạng thái.', bucket(r), code
        ok = self.set_fulfilment(code, value)
        return ('Đã lưu.' if ok else 'Không đổi được trạng thái.'), bucket(self.order_row(code)), code

    def label_pdf(self, code):
        r = self.order_row(code)
        if r is not None and r['method'] == 'tiktok':
            return self.tiktok_label(r['channel_ref'])
        if r is None or not r['ship_label'] or not self.cfg.ghtk_ready:
            return None, 'Đơn này chưa in nhãn được.'
        try:
            return self.ghtk.label_pdf(r['ship_label']), ''
        except GhtkError as exc:
            return None, str(exc)
        except GhtkUnknown:
            return None, 'GHTK chưa trả lời, thử lại sau.'

    # ------------------------------------------------------------ pages
    def _shell(self, title, main, active='orders', q=''):
        base = html.escape(self.cfg.public_base)
        work = self.work()
        todo = len(work['send']) + len(self.tasks(work))
        orders = len(work['ship']) + len(work['hand']) + len(work['locked']) + len(work['trouble'])
        kol, errors = len(work['kol']), self.errors_new()
        waiting = kol + errors
        pages = {'home': (ADMIN, 'home', 'Hôm nay', todo), 'orders': (f'{ADMIN}?tab=todo', 'orders', 'Đơn hàng', orders),
                 'users': (f'{ADMIN}/users', 'user', 'Người dùng app', 0), 'errors': (f'{ADMIN}/errors', 'warn', 'Báo lỗi từ app', errors), 'kol': (f'{ADMIN}/kol', 'kol', 'KOL', kol),
                 'sales': (f'{ADMIN}/sales', 'sales', 'Doanh thu', 0), 'channels': (f'{ADMIN}/channels', 'store', 'Sàn bán hàng', 0),
                 'links': (f'{ADMIN}/settings', 'plug', 'Kết nối', 0)}

        def item(key):
            href, pic, text, n = pages[key]
            return f'<a class="nv{" on" if key == active else ""}" href="{href}">{icon(pic, 20)}{text}{f"<b>{n}</b>" if n else ""}</a>'

        def tab(key):
            href, pic, text, n = pages[key]
            return f'<a{" class=on" if key == active else ""} href="{href}">{icon(pic, 22)}{text}{f"<em>{n}</em>" if n else ""}</a>'
        leave = f'<form method="post" action="{ADMIN}/logout"><button class="nv">{icon("out", 20)}Đăng xuất</button></form>'
        logo = f'<img src="{base}{LOGO}" width="38" height="38" alt="{{}}">'
        rest = ('users', 'errors', 'kol', 'channels', 'links')
        inner = active in rest
        rest_items = ''.join(map(item, rest)) + leave
        return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
                f'<link rel="icon" href="{base}{LOGO}"><title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="app">'
                f'<nav class="side" aria-label="Menu chính"><a class="brand" href="{ADMIN}">{logo.format("")}<span>PG Auto Health<small>Quản trị shop</small></span></a>'
                f'{"".join(map(item, ("home", "orders", "sales")))}<details{" open" if inner else ""}><summary class="nv">{icon("menu", 20)}Khác{f"<b>{waiting}</b>" if waiting else ""}</summary>{rest_items}</details></nav>'
                f'<div class="top"><a href="{ADMIN}">{logo.format("Hôm nay")}</a><form class="find" method="get" action="{ADMIN}/search" role="search">{icon("search", 20)}'
                f'<label for="q">Tìm khách, số điện thoại, mã đơn</label><input id="q" name="q" type="search" autocomplete="off" value="{html.escape(q)}" placeholder="Tìm khách, số điện thoại, mã đơn">'
                f'<div class="res" hidden></div></form><a class="btn" href="{ADMIN}/new">{icon("plus", 20)}Thêm đơn</a></div>'
                f'<main>{main}</main></div><nav class="mb" aria-label="Menu điện thoại">{tab("home")}{tab("orders")}'
                f'<a class="plus" href="{ADMIN}/new" aria-label="Thêm đơn"><span>{icon("plus", 26)}</span></a>{tab("sales")}'
                f'<details><summary{" class=on" if inner else ""}>{icon("menu", 22)}Khác{f"<em>{waiting}</em>" if waiting else ""}</summary><div>{rest_items}</div></details></nav>'
                f'<script>{JS}</script></body></html>')

    def admin_orders_page(self, query):
        with self.store.connect() as db:
            rows = db.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 5000').fetchall()
        way = query.get('pay') if query.get('pay') in PAY_WAYS else ''
        rows, everything = [r for r in rows if not way or r['method'] == way], rows
        groups = {}
        for r in rows:
            groups.setdefault(bucket(r), []).append(r)
        lists = {tab: [r for b in buckets for r in groups.get(b, ())] for tab, _, buckets in TABS}
        q = (query.get('q') or '').strip()[:80]
        tab = TAB_OF.get(query.get('tab'), query.get('tab'))
        opened = self.order_row(query.get('open', ''))
        msg = f'<div class="msg" role="status">{html.escape(query["msg"][:900])}</div>' if query.get('msg') else ''
        if opened is not None and opened['method'] not in MARKETS:
            back = {k: query[k] for k in ('tab', 'q', 'pay', 'page') if query.get(k)}
            page = self._order_page(opened, query.get('weight'), f'{ADMIN}?{urlencode(back)}' if back else ADMIN, 'Về Đơn hàng' if back else 'Về Hôm nay')
            return self._shell(f'{opened["name"]}, đơn {opened["code"]}', msg + page, 'orders' if back else 'home')
        if tab not in lists:
            tab = TAB_OF[bucket(opened)] if opened is not None else '' if way else 'todo'      # '': every order of one way to pay
        shown = [r for r in rows if order_matches(r, q)] if q else lists[tab] if tab else rows
        total = len(shown)
        shown, page = pgah_pages.cut(shown, query, opened is not None and (lambda r: r['code'] == opened['code']))
        where = {**({'q': q} if q else {'tab': tab} if tab else {}), **({'pay': way} if way else {})}
        e = html.escape
        out = [f'<header><h1>{f"Đơn có “{e(q)}”" if q else "Đơn hàng"}</h1></header>']
        out.append('<div class="tabs">' + ''.join(
            f'<a class="{"on" if k == tab and not q else "warn" if k == "todo" and groups.get("trouble") else ""}" '
            f'href="{ADMIN}?tab={k}{f"&amp;pay={way}" if way else ""}"><b>{len(lists[k])}</b>{label}</a>' for k, label, _ in TABS) + '</div>')
        here = [r for r in everything if (order_matches(r, q) if q else not tab or bucket(r) in dict((k, v) for k, _, v in TABS)[tab])]
        out.append('<nav class="seg ways" aria-label="Thanh toán qua">' + ''.join(
            f'<a href="{ADMIN}?{e(urlencode({**({"q": q} if q else {"tab": tab or "todo"} if tab or not k else {}), **({"pay": k} if k else {})}))}"{" aria-current=page" if k == way else ""}>{name} <span>{n}</span></a>'
            for k, name, n in (('', 'Mọi kênh', len(here)), *((k, name, sum(r['method'] == k for r in here)) for k, name in PAY_WAYS.items()))) + '</nav>')
        out.append(msg)
        if not self.cfg.ghtk_ready:
            out.append('<div class="msg note">Chưa nối GHTK, nên nút Gửi hàng chưa hiện. '
                       'Vẫn đổi trạng thái đơn bằng tay được.</div>')
        bulk = tab == 'todo' and not q and self.cfg.ghtk_ready and bool(groups.get('ship'))
        table = self._table(shown, {**where, 'page': page}, q, opened, bulk)
        if bulk and shown:
            table = (f'<form method="get" action="{ADMIN}/ship" id="bulk">{table}<div class="bulk"><span id="picked">'
                     f'Chọn nhiều đơn để gửi cùng lúc</span><button>{icon("truck", 20)}Gửi GHTK</button></div></form>')
        table += pgah_pages.bar(page, total, 'đơn', lambda n: f'{ADMIN}?' + urlencode({**where, 'page': n}))
        out.append(f'<div class="split"><section class="list">{table}</section>'
                   + (self.market_panel(opened, f'{ADMIN}?' + urlencode({**where, 'page': page})) if opened is not None else '') + '</div>')
        return self._shell('Đơn hàng PG Auto Health', ''.join(out), q=q)

    def _next_step(self, r):
        """Button of the list."""
        e = html.escape
        b, code = bucket(r), e(r['code'])
        go = lambda text: f'<a class="btn" href="{ADMIN}?tab={b}&amp;open={code}">{text}</a>'
        if b == 'hand':
            return go('Xem đơn')
        if b == 'ship' and self.address_review(r)['locked']:
            return go('Sửa địa chỉ')
        if b == 'ship':
            return f'<a class="btn" href="{ADMIN}/ship?code={code}">Gửi hàng</a>' if self.cfg.ghtk_ready else go('Xem đơn')
        if b == 'label' and r['ship_label'] and self.cfg.ghtk_ready:
            return f'<a class="btn" target="_blank" href="{ADMIN}/label/{code}">{icon("print", 18)}In nhãn</a>'
        return go('Xử lý') if b == 'trouble' else ''

    def _status(self, r):
        """(tone, text); a longer note follows ': '."""
        b, tone, text = bucket(r), '', ''
        if b == 'hand':
            return 'wait', f'Chờ giao cho {r["carrier"]}'
        if b == 'ship':
            tone, text = 'wait', 'Cần chọn địa chỉ' if self.address_review(r)['locked'] else 'Cần gửi'
        elif b in ('label', 'moving', 'trouble'):
            tone = 'stop' if b == 'trouble' else 'go'
            text = self._ship_text(r) if r['ship_label'] or b == 'trouble' else 'Đang tạo vận đơn' if b == 'label' else 'Đang giao'
        elif b in ('unpaid', 'dropped'):
            text = PAY_VI.get(r['status'], r['status']) + (': tự chuyển khi tiền vào' if b == 'unpaid' else '')
        else:
            tone, text = 'good' if b == 'done' else '', FULFILMENT_VI[r['fulfilment']]
        return tone, text

    def _tone(self, r):
        return self._status(r)[0]

    def _short(self, r):
        return self._status(r)[1].partition(': ')[0]

    def _tag(self, r):
        """Status pill, with the longer note under it when there is one."""
        tone, text = self._status(r)
        short, _, note = html.escape(text).partition(': ')
        return f'<span class="tag {tone}">{short}</span>' + (f'<small>{note}</small>' if note else '')

    def _ship_text(self, r):
        if uncertain(r):
            return 'Chưa rõ GHTK đã nhận đơn chưa'
        text = pgah_ghtk.STATUS.get(r['ship_status'], 'Đã có vận đơn')
        return f'{text}: {r["ship_reason"]}' if r['ship_reason'] else text

    def _table(self, rows, where, q, opened, bulk):
        e = html.escape
        if not rows:
            return '<p class="empty">' + ('Không tìm thấy đơn nào.' if q else 'Không có đơn nào ở mục này.') + '</p>'
        body = []
        for r in rows:
            b, code = bucket(r), e(r['code'])
            v = self.address_review(r) if b == 'ship' else None
            addr = pgah_email.address(v['order'] if v else r)
            href = f'{ADMIN}?' + e(urlencode({**where, 'open': r['code']}))
            ready = b == 'ship' and not v['locked'] and self.cfg.ghtk_ready
            pick = ('<td class="pick">' + (f'<input type="checkbox" name="code" value="{code}" aria-label="Chọn đơn {code}">' if ready else '') + '</td>'
                    if bulk else '')
            on = ' class="on"' if opened is not None and opened['code'] == r['code'] else ''
            label = r['ship_label'] or r['carrier_code']
            fee = f'<small>Phí {money(r["ship_fee"])}</small>' if r['ship_fee'] else self.fee_text([r]) if ready else ''
            body.append(
                f'<tr{on}>{pick}<td><a href="{href}">{e(r["name"])}</a><small class="code">{e(r["phone"])}</small></td>'
                f'<td class="hs code">{code}<small>{e(when(r["created_at"]))}</small></td>'
                f'<td class="addr">{e(addr) or "Chưa rõ địa chỉ"}</td>'
                f'<td class="num"><b>{money(r["amount"])}</b><small>{e(paid_text(r))}, {r["qty"]} bộ</small></td>'
                f'<td class="hs code">{e(label) if label else "Chưa có"}{fee}</td>'
                f'<td class="state">{self._tag(r)}</td><td class="end">{self._next_step(r)}</td></tr>')
        return ('<table class="orders"><thead><tr>' + ('<th class="pick"></th>' if bulk else '')
                + '<th>Người nhận</th><th class="hs">Mã đơn</th><th class="addr">Địa chỉ</th><th class="num">Số tiền</th><th class="hs">Vận đơn</th><th>Trạng thái</th><th class="end"></th></tr></thead><tbody>'
                + ''.join(body) + '</tbody></table>')

    def _post(self, action, code, button, cls='soft', inner='', confirm=''):
        ask = f' data-confirm="{html.escape(confirm)}"' if confirm else ''
        return (f'<form method="post" action="{ADMIN}/ship/{action}"{ask}><input type="hidden" name="code" '
                f'value="{html.escape(code)}">{inner}<button class="{cls}">{button}</button></form>')

    def place_line(self, v):
        """How sure the address is, in one line: v from address_review."""
        e, o = html.escape, v['order']
        if v['locked']:
            tone, text = ('ask' if v['choices'] and v['split'] else 'no'), ' '.join(v['reasons'])
        elif v['reasons']:
            tone, text = '', 'Anh đã cho giữ nguyên địa chỉ này.'
        elif v['moved']:
            tone, text = '', f'Địa chỉ đúng. Khách ghi tên cũ {v["moved"]}, đã đổi sang tên mới.'
        else:
            tone, text = '', 'Địa chỉ đúng'
            if v['also']:
                was = [h.was.split(', ')[1] for h in v['also']]
                text += f'. Nếu khách ở {" hoặc ".join(dict.fromkeys(was[:3]))} cũ thì chọn lại, vì nơi đó từng có {o["ward"]}.'
        return f'<div class="st {tone}">{icon("pin" if v["locked"] else "ok", 18)}<span>{e(text)}</span></div>'

    def place_choices(self, r, v, back=''):
        """Buttons for the wards a typed name can mean, and a question ready to send to the buyer."""
        e = html.escape
        hidden = f'<input type="hidden" name="mark" value="{v["mark"]}">' + (f'<input type="hidden" name="back" value="{back}">' if back else '')
        forms = ''.join(self._post('approve', r['code'], e(text), 'soft', f'{hidden}<input type="hidden" name="choice" value="{i}">')
                        for i, (text, _) in enumerate(v['choices']))
        if not v['split']:
            return forms
        names = [h.ward for h in v['order']['hits']]
        ask = (f'Chào bạn, {v["order"]["ward"]} ở địa chỉ của bạn nay thuộc {", ".join(names[:-1])} hoặc {names[-1]}. Nhà mình thuộc nơi nào để shop gửi hàng cho đúng ạ?'
               if v['choices'] else f'Chào bạn, {v["order"]["province"]} có nhiều nơi tên {v["order"]["ward"]}. Nhà mình thuộc quận/huyện nào để shop gửi hàng cho đúng ạ?')
        return ('<div class="pickw">' + (f'<p>Nhà khách nay thuộc nơi nào?</p>{forms}' if forms else '')
                + f'<button type="button" class="soft quiet" data-copy="{e(ask)}" data-say="Đã chép tin, dán vào Zalo cho khách">{icon("copy", 18)}Chép tin hỏi khách</button></div>')

    def _order_page(self, r, weight_arg, back, back_text):
        """One order on its own page: the address, the one next step, and the rest under "Xem thêm"."""
        e = html.escape
        code, b, ready = r['code'], bucket(r), self.cfg.ghtk_ready
        v = self.address_review(r)
        goods = f'{r["qty"]} bộ, ' + (f'thu hộ {money(r["amount"])}' if self.collect(r) and b == 'ship' else f'{money(r["amount"])}, {paid_text(r)}')
        act = lambda href, pic, text, cls='soft', new='': f'<a class="btn {cls}" href="{href}"{new}>{icon(pic, 18)}{text}</a>'
        now = pgah_email.address(v['order'] if v['moved'] else r)
        out = [f'<a class="back" href="{e(back)}">{icon("back", 18)}{back_text}</a>'
               f'<header><div><h1>{e(r["name"])} {self._tag(r)}</h1><p>Mã <span class="code">{e(code)}</span>, đặt {e(when(r["created_at"]))}, {e(goods)}</p></div>'
               f'<div class="acts">{act("tel:" + e(r["phone"]), "phone", "Gọi khách")}'
               f'<button type="button" class="soft" data-copy="{e(r["name"])}, {e(r["phone"])}, {e(now)}">{icon("copy", 18)}Chép địa chỉ</button></div></header>']
        card = lambda title, body, extra='': f'<section class="card"><div class="bar"><h2>{title}</h2>{extra}</div>{body}</section>'
        # ---- left: where it goes and what has happened
        note = [('Ghi chú', e(r['note']))] if r['note'] else []
        if b == 'ship':
            split = v['locked'] and v['split']
            place = (self.place_line(v) + (self.place_choices(r, v) if split else '')
                     + self._post('address', code, 'Lưu địa chỉ', '' if v['locked'] else 'soft', ward_picker(r, v)
                                  + '<div class="grid">' + ''.join(f'<div><label for="a-{k}">{t}</label><input id="a-{k}" name="{k}" value="{e(r[k] or "")}" required></div>'
                                                                   for k, t in (('name', 'Người nhận'), ('phone', 'Số điện thoại'))) + '</div>').replace('<form ', '<form class="place" ', 1)
                     + (self.place_choices(r, v) if v['locked'] and not v['split'] else ''))
            person = [('Khách đã ghi', e(pgah_email.address(r)))] if v['moved'] or v['locked'] else []
            place += facts([*person, ('Email', e(r['email']) if r['email'] else 'Khách không để lại'), *note])
        else:
            place = facts([('Người nhận', e(r['name'])), ('Số điện thoại', f'<a href="tel:{e(r["phone"])}">{e(r["phone"])}</a>'), ('Địa chỉ', e(now)),
                           ('Email', e(r['email']) if r['email'] else 'Khách không để lại'), *note])
        left = card('Địa chỉ nhận hàng', place) + card('Hành trình đơn', self._journey(r) + self.mail_box(r))
        # ---- right: the next step, the money, the rest
        rows, steps, tips = [], [], []
        if b == 'ship' and ready:
            weight = self.parcel_weight(r, weight_arg)
            fee, why, _ = (None, 'Chờ chọn địa chỉ', '') if v['locked'] else self.quote_fee(r, weight)
            rows += [('GHTK sẽ ghi', 'Chờ chọn địa chỉ' if v['locked'] else e(f'{v["order"]["phone"]}, {pgah_email.address(v["order"])}')),
                     ('Phí, shop trả', f'<b>{money(fee)}</b>' if fee is not None else e(why) if v['locked'] else f'<span class="bad">{e(why)}</span>'),
                     ('Thu hộ', f'<b>{money(r["amount"])}</b> khi giao' if self.collect(r) else '0đ, khách đã trả'),
                     ('Cân nặng', f'<form class="weigh" method="get" action="{ADMIN}"><input type="hidden" name="open" value="{e(code)}">'
                                  f'<input name="weight" type="number" min="1" max="20000" value="{weight}" aria-label="Cân nặng cả hộp, gram"> g<button class="soft">Tính lại phí</button></form>'),
                     ('Lấy tại', f'{e(self.cfg.ghtk_pick_address)}, {e(self.cfg.ghtk_pick_ward)}'), ('Xem hàng', 'Khách được mở xem')]
            if fee is not None:
                steps.append(self._post('create', code, f'{icon("truck", 18)}Gửi hàng, phí {money(fee)}', '',
                                        f'<input type="hidden" name="weight_{e(code)}" value="{weight}">'))
                tips.append('Bấm là đăng đơn thật trên GHTK' + (' và gửi mail mã vận đơn cho khách.' if r['email'] else '.'))
        if r['ship_label']:
            lab = quote(r['ship_label'], safe='')
            rows += [('Mã vận đơn', f'<a target="_blank" rel="noopener" href="{pgah_email.TRACK_URL}{lab}">{e(r["ship_label"])}</a>'), ('Trạng thái', e(self._ship_text(r))),
                     *([('Cập nhật', e(when(r['ship_status_at'])))] if r['ship_status_at'] else []), *([('Tạo lúc', e(when(r['ship_created_at'])))] if r['ship_created_at'] else []),
                     *([('Phí GHTK', money(r['ship_fee']))] if r['ship_fee'] else []), ('Thu hộ', money(r['ship_cod'] or 0)),
                     *([('Cân nặng', f'{r["ship_weight"]} g')] if r['ship_weight'] else [])]
            if ready and b == 'label':
                steps.append(act(f'{ADMIN}/label/{e(code)}', 'print', 'In nhãn', '', ' target="_blank"'))
            if ready and b in ('label', 'moving', 'trouble'):
                steps.append(self._post('refresh', code, 'Cập nhật trạng thái'))
            if ready and b == 'label':
                steps.append(self._post('cancel', code, 'Hủy vận đơn', confirm=f'Hủy vận đơn của {code} trên GHTK?'))
        warn = ''
        if r['ship_cod'] and r['status'] == 'paid' and r['method'] != 'cod' and b in ('label', 'moving', 'trouble'):
            warn = (f'<div class="msg note">Khách đã chuyển khoản nhưng vận đơn vẫn thu hộ {money(r["ship_cod"])}. '
                    'Sửa tiền thu hộ trên GHTK về 0đ để khách không trả hai lần.</div>')
        if b == 'trouble':
            if uncertain(r):
                warn += ('<p>GHTK không trả lời lúc tạo vận đơn. Bấm nút dưới để hỏi lại: nếu GHTK đã có đơn thì lấy '
                         'mã vận đơn về, nếu chưa có thì đăng đơn. Không bị trùng đơn.</p>')
                steps += [self._post('create', code, 'Kiểm tra lại với GHTK', '')] if ready else []
            else:
                steps.insert(0, act('tel:' + e(r['phone']), 'phone', f'Gọi khách {e(r["phone"])}', ''))
                if r['ship_status'] == 10:
                    steps.append(self._post('seen', code, 'Đã xử lý, chờ giao lại'))
                if r['ship_status'] in (-1, 7, 11, 13, 21):
                    steps.append(self._post('again', code, 'Gửi lại, tạo vận đơn mới', confirm=f'Đưa {code} về mục Cần gửi?'))
        if b == 'ship' and not ready:
            warn = '<p>Chưa nối GHTK, nên nút Gửi hàng chưa hiện.</p>'
        if not rows and not warn:
            rows.append(('Trạng thái', e(self._status(r)[1].replace(': ', ', '))))
        ship = warn + facts(rows) + (f'<div class="acts">{"".join(steps)}</div>' if steps else '') + ''.join(f'<small>{x}</small>' for x in tips)
        other = ''
        if not r['ship_label'] and not r['ship_state'] and b in ('ship', 'moving') and r['status'] in PAYABLE:
            other += self._post('link', code, 'Gắn vận đơn', inner='<label for="lb">Đã tạo vận đơn trên GHTK rồi</label><input id="lb" name="label" required placeholder="Mã vận đơn GHTK" autocomplete="off">'
                                '<label class="check"><input type="checkbox" name="force" value="1">Gắn dù GHTK ghi khác tên hoặc số điện thoại</label>').replace('<form ', '<form class="line" ', 1)
        options = ''.join(f'<option value="{k}"{" selected" if r["fulfilment"] == k else ""}>{t}</option>'
                          for k, t in FULFILMENT_VI.items())
        other += (f'<form class="line" method="post" action="{ADMIN}/orders/{e(code)}"><label for="ff">Đổi trạng thái, hủy đơn bằng tay</label>'
                  f'<select id="ff" name="fulfilment">{options}</select><button class="soft">Lưu</button></form>')
        right = card('Gửi hàng' if b == 'ship' else 'Vận đơn', ship) + card('Thanh toán', self._money(r)) + card('Thao tác khác', other)
        out.append(f'<div class="two"><div>{left}</div><div>{right}</div></div>')
        return ''.join(out)

    def _money(self, r):
        e = html.escape
        lines = [('Hàng', f'{r["qty"]} bộ ELM327 × {money(r["unit_price"])}'), ('Tiền hàng', money(r['qty'] * r['unit_price']))]
        if r['discount_amount']:
            lines.append((f'Giảm mã {e(r["kol_code"] or "")}', '-' + money(r['discount_amount'])))
        lines += [('Phí giao thu khách', money(r['shipping_fee'])), ('Tổng', f'<b>{money(r["amount"])}</b>'),
                  (('Đã gồm VAT' if r['vat_included'] else 'VAT'), money(r['vat_amount'])), ('Cách trả', e(paid_text(r))),
                  *([('Nhận tiền lúc', e(when(r['paid_at'])))] if r['paid_at'] else []), ('Mã giao dịch', e(r['momo_trans_id'] or 'chưa có'))]
        return facts(lines)

    def _journey(self, r):
        e = html.escape
        done, picked = r['fulfilment'] == 'done', r['ship_status'] in (3, 4, 5, 6, 9, 10, 11, 13, 20, 21)
        steps = [('Khách đặt hàng', when(r['created_at']), True),
                 ('Đã nhận tiền', when(r['paid_at']) if r['paid_at'] else '', r['status'] == 'paid'),
                 ('Tạo vận đơn', when(r['ship_created_at']) if r['ship_label'] else '', bool(r['ship_label'])),
                 ('GHTK đã lấy hàng', '', picked),
                 ('Giao thành công', when(r['done_at']) if done else '', done)]
        if r['method'] == 'cod':              # money comes last
            steps.append(('Đã thu tiền COD', *steps.pop(1)[1:]))
        return '<ol class="steps">' + ''.join(
            f'<li class="{"ok" if ok else ""}">{t}{f"<small>{e(note)}</small>" if note else ""}</li>'
            for t, note, ok in steps) + '</ol>'

    def admin_ship_review(self, codes):
        """Fees of the chosen orders before the owner confirms them together."""
        e = html.escape
        codes = [c for c in dict.fromkeys(codes) if ORDER_CODE_RE.match(c)][:MAX_BULK]
        rows = [r for r in map(self.order_row, codes) if r is not None and bucket(r) == 'ship']
        if not rows or not self.cfg.ghtk_ready:
            return None
        with ThreadPoolExecutor(max_workers=4) as pool:
            fees = list(pool.map(lambda r: self.quote_fee(r, self.parcel_weight(r)), rows))
        body, total, good = [], 0, 0
        for r, (fee, why, fixed) in zip(rows, fees):
            code = e(r['code'])
            if self.address_review(r)['locked']:
                fee, why = None, 'địa chỉ cần chọn lại trước.'
            if fee is not None:
                total, good = total + fee, good + 1
                last = (f'<b>{money(fee)}</b><input type="hidden" name="code" value="{code}">'
                        f'<input type="hidden" name="weight_{code}" value="{self.parcel_weight(r)}">')
            else:
                last = f'<small class="bad">Bỏ qua: {e(why)}</small>'
            body.append(f'<tr><td><a href="{ADMIN}?tab=ship&amp;open={code}">{e(r["name"])}</a><small>{e(pgah_email.address(r))}</small>'
                        + (f'<small class="ok">Gửi GHTK: {e(fixed)}</small>' if fixed else '')
                        + f'<small class="code">{code}, {r["qty"]} bộ, {self.parcel_weight(r)} g{", thu hộ " + money(r["amount"]) if self.collect(r) else ""}</small></td>'
                        f'<td class="num">{last}</td></tr>')
        confirm = (f'<div class="bulk live"><span>Tổng phí <b>{money(total)}</b>, shop trả</span>'
                   f'<button>{icon("truck", 20)}Gửi {good} đơn</button></div>') if good else ''
        main = (f'<header><div><h1>{f"Gửi {good} đơn qua GHTK?" if good else "Chưa gửi được đơn nào"}</h1><p>Phí do GHTK báo, đã gồm phụ phí xăng dầu. '
                'Bấm gửi là đăng đơn thật.</p></div>'
                f'<a class="btn soft" href="{ADMIN}?tab=todo">Để sau</a></header>'
                f'<form method="post" action="{ADMIN}/ship/create"><section class="list"><table><thead><tr>'
                f'<th>Người nhận</th><th class="num">Phí GHTK</th></tr></thead><tbody>{"".join(body)}</tbody></table>{confirm}</section></form>')
        return self._shell('Gửi hàng', f'<div class="narrow">{main}</div>')
