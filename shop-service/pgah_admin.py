"""Order admin for pgautohealth.com: work queues, GHTK shipping, order detail.

Mixed into pgah_shop.App. Pages are server-rendered and work without JavaScript.
Anything that costs money or changes a shipment is a POST the owner confirms.
"""
import html
import json
import logging
import re
import threading
import time
import unicodedata
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from urllib.parse import quote, urlencode

import pgah_email
import pgah_ghtk
from pgah_ghtk import GhtkError, GhtkUnknown

VN = timezone(timedelta(hours=7))
PREFIX = '/api/shop'
ADMIN = PREFIX + '/admin'
log = logging.getLogger('pgah-shop.admin')

LABEL_RE = re.compile(r'^[A-Za-z0-9][A-Za-z0-9._\-]{4,59}$')
ORDER_CODE_RE = re.compile(r'^PG[A-Z0-9]{6,16}$')
PHONE_DIGITS = re.compile(r'\D')
CLAIM_SECONDS = 120        # a "creating" claim older than this means the service stopped midway
UNPAID_DAYS = 3            # older unpaid orders move out of the daily queue
MAX_BULK = 20

SHIP_COLUMNS = {
    'ship_label': 'TEXT', 'ship_partner_id': 'TEXT', 'ship_state': 'TEXT', 'ship_claimed_at': 'REAL',
    'ship_status': 'INTEGER', 'ship_status_at': 'TEXT', 'ship_reason': 'TEXT', 'ship_reason_code': 'TEXT',
    'ship_fee': 'INTEGER', 'ship_weight': 'INTEGER', 'ship_created_at': 'TEXT',
    'ship_attempt': 'INTEGER NOT NULL DEFAULT 0', 'ship_mailed': 'TEXT',
}
TABS = (('ship', 'Cần gửi'), ('label', 'Chờ lấy hàng'), ('moving', 'Đang giao'),
        ('trouble', 'Cần xử lý'), ('unpaid', 'Chờ thanh toán'))
MORE_TABS = (('done', 'Đã giao'), ('closed', 'Hủy hoặc hoàn'), ('dropped', 'Khách bỏ dở'))
FULFILMENT_VI = {'new': 'Chưa gửi', 'shipped': 'Đang giao', 'done': 'Đã giao',
                 'cancelled': 'Đã hủy', 'returned': 'Đã hoàn hàng'}
