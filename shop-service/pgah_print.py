"""Labels for the label printer at the shop, which is connected to the owner's Mac.

The Mac asks /api/shop/print/next every few seconds (in-nhan/pgah-in-nhan.py) and answers with
/api/shop/print/done; the server never reaches into the shop's network. The Mac makes its own secret
and shows only its SHA-256, which the owner allows once in the admin. A label is handed out once: when
the Mac does not report back, the owner decides whether to print again, so no parcel gets two labels.
"""
import hashlib
import html
import logging
import re
import secrets
import time
from datetime import datetime

from pgah_admin import ADMIN, VN, now_iso, when
from pgah_icons import icon
from pgah_telegram import TelegramError, call

log = logging.getLogger('pgah-shop.print')
PRINTER = ADMIN + '/printer'
PAIR_RE = re.compile(r'^[0-9a-f]{64}$')
TEST = 'test'
REPORT_SECONDS = 300               # the Mac has this long to say how it went
WARN_SECONDS = 180                 # a label waits this long before the owner hears of it
ONLINE_SECONDS = 60


def test_label():
    """A 75 x 100 mm page with a frame, lines and text, as a PDF."""
    w, h = 213, 283
    text = lambda size, y, words: f'BT /F1 {size} Tf 18 {y} Td ({words}) Tj ET'
    bars = ' '.join(f'{18 + i * 3} 80 {1 + i % 2} 60 re f' for i in range(60))
    body = '\n'.join(['1.5 w 6 6 201 271 re S', text(18, 246, 'PG AUTO HEALTH'), text(13, 222, 'Nhan in thu'),
                      text(10, 198, 'Kho 75 x 100 mm'), text(10, 182, f'{datetime.now(VN):%d/%m/%Y %H:%M}'), bars, text(8, 30, 'Thay du 4 canh khung la dat.')]).encode()
    parts = [b'<</Type/Catalog/Pages 2 0 R>>', b'<</Type/Pages/Kids[3 0 R]/Count 1>>',
             f'<</Type/Page/Parent 2 0 R/MediaBox[0 0 {w} {h}]/Contents 4 0 R/Resources<</Font<</F1 5 0 R>>>>>>'.encode(),
             b'<</Length %d>>stream\n%s\nendstream' % (len(body), body), b'<</Type/Font/Subtype/Type1/BaseFont/Helvetica-Bold>>']
    out, at = b'%PDF-1.4\n', []
    for i, part in enumerate(parts, 1):
        at.append(len(out))
        out += b'%d 0 obj%s\nendobj\n' % (i, part)
    table = b''.join(b'%010d 00000 n \n' % n for n in at)
    return out + b'xref\n0 6\n0000000000 65535 f \n' + table + b'trailer<</Size 6/Root 1 0 R>>\nstartxref\n%d\n%%%%EOF\n' % len(out)


class PrintMixin:
    """Needs cfg, store, ship_wake, printer_seen and the TikTok shipping mixin from App."""

    def printer(self):
        with self.store.connect() as db:
            return self._setting(db, 'printer')

    def printer_ok(self, header):
        """Is this the Mac the owner allowed?"""
        p, (kind, _, token) = self.printer(), (header or '').partition(' ')
        return bool(p and kind == 'Bearer' and hashlib.sha256(token.strip().encode()).hexdigest() == p['hash'])

    def printer_online(self):
        return time.time() - self.printer_seen < ONLINE_SECONDS

    def print_next(self):
        """(job, pdf) or None."""
        self.printer_seen = time.time()
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            if self._setting(db, 'print_test') == 'wait':
                self._keep(db, 'print_test', 'sent')
                return TEST, test_label()
            # A parcel that has left, or an order that was cancelled, needs no label.
            for r in db.execute("SELECT s.ref FROM tiktok_ship s JOIN orders o ON o.channel_ref=s.ref WHERE s.print='wait' AND o.fulfilment='new' ORDER BY s.print_at").fetchall():
                pdf, _ = self.tiktok_label(r['ref'])
                if pdf:
                    db.execute("UPDATE tiktok_ship SET print='sent', print_at=?, print_note=NULL WHERE ref=?", (time.time(), r['ref']))
                    return r['ref'], pdf
        return None

    def print_done(self, data):
        job, ok, note = str(data.get('job') or ''), data.get('ok') is True, ' '.join(str(data.get('error') or '').split())[:200]
        with self.store.connect() as db:
            if job == TEST:
                self._keep(db, 'print_test', 'done' if ok else 'Chưa in được. ' + note)
                return
            db.execute("UPDATE tiktok_ship SET print=?, print_at=?, print_note=?, say=CASE WHEN ? THEN say ELSE 'print' END, say_tries=0, say_at=0"
                       " WHERE ref=? AND print IN ('sent','fail')", ('done' if ok else 'fail', time.time(), None if ok else note or 'Máy in báo lỗi.', ok, job))
        self.ship_wake.set()

    def print_again(self, ref):
        """(ok, message)"""
        if self.printer() is None:
            return False, 'Chưa nối máy in nhãn.'
        if not self.has_label(ref):
            return False, 'Chưa có nhãn của đơn này.'
        with self.store.connect() as db:
            if not db.execute("SELECT 1 FROM orders WHERE channel_ref=? AND fulfilment='new'", (ref,)).fetchone():
                return False, 'Đơn này đã giao cho hãng hoặc đã hủy, không cần in nhãn.'
            done = db.execute("UPDATE tiktok_ship SET print='wait', print_at=?, print_note=NULL, print_warned=0 WHERE ref=? AND print IS NOT 'wait'"
                              " AND NOT (print IS 'sent' AND print_at>?)", (time.time(), ref, time.time() - REPORT_SECONDS)).rowcount
        return (True, 'Đã gửi nhãn tới máy in.') if done else (False, 'Nhãn này đang được in.')

    def print_watch(self):
        """Tell the owner about labels that do not come out."""
        now = time.time()
        with self.store.connect() as db:
            db.execute("UPDATE tiktok_ship SET print='fail', print_note=?, say='print', say_tries=0, say_at=0 WHERE print='sent' AND print_at<?",
                       ('Máy Mac đã nhận nhãn nhưng không báo kết quả. Xem nhãn đã ra giấy chưa rồi hãy in lại.', now - REPORT_SECONDS))
            db.execute("UPDATE tiktok_ship SET print_warned=1, print_note=?, say='print', say_tries=0, say_at=0 WHERE print='wait' AND print_warned=0 AND print_at<?"
                       " AND ref IN (SELECT channel_ref FROM orders WHERE fulfilment='new')",
                       ('Máy Mac chưa lấy nhãn. Bật máy Mac và máy in, nhãn sẽ tự in.', now - WARN_SECONDS))

    # ------------------------------------------------------------ trial order
    def trial_send(self):
        """A made-up order in Telegram: its approval prints the test label. No TikTok, no order, no stock."""
        c, mark = self.cfg, secrets.token_hex(4)
        if self.printer() is None:
            return 'Chưa nối máy in nhãn.'
        if not c.tg_ready:
            return 'Chưa nối Telegram.'
        with self.store.connect() as db:
            self._keep(db, 'print_trial', mark)
        try:
            call(c.tg_endpoint, c.tg_token, 'sendMessage', {
                'chat_id': c.tg_chat, 'text': 'ĐƠN THỬ, không phải đơn thật\n1 bộ, 349.000đ, TikTok thu hộ khi giao\nBấm Duyệt thì máy in ra một nhãn thử. Không đặt hãng, không ghi đơn.',
                'reply_markup': {'inline_keyboard': [[{'text': 'Duyệt, in nhãn', 'callback_data': f't:thu:{mark}'}]]}})
        except TelegramError as exc:
            log.warning('trial order message failed: %s', exc)
            return 'Chưa gửi được tin Telegram. Thử lại sau ít phút.'
        return 'Đã gửi đơn thử. Mở Telegram và bấm Duyệt.'

    def trial_tap(self, mark):
        """Returns (ok, text, link), once per message."""
        with self.store.connect() as db:
            db.execute('BEGIN IMMEDIATE')
            ok = self._setting(db, 'print_trial') == mark and self._setting(db, 'printer') is not None
            if ok:
                self._keep(db, 'print_trial', '')
                self._keep(db, 'print_test', 'wait')
        text = 'Đơn thử này đã duyệt rồi hoặc đã hết hiệu lực.' if not ok else (
            'Đã duyệt đơn thử. Nhãn đang được gửi tới máy in.' if self.printer_online() else 'Đã duyệt đơn thử. Chưa thấy máy Mac, nhãn sẽ in khi máy bật.')
        return ok, text, {'text': 'Xem máy in nhãn', 'url': f'{self.cfg.public_base}{PRINTER}'}

    # ------------------------------------------------------------ admin
    def label_box(self, r):
        """Label part of the order panel."""
        ref, e = r['channel_ref'], html.escape
        if r['fulfilment'] != 'new':
            return ''
        s, has, printer = self.ship_row(ref), self.has_label(ref), self.printer()
        if not has:
            wait = s and s['state'] == 'booked'
            return ('<p><small>Đang lấy nhãn từ TikTok.</small></p>' if wait else self.tiktok_form('label', ref, f'{icon("print")}Lấy nhãn từ TikTok', 'soft') if self.tiktok.ready else '')
        text = {'wait': 'Nhãn đang chờ máy in.', 'sent': 'Nhãn đang in.', 'done': f'Đã in nhãn lúc {when(datetime.fromtimestamp(s["print_at"], VN).isoformat())}.' if s and s['print_at'] else '',
                'fail': f'Chưa in được. {s["print_note"] or ""}' if s else ''}.get(s['print'] if s else None, '')
        return (f'<div class="acts"><a class="btn soft" target="_blank" rel="noopener" href="{ADMIN}/label/{e(r["code"])}">{icon("print")}Mở nhãn</a>'
                + (self.tiktok_form('print', ref, 'In lại' if s and s['print'] else 'In nhãn', 'soft') if printer else '') + '</div>' + (f'<small>{e(text)}</small>' if text else ''))

    def admin_printer_page(self, query):
        e, p = html.escape, self.printer()
        pair, name = query.get('pair', ''), ' '.join(query.get('name', '').split())[:60] or 'Máy Mac'
        with self.store.connect() as db:
            test = self._setting(db, 'print_test')
        post = lambda action, button, inner='', cls='main', ask='': (f'<form method="post" action="{PRINTER}/{action}"' + (f' data-confirm="{e(ask)}"' if ask else '')
                                                                     + f'>{inner}<button class="{cls}">{button}</button></form>')
        out = ['<header><div><h1>Máy in nhãn</h1><p>Nhãn đơn TikTok tự in sau khi duyệt.</p></div></header>']
        if query.get('msg'):
            out.append(f'<div class="msg" role="status">{e(query["msg"][:300])}</div>')
        if PAIR_RE.match(pair) and not (p and p['hash'] == pair):
            out.append(f'<section class="card"><h2>Cho {e(name)} in nhãn?</h2><p>Chỉ đồng ý khi mã này giống mã đang hiện trên máy Mac:</p><p class="huge">{pair[:6].upper()}</p>'
                       + ('<p>Máy đang nối sẽ bị ngắt.</p>' if p else '')
                       + post('allow', 'Đồng ý', f'<input type="hidden" name="pair" value="{pair}"><input type="hidden" name="name" value="{e(name)}">') + '</section>')
        elif p:
            state = {'wait': 'Nhãn thử đang chờ máy in.', 'sent': 'Nhãn thử đang in.', 'done': 'Nhãn thử đã in xong.'}.get(test, test or '')
            seen = 'Đang kết nối.' if self.printer_online() else 'Chưa thấy máy Mac. Nhãn sẽ chờ tới khi máy bật.'
            out.append(f'<section class="card"><h2>{e(p["name"])}</h2><p>{seen} Nối từ {e(when(p["at"]))}.</p>' + (f'<p>{e(state)}</p>' if state else '')
                       + post('trial', 'Gửi đơn thử qua Telegram') + post('test', 'In nhãn thử', cls='soft') + '<div class="folds"><details><summary>Ngắt máy in</summary>'
                       + post('off', 'Ngắt', '<small>Nhãn không tự in nữa, vẫn mở được trong từng đơn.</small>', 'soft bad', 'Ngắt máy in nhãn?') + '</details></div></section>')
        else:
            out.append('<section class="card"><h2>Chưa nối máy in</h2><p>Chạy phần cài in nhãn trên máy Mac đang nối với máy in. Trang này sẽ tự mở để đồng ý.</p></section>')
        return self._shell('Máy in nhãn', '<div class="narrow">' + ''.join(out) + '</div>', 'links')

    def admin_printer_action(self, action, form):
        """Returns the message to show."""
        if action == 'trial':
            return self.trial_send()
        with self.store.connect() as db:
            if action == 'allow' and PAIR_RE.match(form.get('pair', '')):
                self._keep(db, 'printer', {'hash': form['pair'], 'name': form.get('name', '')[:60] or 'Máy Mac', 'at': now_iso()})
                self.store.event(db, None, 'printer_allowed', {'name': form.get('name', '')[:60]})
                self.printer_seen = 0
                return 'Đã nối máy in. Bấm In nhãn thử để kiểm tra.'
            if action == 'off':
                db.execute("DELETE FROM settings WHERE key IN ('printer','print_test','print_trial')")
                db.execute("UPDATE tiktok_ship SET print=NULL WHERE print='wait'")
                self.store.event(db, None, 'printer_off')
                return 'Đã ngắt máy in nhãn.'
            if action == 'test' and self._setting(db, 'printer'):
                self._keep(db, 'print_test', 'wait')
                return 'Đã gửi nhãn thử. Tải lại trang sau ít giây để xem kết quả.'
        return 'Thao tác không hợp lệ.'