PAY_VI = {'pending': 'Chờ thanh toán', 'paid': 'Đã thanh toán', 'failed': 'Thanh toán lỗi',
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


def uncertain(r):
    """GHTK may already hold this order although we have no tracking code for it."""
    return not r['ship_label'] and (r['ship_state'] == 'unknown' or (
        r['ship_state'] == 'creating' and time.time() - (r['ship_claimed_at'] or 0) > CLAIM_SECONDS))


def bucket(r):
    """Which queue an order belongs to."""
    if r['fulfilment'] == 'done':
        return 'done'
    if r['fulfilment'] in ('cancelled', 'returned'):
        return 'closed'
    if r['ship_label']:
        s = r['ship_status']
        if s in pgah_ghtk.FAILED or (s == 10 and (r['ship_reason_code'] or '') in pgah_ghtk.ACTION_REASONS):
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
    if r['status'] == 'paid':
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
        if r['status'] != 'paid' or r['fulfilment'] != 'new':
            return False, f'{code} không ở mục Cần gửi.'
        if not r['ship_state']:          # an unclear earlier attempt is only asked about again
            review = self.address_review(r)
            if review['locked']:
                return False, f'{code}: địa chỉ cần duyệt trước. ' + ' '.join(review['reasons'])
        weight = self.parcel_weight(r, weight)
        sent = pgah_ghtk.clean_order(r)
        partner = r['ship_partner_id'] or (code if not r['ship_attempt'] else f'{code}-{r["ship_attempt"] + 1}')
        with self.store.connect() as db:
            claimed = db.execute(
                "UPDATE orders SET ship_state='creating', ship_claimed_at=?, ship_partner_id=?, ship_weight=?,"
                " updated_at=? WHERE code=? AND ship_label IS NULL AND status='paid' AND fulfilment='new'"
                " AND (ship_state IS NULL OR ship_state='unknown' OR (ship_state='creating' AND ship_claimed_at<?))",
                (time.time(), partner, weight, now_iso(), code, time.time() - CLAIM_SECONDS)).rowcount
        if not claimed:
            return False, f'{code} đang được tạo vận đơn, chờ một chút rồi tải lại trang.'
        try:
            res = self.ghtk.create(partner, sent, weight, self.goods_value(r), self.cfg.product_name)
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
                return False, f'{code}: GHTK từ chối. {exc}'
        except Exception as exc:  # no clear answer: never assume it failed
            log.warning('GHTK create unclear for %s: %s', code, exc)
            with self.store.connect() as db:
                db.execute("UPDATE orders SET ship_state='unknown' WHERE code=? AND ship_label IS NULL", (code,))
                self.store.event(db, code, 'ghtk_unknown', str(exc))
            return False, f'{code}: GHTK chưa trả lời rõ, đơn nằm ở mục Cần xử lý để kiểm tra lại.'
        with self.store.connect() as db:
            self._set_label(db, code, label, status, fee, 'ghtk_created')
            fixed = {k: sent[k] for k in ('phone', 'address', 'ward', 'province') if sent[k] != (r[k] or '')}
            if fixed:
                self.store.event(db, code, 'address_fixed', fixed)
        self._mail_shipped(code)
        return True, f'{code}: đã tạo vận đơn {label}.'

    def _set_label(self, db, code, label, status, fee, kind):
        db.execute("UPDATE orders SET ship_label=?, ship_state='created', ship_fee=COALESCE(?,ship_fee),"
                   ' ship_created_at=?, updated_at=?, ship_status_at=NULL, ship_reason=NULL, ship_reason_code=NULL'
                   ' WHERE code=?', (label, fee, now_iso(), now_iso(), code))
        self.store.event(db, code, kind, {'label': label, 'status': status, 'fee': fee})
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
        elif status in pgah_ghtk.MOVING and f == 'new':
            db.execute("UPDATE orders SET fulfilment='shipped' WHERE code=?", (code,))
        elif status in pgah_ghtk.FAILED and f == 'done' and r['ship_status'] in pgah_ghtk.DELIVERED:
            # GHTK took back "delivered": reopen the order and hold the commission.
            db.execute("UPDATE orders SET fulfilment='shipped', done_at=NULL WHERE code=?", (code,))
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
                    self._set_label(db, r['code'], label, 1, None, 'ghtk_adopted')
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

    def ship_link(self, code, label, force=False):
        """Attach a shipment the owner created by hand on the GHTK website."""
        label = (label or '').strip()
        r = self.order_row(code)
        if r is None or not LABEL_RE.match(label):
            return False, 'Mã vận đơn chưa đúng.'
        if r['ship_label'] or r['status'] != 'paid' or r['fulfilment'] not in ('new', 'shipped'):
            return False, f'{code} không gắn thêm vận đơn được.'
        status, fee = 1, None
        if self.cfg.ghtk_ready:
            try:
                t = self.ghtk.track(label)
            except GhtkError as exc:
                return False, f'GHTK không thấy vận đơn này. {exc}'
            except GhtkUnknown:
                return False, 'GHTK chưa trả lời, thử lại sau.'
            # GHTK's API may report another phone than the one on the shipment, so the phone alone never refuses.
            partner = str(t.get('partner_id') or '').strip()
            if partner != code and not force:
                other = ORDER_CODE_RE.match(partner[:len(code)])
                if other or not (same_name(t.get('customer_fullname'), r['name']) or same_phone(t.get('customer_tel'), r['phone'])):
                    who = ', '.join(str(t[k]).strip()[:120] for k in ('partner_id', 'customer_fullname', 'address') if t.get(k))
                    return False, (f'Chưa gắn vì vận đơn không khớp đơn {code}. GHTK ghi: {who or "không có tên người nhận"}. '
                                   'Nếu đúng là đơn này, đánh dấu "Gắn dù GHTK ghi khác" rồi gắn lại.')
            label = str(t.get('label_id') or label)
            status, fee = pgah_ghtk.to_int(t.get('status'), 1), pgah_ghtk.to_int(t.get('ship_money'))
        with self.store.connect() as db:
            used = db.execute('SELECT code FROM orders WHERE ship_label=?', (label,)).fetchone()
            if used:
                return False, f'Vận đơn này đã gắn với đơn {used["code"]}.'
            self._set_label(db, code, label, status, fee, 'ghtk_linked')
        self._mail_shipped(code)
        return True, f'{code}: đã gắn vận đơn {label}.'

    def _release_label(self, db, code, kind):
        db.execute("UPDATE orders SET ship_label=NULL, ship_partner_id=NULL, ship_state=NULL, ship_status=NULL,"
                   " ship_status_at=NULL, ship_reason=NULL, ship_reason_code=NULL, ship_fee=NULL, ship_mailed=NULL,"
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
        new['phone'] = re.sub(r'[\s.\-()]', '', new['phone'])
        if len(new['name']) < 2 or not self.phone_ok(new['phone']) or len(new['address']) < 5 \
                or len(new['ward']) < 2 or len(new['province']) < 2:
            return False, 'Tên, số điện thoại hoặc địa chỉ chưa đủ.'
        with self.store.connect() as db:
            before = {k: r[k] for k in new}
            db.execute('UPDATE orders SET name=?, phone=?, address=?, ward=?, province=?, updated_at=? WHERE code=?',
                       (new['name'], new['phone'], new['address'], new['ward'], new['province'], now_iso(), code))
            self.store.event(db, code, 'address_edited', before)
        self.telegram_wake.set()
        return True, f'{code}: đã lưu thông tin người nhận.'

    def _mail_shipped(self, code):
        """Tell the buyer the tracking code, once per shipment."""
        with self.store.connect() as db:
            r = db.execute('SELECT * FROM orders WHERE code=?', (code,)).fetchone()
            if not r['email'] or not r['ship_label'] or r['ship_mailed'] == r['ship_label'] or not self.mail_ready:
                return
            db.execute('UPDATE orders SET ship_mailed=ship_label WHERE code=?', (code,))

        def send():
            try:
                self.deliver_message(*pgah_email.shipped_email(r, self.cfg), to=r['email'])
            except Exception:
                log.exception('shipping email failed for %s', code)
                with self.store.connect() as db:
                    db.execute('UPDATE orders SET ship_mailed=NULL WHERE code=? AND ship_label=?', (code, r['ship_label']))
                    self.store.event(db, code, 'ship_mail_failed')
        threading.Thread(target=send, daemon=True).start()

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
                    'approve': lambda: self.address_approve(code, form.get('mark'), form.get('choice'))}
        if action not in handlers:
            return 'Thao tác không hợp lệ.', 'ship', ''
        _, message = handlers[action]()
        r = self.order_row(code)
        return message, bucket(r) if r else 'ship', code if r else ''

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
        if r is None or not r['ship_label'] or not self.cfg.ghtk_ready:
            return None, 'Đơn này chưa in nhãn được.'
        try:
            return self.ghtk.label_pdf(r['ship_label']), ''
        except GhtkError as exc:
            return None, str(exc)
        except GhtkUnknown:
            return None, 'GHTK chưa trả lời, thử lại sau.'

    # ------------------------------------------------------------ pages
    def _shell(self, title, main, orders_waiting, active='orders'):
        with self.store.connect() as db:
            kol = db.execute("SELECT COUNT(*) FROM kols WHERE status='pending'").fetchone()[0]
        badge = lambda n: f'<b>{n}</b>' if n else ''
        on = lambda name: ' class="on"' if name == active else ''
        return ('<!doctype html><html lang="vi"><head><meta charset="utf-8"><meta name="robots" content="noindex">'
                '<meta name="viewport" content="width=device-width,initial-scale=1">'
                f'<title>{html.escape(title)}</title><style>{CSS}</style></head><body><div class="app"><nav>'
                '<div class="brand">PG Auto <span>Health</span></div>'
                f'<a{on("orders")} href="{ADMIN}">Đơn hàng{badge(orders_waiting)}</a>'
                f'<a{on("kol")} href="{ADMIN}/kol">KOL và hoa hồng{badge(kol)}</a>'
                f'<a{on("sales")} href="{ADMIN}/sales">Doanh thu</a>'
                f'<a href="{PREFIX.replace("shop", "zalo")}/admin">Bot Zalo</a><span class="group">Cài đặt</span>'
                f'<a{on("bank")} href="{ADMIN}/bank">Nhận tiền</a>'
                f'<a{on("telegram")} href="{ADMIN}/telegram">Telegram</a></nav>'
                f'<main>{main}</main></div><script>{JS}</script></body></html>')

    def admin_orders_page(self, query):
        with self.store.connect() as db:
            rows = db.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 5000').fetchall()
        groups = {}
        for r in rows:
            groups.setdefault(bucket(r), []).append(r)
        count = lambda k: len(groups.get(k, ()))
        known = [k for k, _ in TABS + MORE_TABS]
        q = (query.get('q') or '').strip()[:80]
        tab = query.get('tab') if query.get('tab') in known else 'ship'
        if q:
            needle, digits = q.lower(), PHONE_DIGITS.sub('', q)
            shown = [r for r in rows if needle in f'{r["code"]} {r["name"]} {r["ship_label"] or ""}'.lower()
                     or (len(digits) >= 4 and digits in r['phone'])]
        else:
            shown = groups.get(tab, [])
        shown = shown[:200]
        opened = self.order_row(query.get('open', ''))
        need = count('ship')
        e = html.escape
        head = f'Có {need} đơn cần gửi' if need else 'Không còn đơn nào cần gửi'
        out = [f'<header><div><h1>{head}</h1><p>{self._subtitle()}</p></div>'
               f'<form class="find" method="get" action="{ADMIN}"><label for="q">Tìm đơn</label><input id="q" name="q" '
               f'type="search" value="{e(q)}" placeholder="Tên, số điện thoại, mã đơn"></form></header>']
        out.append('<div class="tabs">' + ''.join(
            f'<a class="{"on" if k == tab and not q else ""}{" warn" if k == "trouble" and count(k) else ""}" '
            f'href="{ADMIN}?tab={k}"><b>{count(k)}</b>{label}</a>' for k, label in TABS) + '</div>')
        if query.get('msg'):
            out.append(f'<div class="msg" role="status">{e(query["msg"][:900])}</div>')
        if not self.cfg.ghtk_ready:
            out.append('<div class="msg note">Chưa nối GHTK, nên nút Tạo vận đơn chưa hiện. '
                       'Vẫn đổi trạng thái đơn bằng tay được.</div>')
        bulk = tab == 'ship' and not q and self.cfg.ghtk_ready
        table = self._table(shown, tab, q, opened, bulk)
        if bulk and shown:
            table = (f'<form method="get" action="{ADMIN}/ship" id="bulk">{table}<div class="bulk"><span id="picked">'
                     'Chọn nhiều đơn để gửi cùng lúc</span><button>Xem phí các đơn đã chọn</button></div></form>')
        out.append(f'<div class="split"><section class="list">{table}</section>'
                   + (self._panel(opened, query.get('weight')) if opened is not None else '') + '</div>')
        out.append('<p class="more">Xem thêm: ' + ' '.join(
            f'<a href="{ADMIN}?tab={k}"{" aria-current=page" if k == tab and not q else ""}>{label} ({count(k)})</a>'
            for k, label in MORE_TABS) + '</p>')
        out.append(self._connection())
        return self._shell('Đơn hàng PG Auto Health', ''.join(out), need + count('trouble'))

    def _subtitle(self):
        if self.cfg.ghtk_ready:
            return 'Đơn đã nhận tiền tự vào mục Cần gửi. Trạng thái giao lấy từ GHTK.'
        return 'Đơn đã nhận tiền tự vào mục Cần gửi.'

    def _connection(self):
        c = self.cfg
        if not c.ghtk_ready or len(c.ghtk_webhook_secret) < 16:
            return ''
        url = f'{c.public_base}{PREFIX}/ghtk/webhook?hash={c.ghtk_webhook_secret}'
        return ('<details class="conn"><summary>Kết nối GHTK</summary><p>Địa chỉ nhận trạng thái (webhook) để khai báo '
                'trên GHTK. Giữ riêng địa chỉ này.</p><input readonly aria-label="Địa chỉ webhook" '
                f'value="{html.escape(url)}"><p>Ngoài webhook, trang này còn tự hỏi GHTK mỗi {c.ghtk_poll_minutes} phút.</p></details>')

    def _next_step(self, r):
        """(button html, note) for the list."""
        e = html.escape
        b, code = bucket(r), e(r['code'])
        go = lambda text, cls='': f'<a class="btn {cls}" href="{ADMIN}?tab={b}&amp;open={code}">{text}</a>'
        if b == 'ship' and self.address_review(r)['locked']:
            return go('Duyệt địa chỉ', 'soft'), 'Địa chỉ cần duyệt trước'
        if b == 'ship':
            return go('Tạo vận đơn' if self.cfg.ghtk_ready else 'Xem đơn'), ''
        if b == 'label' and not r['ship_label']:
            return '', 'Đang tạo vận đơn'
        if b == 'label':
            pdf = f'<a class="btn soft" target="_blank" href="{ADMIN}/label/{code}">In nhãn</a>' if self.cfg.ghtk_ready else ''
            return pdf, e(self._ship_text(r))
        if b == 'moving':
            return '', e(self._ship_text(r) if r['ship_label'] else 'Đổi trạng thái bằng tay')
        if b == 'trouble':
            return go('Xử lý', 'soft'), e(self._ship_text(r))
        if b == 'unpaid':
            return '', 'Tự chuyển khi tiền vào'
        if b == 'dropped':
            return '', e(PAY_VI.get(r['status'], r['status']))
        return '', e(FULFILMENT_VI[r['fulfilment']])

    def _ship_text(self, r):
        if uncertain(r):
            return 'Chưa rõ GHTK đã nhận đơn chưa'
        text = pgah_ghtk.STATUS.get(r['ship_status'], 'Đã có vận đơn')
        return f'{text}: {r["ship_reason"]}' if r['ship_reason'] else text

    def _table(self, rows, tab, q, opened, bulk):
        e = html.escape
        if not rows:
            return '<p class="empty">' + ('Không tìm thấy đơn nào.' if q else 'Không có đơn nào ở mục này.') + '</p>'
        body = []
        for r in rows:
            button, note = self._next_step(r)
            code = e(r['code'])
            area = ', '.join(x for x in (r['ward'], r['province']) if x)
            href = f'{ADMIN}?' + e(urlencode({'q': q, 'open': r['code']} if q else {'tab': tab, 'open': r['code']}))
            pay = {'bank': 'chuyển khoản', 'momo': 'MoMo'}.get(r['method'], r['method'])
            paid = f'Đã trả, {pay}' if r['status'] == 'paid' else PAY_VI.get(r['status'], r['status'])
            pick = (f'<td class="pick"><input type="checkbox" name="code" value="{code}" aria-label="Chọn đơn {code}"></td>'
                    if bulk else '')
            on = ' class="on"' if opened is not None and opened['code'] == r['code'] else ''
            body.append(
                f'<tr{on}>{pick}<td><a href="{href}">{code}</a><small>{e(when(r["created_at"]))}, {r["qty"]}&nbsp;bộ</small></td>'
                f'<td><b>{e(r["name"])}</b><small>{e(area)}</small></td>'
                f'<td>{money(r["amount"])}<small class="{"ok" if r["status"] == "paid" else "bad"}">{e(paid)}</small></td>'
                f'<td>{button}{f"<small>{note}</small>" if note else ""}</td></tr>')
        return ('<table><thead><tr>' + ('<th>Chọn</th>' if bulk else '')
                + '<th>Đơn</th><th>Người nhận</th><th>Thanh toán</th><th>Việc tiếp theo</th></tr></thead><tbody>'
                + ''.join(body) + '</tbody></table>')

    def _post(self, action, code, button, cls='soft', inner='', confirm=''):
        ask = f' data-confirm="{html.escape(confirm)}"' if confirm else ''
        return (f'<form method="post" action="{ADMIN}/ship/{action}"{ask}><input type="hidden" name="code" '
                f'value="{html.escape(code)}">{inner}<button class="{cls}">{button}</button></form>')

    def _panel(self, r, weight_arg=None):
        e = html.escape
        code, b = r['code'], bucket(r)
        addr = pgah_email.address(r)
        out = [f'<aside><div class="top"><h2>{e(code)}</h2><a href="{ADMIN}?tab={b}">Đóng</a></div>'
               f'<p><b>{e(r["name"])}</b>, <a href="tel:{e(r["phone"])}">{e(r["phone"])}</a><br>{e(addr)}'
               + (f'<br><small>{e(r["email"])}</small>' if r['email'] else '')
               + (f'<br><small>Khách ghi chú: {e(r["note"])}</small>' if r['note'] else '') + '</p>']
        ready = self.cfg.ghtk_ready
        if b == 'ship' and ready:
            weight = self.parcel_weight(r, weight_arg)
            fee, why, fixed = self.quote_fee(r, weight)
            fee_text = f'{money(fee)}, shop trả' if fee is not None else f'<span class="bad">{e(why)}</span>'
            out.append(
                f'<dl><dt>Hàng</dt><dd>{r["qty"]} bộ ELM327</dd><dt>Thu hộ</dt><dd>0đ, khách đã trả</dd>'
                f'<dt>Phí GHTK</dt><dd>{fee_text}</dd>'
                + (f'<dt>Gửi GHTK</dt><dd>{e(fixed)}<small>Đã tự sửa cho đúng cách ghi của GHTK</small></dd>' if fixed else '')
                + f'<dt>Lấy tại</dt><dd>{e(self.cfg.ghtk_pick_address)}, {e(self.cfg.ghtk_pick_ward)}</dd>'
                '<dt>Xem hàng</dt><dd>Khách được mở xem</dd></dl>'
                f'<form class="weigh" method="get" action="{ADMIN}"><input type="hidden" name="tab" value="ship">'
                f'<input type="hidden" name="open" value="{e(code)}"><label for="w">Cân nặng cả hộp (gram)</label>'
                f'<input id="w" name="weight" type="number" min="1" max="20000" value="{weight}"><button class="soft">Tính lại phí</button></form>')
            review = self.address_review(r)
            if review['locked']:
                out.append(self.review_box(r, review))
            elif fee is not None:
                out.append(self._post('create', code, 'Xác nhận tạo vận đơn', 'main',
                                      f'<input type="hidden" name="weight_{e(code)}" value="{weight}">'))
                out.append('<small>Phí do GHTK báo, đã gồm phụ phí xăng dầu. Bấm xác nhận là đăng đơn thật trên GHTK'
                           + (' và gửi email mã vận đơn cho khách.' if r['email'] else '.') + '</small>')
        if r['ship_label']:
            lab = quote(r['ship_label'], safe='')
            out.append(f'<dl><dt>Vận đơn</dt><dd><a target="_blank" rel="noopener" href="{pgah_email.TRACK_URL}{lab}">{e(r["ship_label"])}</a></dd>'
                       f'<dt>Trạng thái</dt><dd>{e(self._ship_text(r))}</dd>'
                       + (f'<dt>Cập nhật</dt><dd>{e(when(r["ship_status_at"]))}</dd>' if r['ship_status_at'] else '')
                       + (f'<dt>Phí GHTK</dt><dd>{money(r["ship_fee"])}</dd>' if r['ship_fee'] else '') + '</dl>')
            if ready:
                acts = []
                if b == 'label':
                    acts.append(f'<a class="btn" target="_blank" href="{ADMIN}/label/{e(code)}">In nhãn</a>')
                if b in ('label', 'moving', 'trouble'):
                    acts.append(self._post('refresh', code, 'Cập nhật trạng thái'))
                if b == 'label':
                    acts.append(self._post('cancel', code, 'Hủy vận đơn', confirm=f'Hủy vận đơn của {code} trên GHTK?'))
                out.append('<div class="acts">' + ''.join(acts) + '</div>')
        if b == 'trouble':
            if uncertain(r):
                out.append('<p>GHTK không trả lời lúc tạo vận đơn. Bấm nút dưới để hỏi lại: nếu GHTK đã có đơn thì lấy '
                           'mã vận đơn về, nếu chưa có thì đăng đơn. Không bị trùng đơn.</p>'
                           + (self._post('create', code, 'Kiểm tra lại với GHTK', 'main') if ready else ''))
            else:
                out.append(f'<p><a class="btn" href="tel:{e(r["phone"])}">Gọi khách {e(r["phone"])}</a></p>')
                if r['ship_status'] in (-1, 7, 11, 13, 21):
                    out.append(self._post('again', code, 'Gửi lại, tạo vận đơn mới',
                                          confirm=f'Đưa {code} về mục Cần gửi?'))
        out.append('<h3>Hành trình đơn</h3>' + self._journey(r))
        if b == 'ship':
            fields = ''.join(f'<label for="a-{k}">{t}</label><input id="a-{k}" name="{k}" value="{e(r[k] or "")}">'
                             for k, t in (('name', 'Người nhận'), ('phone', 'Số điện thoại'), ('address', 'Số nhà, đường'),
                                          ('ward', 'Phường/Xã'), ('province', 'Tỉnh/Thành phố')))
            out.append('<details><summary>Sửa người nhận</summary>' + self._post('address', code, 'Lưu', inner=fields) + '</details>')
        if not r['ship_label'] and not r['ship_state'] and b in ('ship', 'moving') and r['status'] == 'paid':
            out.append('<details><summary>Đã tạo vận đơn trên GHTK rồi</summary>'
                       + self._post('link', code, 'Gắn vận đơn', inner='<label for="lb">Mã vận đơn GHTK</label><input id="lb" name="label" required>'
                                    '<label><input type="checkbox" name="force" value="1"> Gắn dù GHTK ghi khác tên hoặc số điện thoại</label>')
                       + ('<small>Khách sẽ nhận email có mã này.</small>' if r['email'] else '') + '</details>')
        options = ''.join(f'<option value="{k}"{" selected" if r["fulfilment"] == k else ""}>{t}</option>'
                          for k, t in FULFILMENT_VI.items())
        out.append(f'<details><summary>Đổi trạng thái bằng tay</summary><form method="post" action="{ADMIN}/orders/{e(code)}">'
                   f'<label for="ff">Trạng thái</label><select id="ff" name="fulfilment">{options}</select><button class="soft">Lưu</button></form></details>')
        out.append(self._money(r) + '</aside>')
        return ''.join(out)

    def _money(self, r):
        e = html.escape
        lines = [('Tiền hàng', money(r['qty'] * r['unit_price']))]
        if r['discount_amount']:
            lines.append((f'Giảm mã {e(r["kol_code"] or "")}', '-' + money(r['discount_amount'])))
        lines += [(('Đã gồm VAT' if r['vat_included'] else 'VAT'), money(r['vat_amount'])),
                  ('Phí giao thu khách', money(r['shipping_fee'])), ('Tổng', money(r['amount'])),
                  ('Mã giao dịch', e(r['momo_trans_id'] or 'chưa có'))]
        return '<details><summary>Chi tiết thanh toán</summary><dl>' + ''.join(
            f'<dt>{k}</dt><dd>{v}</dd>' for k, v in lines) + '</dl></details>'

    def _journey(self, r):
        e = html.escape
        done, picked = r['fulfilment'] == 'done', r['ship_status'] in (3, 4, 5, 6, 9, 10, 11, 13, 20, 21)
        steps = [('Khách đặt hàng', when(r['created_at']), True),
                 ('Đã nhận tiền', when(r['paid_at']) if r['paid_at'] else '', r['status'] == 'paid'),
                 ('Tạo vận đơn', when(r['ship_created_at']) if r['ship_label'] else '', bool(r['ship_label'])),
                 ('GHTK đã lấy hàng', '', picked),
                 ('Giao thành công', when(r['done_at']) if done else '', done)]
        return '<ol class="steps">' + ''.join(
            f'<li class="{"ok" if ok else ""}">{t}{f"<small>{e(note)}</small>" if note else ""}</li>'
            for t, note, ok in steps) + '</ol>'

    def admin_ship_review(self, codes):
        """Fees of several orders before the owner confirms them together."""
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
                fee, why = None, 'địa chỉ cần duyệt trước.'
            if fee is not None:
                total, good = total + fee, good + 1
                last = (f'{money(fee)}<input type="hidden" name="code" value="{code}">'
                        f'<input type="hidden" name="weight_{code}" value="{self.parcel_weight(r)}">')
            else:
                last = f'<small class="bad">Bỏ qua: {e(why)}</small>'
            body.append(f'<tr><td><a href="{ADMIN}?tab=ship&amp;open={code}">{code}</a><small>{r["qty"]} bộ, {self.parcel_weight(r)} g</small></td>'
                        f'<td><b>{e(r["name"])}</b><small>{e(pgah_email.address(r))}</small>'
                        + (f'<small class="ok">Gửi GHTK: {e(fixed)}</small>' if fixed else '') + f'</td><td>{last}</td></tr>')
        confirm = (f'<div class="bulk"><span>Tổng phí ước tính {money(total)}, shop trả</span>'
                   f'<button>Xác nhận tạo {good} vận đơn</button></div>') if good else ''
        main = (f'<header><div><h1>Xem lại {len(rows)} đơn trước khi gửi</h1><p>Bấm xác nhận là đăng đơn thật trên GHTK. '
                'Phí do GHTK báo, đã gồm phụ phí xăng dầu.</p></div></header>'
                f'<form method="post" action="{ADMIN}/ship/create"><section class="list"><table><thead><tr><th>Đơn</th>'
                f'<th>Người nhận</th><th>Phí GHTK</th></tr></thead><tbody>{"".join(body)}</tbody></table>{confirm}</section></form>'
                f'<p class="more"><a href="{ADMIN}?tab=ship">Quay lại</a></p>')
        return self._shell('Gửi nhiều đơn', main, 0)


CSS = """
*{box-sizing:border-box;min-width:0}body{margin:0;background:#f3f5f6;color:#0d1b24;font:15px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
a{color:#0b6b50;text-underline-offset:3px}small{display:block;font-size:13px;color:#52616b}.ok{color:#0b6b50}.bad{color:#a3370b}
h1{margin:0;font-size:28px;line-height:1.2;letter-spacing:-.02em}h2{margin:0;font-size:19px}h3{margin:0;font-size:15px}p{margin:0}
.app{display:flex;min-height:100vh}nav{flex:0 0 212px;background:#07131d;padding:22px 14px;display:flex;flex-direction:column;gap:4px}
.brand{color:#fff;font-weight:700;font-size:18px;padding:0 10px 14px}.brand span{color:#35e0b0}
nav a{display:flex;justify-content:space-between;align-items:center;gap:8px;min-height:44px;padding:0 12px;border-radius:10px;color:#dbe6ec;text-decoration:none;font-weight:500}
.m{display:none}.group{padding:16px 12px 2px;font-size:13px;color:#93a7b3}nav a.on{background:#35e0b0;color:#04221a}main{flex:1;padding:26px clamp(16px,3vw,36px) 40px;display:flex;flex-direction:column;gap:18px}
header{display:flex;flex-wrap:wrap;gap:14px;justify-content:space-between;align-items:end}header p{margin-top:4px;color:#52616b}
label{font-size:13px;color:#52616b}.find{flex:0 1 270px;display:grid;gap:4px}
input,select,button{font:inherit}input:not([type=checkbox]):not([type=hidden]),select{width:100%;height:44px;border:1px solid #8b9aa3;border-radius:10px;padding:0 12px;font-size:16px;background:#fff;color:#0d1b24}
input[type=checkbox]{width:22px;height:22px;accent-color:#0b6b50}
:focus-visible{outline:3px solid #1c9bd8;outline-offset:2px}
button,.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 16px;border:0;border-radius:10px;background:#0b6b50;color:#fff;font-weight:600;text-decoration:none;cursor:pointer;white-space:nowrap}
.soft{background:#e3eaed;color:#0d1b24}.main{width:100%;min-height:48px}button:disabled{opacity:.6;cursor:default}
.tabs{display:grid;grid-template-columns:repeat(auto-fit,minmax(138px,1fr));gap:8px}
.tabs a{background:#fff;border:1px solid #dfe5e8;border-radius:12px;padding:12px 14px;color:#0d1b24;text-decoration:none;font-size:14px}
.tabs b{display:block;font-size:26px;line-height:1.15}.tabs a.warn{color:#a3370b}.tabs a.on{background:#0b6b50;border-color:#0b6b50;color:#fff}
.msg{background:#dcf8ee;color:#084c39;border-radius:12px;padding:12px 16px;font-weight:500}.msg.note{background:#fff1d6;color:#5c3b00}
.split{display:flex;flex-wrap:wrap;gap:18px;align-items:flex-start}.split .list{flex:999 1 500px}
.list,aside{background:#fff;border:1px solid #dfe5e8;border-radius:14px}.list{overflow-x:auto}
table{width:100%;border-collapse:collapse}th{text-align:left;font-size:13px;font-weight:500;color:#52616b}th,td{padding:12px;border-bottom:1px solid #e9edef;vertical-align:middle}
tbody tr:last-child td{border-bottom:0}tr.on td{background:#eefaf6}td b{font-weight:600}td>a:not(.btn){font-weight:600}.pick{width:52px}.empty{padding:32px 18px;color:#52616b}
.bulk{display:flex;flex-wrap:wrap;gap:10px;justify-content:space-between;align-items:center;background:#07131d;color:#fff;padding:12px 16px}.bulk button{background:#35e0b0;color:#04221a}
aside{flex:1 1 300px;padding:18px;display:flex;flex-direction:column;gap:14px}.top{display:flex;justify-content:space-between;align-items:center}
dl{margin:0;background:#f3f5f6;border-radius:12px;padding:14px;display:grid;grid-template-columns:auto 1fr;gap:6px 16px;font-size:14px}dt{color:#52616b}dd{margin:0;overflow-wrap:anywhere}
.acts{display:flex;flex-wrap:wrap;gap:8px}.weigh{display:grid;grid-template-columns:1fr auto;gap:4px 8px}.weigh label{grid-column:1/-1}
details form{display:grid;gap:6px;padding-top:8px}summary{cursor:pointer;min-height:32px;color:#0b6b50;font-weight:500}details dl{margin-top:8px}
.steps{list-style:none;margin:0;padding:0;display:grid;gap:10px}.steps li{position:relative;padding-left:24px;color:#5f6f79}.steps li.ok{color:#0d1b24}
.steps li:before{content:"";position:absolute;left:0;top:5px;width:12px;height:12px;border-radius:50%;border:2px solid #94a3ab}.steps li.ok:before{background:#0b6b50;border-color:#0b6b50}
.narrow{max-width:640px;display:grid;gap:18px}.card{background:#fff;border:1px solid #dfe5e8;border-radius:14px;padding:18px;display:grid;gap:12px}.card form{display:grid;gap:6px}
.card .soft{justify-self:start}.card .main{margin-top:8px}.qr{display:flex;flex-wrap:wrap;gap:16px;align-items:center}.qr dl{flex:1 1 240px}.qr img{border:1px solid #dfe5e8;border-radius:12px;object-fit:contain;background:#fff}
.check{display:flex;gap:10px;align-items:center;min-height:44px;font-size:15px;color:#0d1b24}.log{list-style:none;margin:0;padding:0;display:grid;gap:12px}
.card p{margin:0}.card code{overflow-wrap:anywhere;background:#eef2f4;border-radius:6px;padding:2px 6px}
.wide{max-width:860px}.links{display:grid;gap:6px;padding:8px 0}aside form{display:grid;gap:6px}aside form .soft{justify-self:start}aside .log{padding-top:8px}
.filter{display:flex;flex-wrap:wrap;gap:12px;justify-content:space-between;align-items:end}.filter form{display:grid;grid-template-columns:1fr 1fr auto;gap:4px 8px}
.sum td:last-child{text-align:right;font-size:17px;font-variant-numeric:tabular-nums;white-space:nowrap}.sum td{padding:12px 10px}
.bars{display:grid;gap:8px}.bars div{display:grid;grid-template-columns:62px 1fr 56px;gap:12px;align-items:center}.bars i{background:#f3f5f6;border-radius:6px;height:22px;overflow:hidden}.bars b{display:block;height:100%;background:#0b6b50}.bars span:last-child{text-align:right;font-weight:600}.bars span:first-child{color:#52616b}
.more a{display:inline-block;padding:8px 10px 8px 0}.more a[aria-current]{font-weight:700}.conn p{margin:6px 0;color:#52616b}
@media(max-width:760px){.app{display:block}nav{flex-direction:row;flex-wrap:wrap;padding:12px}.group{display:none}.m{display:block}.brand{width:100%;padding-bottom:6px}aside{order:-1}
.list table,.list tbody{display:block}.list thead{display:none}.list tr{display:grid;gap:8px;padding:14px;border-bottom:1px solid #dfe5e8}.list td{border:0;padding:0;width:auto}tr.on{background:#eefaf6}}
"""

JS = """
{const b=document.getElementById('bulk');if(b){const p=document.getElementById('picked'),t=p.textContent;b.addEventListener('change',()=>{
const n=b.querySelectorAll('input[name=code]:checked').length;p.textContent=n?'Đã chọn '+n+' đơn':t})
b.addEventListener('submit',e=>{if(!b.querySelector('input[name=code]:checked')){e.preventDefault();p.textContent='Tích chọn ít nhất một đơn'}})}
document.querySelectorAll('form[method=post]').forEach(f=>f.addEventListener('submit',e=>{
if(f.dataset.confirm&&!confirm(f.dataset.confirm)){e.preventDefault();return}
f.querySelectorAll('button').forEach(x=>x.disabled=true)}))
addEventListener('pageshow',()=>document.querySelectorAll('button').forEach(x=>x.disabled=false))}
"""
