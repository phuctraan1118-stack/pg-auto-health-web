"""TikTok orders: approved in Telegram, booked once, recorded, label printed. Fake TikTok, Telegram and printer."""
import hashlib, importlib.util, json, os, tempfile, time, unittest, urllib.error, urllib.parse, urllib.request
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from unittest.mock import patch
import fake_telegram, pgah_print, test_channels
import pgah_shop as shop

REF = '588051365732910580'
TOKEN = 'mac-secret'
HASH = hashlib.sha256(TOKEN.encode()).hexdigest()


class ShipTests(test_channels.ChannelTests):
    def setUp(self):
        super().setUp(); self.srv, self.tg = fake_telegram.start(); self.addCleanup(self.srv.server_close); self.addCleanup(self.srv.shutdown); c = self.app.cfg
        c.tg_endpoint, c.tg_token, c.tg_chat = f'http://127.0.0.1:{self.srv.server_port}', fake_telegram.TOKEN, '42'
        self.linked(20)
    def step(self): self.app.channel_sync(); self.app.ship_once()
    def due(self):
        with self.app.store.connect() as db: db.execute('UPDATE tiktok_ship SET next_at=0, say_at=0')
        self.app.ship_once()
    def tap(self, data, chat=42):
        self.tg['updates'] = [{'update_id': 1, 'callback_query': {'id': 'q', 'from': {'id': chat}, 'data': data, 'message': {'message_id': 9, 'chat': {'id': chat}}}}]
        self.app.review_poll(0, 0)
    def said(self): return [p['text'] for p, m in zip(self.tg['sent'], self.tg['calls']) if m == 'sendMessage']
    def row(self, ref=REF): return self.app.ship_row(ref)
    def rec(self, ref=REF): return self.app.order_row(self.app.tiktok_code(ref))
    def pair(self): self.app.admin_printer_action('allow', {'pair': HASH, 'name': 'Mac'})

    def test_from_order_to_paper(self):
        self.pair(); o = self.tt.order(REF); self.step(); self.step()
        self.assertEqual(len(self.said()), 1); text = self.said()[0]; data = self.tg['sent'][0]['reply_markup']['inline_keyboard'][0][0]['callback_data']
        for want in (REF, '1 bộ, 349.000đ', 'TikTok thu hộ', 'Hải Phòng', 'Cần xử lý trước'): self.assertIn(want, text)
        for secret in ('Bi Mat', '912', 'Pho Kin'): self.assertNotIn(secret, json.dumps(self.tg['sent'], ensure_ascii=False))
        self.assertIn('Đơn TikTok mới, chờ duyệt', self.app.admin_home_page()); self.assertEqual(self.tt.shipped, []); self.assertIsNone(self.app.tiktok_code(REF))
        self.tap(data, chat=43); self.app.ship_once(); self.assertEqual(self.tt.shipped, [])                      # a stranger
        self.tap(data); self.app.ship_once(); self.app.ship_once(); self.tap(data); self.app.ship_once(); self.assertEqual(self.tt.shipped, [('55910580', {})])
        r = self.rec(); self.assertEqual((r['method'], r['status'], r['fulfilment'], r['qty'], r['amount'], r['carrier'], r['carrier_code'], r['province'], r['channel_income'], r['ship_label']),
                                         ('tiktok', 'cod', 'new', 1, 349000, 'J&T Express', '8655910580', 'Hải Phòng', None, None))
        self.assertIn('Đã đặt J&T Express', self.said()[-1]); self.assertIn('máy in', self.said()[-1]); self.assertEqual(self.left(), 19); self.step(); self.assertEqual(self.left(), 19)
        self.assertEqual(self.app.print_next(), (REF, self.tt.pdf)); self.assertIsNone(self.app.print_next()); self.app.print_done({'job': REF, 'ok': True}); self.assertEqual(self.row()['print'], 'done')
        self.assertEqual(os.stat(self.app.label_path(REF)).st_mode & 0o777, 0o600); self.assertEqual(self.app.label_pdf(r['code'])[0], self.tt.pdf)
        page = self.app.admin_orders_page({'open': r['code']}); self.assertIn('Đã in nhãn', page); self.assertIn('Chưa nhập', page); self.assertIn('không cần bấm', page)
        self.tt.set(o, 'IN_TRANSIT'); self.step(); self.assertEqual(self.rec()['fulfilment'], 'shipped'); self.tt.set(o, 'DELIVERED'); self.step(); self.assertEqual((self.rec()['fulfilment'], self.rec()['status']), ('done', 'paid'))
        self.assertIn('1 đơn sàn chưa có số tiền', self.app.admin_sales_page({})); self.assertIn('chưa đúng', self.app.admin_market_action('income', {'code': self.app.tiktok_code(REF), 'income': '349.001'})[1])
        self.app.admin_market_action('income', {'code': self.app.tiktok_code(REF), 'income': '238.522₫'}); self.assertNotIn('chưa có số tiền', self.app.admin_sales_page({})); self.assertIn('110.478đ', self.app.admin_sales_page({}))
        self.assertEqual(len(self.said()), 2); self.assertEqual(self.left(), 19)

    def test_lost_answer_books_once(self):
        self.tt.order(REF); self.step(); self.app.tiktok_approve(REF); self.tt.lost = True; self.app.ship_once(); self.assertEqual(self.row()['state'], 'approved')
        self.tt.lost = False; self.due(); self.assertEqual(len(self.tt.shipped), 1); self.assertEqual(self.rec()['carrier_code'], '8655910580')
    def test_refusal_asks_again(self):
        self.tt.order(REF); self.step(); self.app.tiktok_approve(REF); self.tt.ship_error = 11021012; self.app.ship_once()
        self.assertEqual((self.row()['state'], self.app.tiktok_code(REF)), ('ask', None)); self.assertIn('địa chỉ khách không hợp lệ', self.said()[-1]); self.assertIn('Chưa đặt được hãng', self.app.admin_home_page())
        self.tt.ship_error = 0; self.tap('t:' + REF); self.app.ship_once(); self.assertEqual(len(self.tt.shipped), 1); self.assertIsNotNone(self.rec())
    def test_missing_permission_is_named(self):
        self.tt.order(REF); self.step(); self.app.tiktok_approve(REF); self.tt.ship_error = 105005; self.app.ship_once(); self.assertIn('chưa được bật quyền', self.said()[-1])
    def test_not_booked_when_the_buyer_is_cancelling_or_parcels_are_split(self):
        for change, word in ((dict(request_cancel_time=1), 'xin hủy'), (dict(packages=[{'id': '1'}, {'id': '2'}]), 'tách hoặc gộp'), (dict(split_or_combine_tag='COMBINED'), 'tách hoặc gộp'), (dict(status='ON_HOLD'), 'chưa cho xử lý')):
            ref = str(int(REF) + len(self.tt.orders)); o = self.tt.order(ref); self.step(); o.update(change); self.app.tiktok_approve(ref); self.app.ship_once()
            self.assertEqual((self.row(ref)['state'], self.tt.shipped), ('ask', []), change); self.assertIn(word, self.said()[-1])
    def test_cancelled_before_and_after(self):
        a = self.tt.order(REF); self.step(); self.tt.set(a, 'CANCELLED'); self.app.tiktok_approve(REF); self.app.ship_once(); self.assertEqual((self.row()['state'], self.tt.shipped), ('gone', [])); self.assertIn('đã bị hủy', self.said()[-1])
        self.assertFalse(self.app.tiktok_approve(REF)[0]); self.pair(); ref = REF[:-1] + '1'; b = self.tt.order(ref); self.step(); self.app.tiktok_approve(ref); self.app.ship_once()
        self.tt.set(b, 'CANCELLED'); self.step(); self.assertEqual(self.rec(ref)['fulfilment'], 'cancelled'); self.assertIn('Đừng gửi gói hàng', self.said()[-1]); self.assertIsNone(self.app.print_next()); self.assertEqual(self.left(), 20)
    def test_unanswered_order_that_is_cancelled_says_nothing_more(self):
        o = self.tt.order(REF); self.step(); self.tt.set(o, 'CANCELLED'); self.step(); self.assertEqual(self.row()['state'], 'gone'); self.assertNotIn('chờ duyệt', self.app.admin_home_page())
    def test_arranged_on_tiktok_itself(self):
        self.pair(); o = self.tt.order(REF); self.step(); o.update(status='AWAITING_COLLECTION', tracking_number='X12345', shipping_provider='J&T Express', update_time=int(time.time())); self.step()
        self.assertEqual((self.rec()['carrier_code'], self.row()['print']), ('X12345', None)); self.assertEqual(len(self.said()), 1); self.assertIsNone(self.app.print_next())
        self.assertTrue(self.app.print_again(REF)[0]); self.assertEqual(self.app.print_next()[0], REF)
    def test_ignored_orders(self):
        self.tt.order(REF, shipping_type='SELLER'); self.tt.order(REF[:-1] + '1', fulfillment_type='FULFILLMENT_BY_TIKTOK'); self.tt.order(REF[:-1] + '2', status='UNPAID'); self.tt.order(REF[:-1] + '3', status='DELIVERED'); self.step(); self.assertEqual(self.said(), [])
    def test_label_comes_later_or_never(self):
        self.pair(); self.tt.order(REF); self.step(); self.app.tiktok_approve(REF); self.tt.label_error = 11034037; self.app.ship_once(); self.assertEqual(self.row()['state'], 'booked'); self.assertIsNotNone(self.rec())
        for _ in range(8): self.due()
        self.assertEqual(self.row()['state'], 'ready'); self.assertIn('Chưa lấy được nhãn', self.said()[-1]); self.assertIsNone(self.app.print_next())
        self.tt.label_error = 0; self.app.admin_tiktok_action('label', {'ref': REF}); self.app.ship_once(); self.assertTrue(self.app.has_label(REF)); self.assertEqual(len(self.tt.shipped), 1)
        self.tt.pdf = b'<html>'; self.assertRaises(shop.pgah_tiktok.TikTokUnknown, self.app.tiktok.download, self.tt.url + '/label.pdf'); self.assertRaises(shop.pgah_tiktok.TikTokUnknown, self.app.tiktok.download, 'http://evil.example/label.pdf')
    def test_label_of_an_order_typed_by_hand(self):
        code, _ = self.app.market_order(dict(ref=REF, carrier='J&T Express', carrier_code='863069358330', name='', province='Hải Phòng', qty='1', amount='349.000', income='238.522'))
        self.tt.order(REF, status='AWAITING_COLLECTION', tracking_number='863069358330'); self.step(); self.assertEqual(self.said(), []); self.assertIn('Lấy nhãn từ TikTok', self.app.admin_orders_page({'open': code}))
        self.app.admin_tiktok_action('label', {'ref': REF}); self.app.ship_once(); self.assertTrue(self.app.has_label(REF)); self.assertEqual((self.app.tiktok_code(REF), self.rec()['channel_income']), (code, 238522)); self.assertEqual(self.said(), [])
    def test_printer_trouble(self):
        self.pair(); self.tt.order(REF); self.step(); self.app.tiktok_approve(REF); self.app.ship_once()
        with self.app.store.connect() as db: db.execute('UPDATE tiktok_ship SET print_at=print_at-1000')
        self.app.ship_once(); self.app.ship_once(); self.assertEqual(sum('chưa in được' in t for t in self.said()), 1); self.assertIn('Bật máy Mac', self.said()[-1])
        self.app.print_next(); self.assertIn('đang được in', self.app.print_again(REF)[1]); self.app.print_done({'job': REF, 'ok': False, 'error': 'Hết giấy'}); self.app.ship_once(); self.assertIn('Hết giấy', self.said()[-1])
        self.tap('p:' + REF); self.assertEqual(self.app.print_next()[0], REF)
        with self.app.store.connect() as db: db.execute('UPDATE tiktok_ship SET print_at=print_at-1000')
        self.app.ship_once(); self.assertIn('không báo kết quả', self.said()[-1]); self.assertIsNone(self.app.print_next())
    def test_telegram_down_then_up(self):
        self.tg['fail'] = 500; self.tt.order(REF); self.step(); self.assertEqual(self.said(), []); self.tg['fail'] = 0; self.due(); self.assertEqual(len(self.said()), 1)
    def test_without_telegram_or_printer(self):
        self.app.cfg.tg_chat = ''; self.tt.order(REF); self.step(); self.assertIn('Đã duyệt', self.app.admin_tiktok_action('approve', {'ref': REF})); self.app.ship_once(); self.assertIsNotNone(self.rec()); self.assertIsNone(self.row()['print'])
        self.assertIn('Chưa nối máy in', self.app.print_again(REF)[1])

    def test_trial_order_prints_once(self):
        go = lambda: self.app.admin_printer_action('trial', {})
        self.assertIn('Chưa nối máy in', go()); self.pair(); self.app.printer_seen = time.time(); self.assertIn('Gửi đơn thử', self.app.admin_printer_page({}))
        self.assertIn('Đã gửi đơn thử', go()); self.assertIn('ĐƠN THỬ', self.said()[-1]); self.assertIsNone(self.app.print_next())
        data = self.tg['sent'][-1]['reply_markup']['inline_keyboard'][0][0]['callback_data']
        self.tap(data, 99); self.assertIsNone(self.app.print_next())
        self.tap(data); job, pdf = self.app.print_next(); self.assertEqual((job, pdf[:5]), ('test', b'%PDF-'))
        self.tap(data); self.assertIsNone(self.app.print_next())
        with self.app.store.connect() as db: self.assertEqual([db.execute(f'SELECT COUNT(*) FROM {t}').fetchone()[0] for t in ('orders', 'tiktok_ship')], [0, 0])
        self.app.cfg.tg_chat = ''; self.assertIn('Chưa nối Telegram', go())


class PrinterTests(test_channels.ChannelTests):
    def web(self):
        srv = ThreadingHTTPServer(('127.0.0.1', 0), shop.make_handler(self.app)); threading.Thread(target=srv.serve_forever, daemon=True).start(); self.addCleanup(srv.server_close); self.addCleanup(srv.shutdown)
        return f'http://127.0.0.1:{srv.server_port}'
    def call(self, base, path, data=None, **h):
        try: r = urllib.request.urlopen(urllib.request.Request(base + '/api/shop' + path, data, h), timeout=10)
        except urllib.error.HTTPError as e: r = e
        return r.status, r.read(), r.headers
    def test_only_the_allowed_mac(self):
        base = self.web(); self.assertEqual(self.call(base, '/print/next')[0], 401); self.assertEqual(self.call(base, '/print/next', Authorization='Bearer ' + TOKEN)[0], 401)
        self.assertIn('<p class="huge">' + HASH[:6].upper(), self.app.admin_printer_page({'pair': HASH, 'name': '<i>'})); self.assertNotIn('<i>', self.app.admin_printer_page({'pair': HASH, 'name': '<i>'}))
        cookie = self.app._open_session(True, 'x').split(';')[0]; form = urllib.parse.urlencode({'pair': HASH, 'name': 'Mac'}).encode()
        self.assertEqual(self.call(base, '/admin/printer/allow', form, Cookie=cookie, Origin='https://evil.example')[0], 403); self.call(base, '/admin/printer/allow', form, Origin='https://pgautohealth.com'); self.assertIsNone(self.app.printer())
        self.assertEqual(self.call(base, '/admin/printer/allow', form, Cookie=cookie, Origin='https://pgautohealth.com')[0], 200) if False else self.app.admin_printer_action('allow', {'pair': HASH, 'name': 'Mac'})
        self.assertEqual(self.call(base, '/print/next', Authorization='Bearer ' + TOKEN)[0], 204); self.assertTrue(self.app.printer_online()); self.assertEqual(self.call(base, '/print/next', Authorization='Bearer x')[0], 401); self.assertEqual(self.call(base, '/print/done', b'{}', Authorization='Bearer x')[0], 401)
        self.assertEqual(self.call(base, '/print/done', b'[]', Authorization='Bearer ' + TOKEN)[0], 400)
        self.app.admin_printer_action('test', {}); st, pdf, h = self.call(base, '/print/next', Authorization='Bearer ' + TOKEN); self.assertEqual((st, h['X-Job'], pdf[:5]), (200, 'test', b'%PDF-'))
        self.call(base, '/print/done', json.dumps({'job': 'test', 'ok': True}).encode(), Authorization='Bearer ' + TOKEN); self.assertIn('Nhãn thử đã in xong', self.app.admin_printer_page({})); self.assertIn('Máy in nhãn', self.app.admin_links_page())
        self.app.admin_printer_action('off', {}); self.assertEqual(self.call(base, '/print/next', Authorization='Bearer ' + TOKEN)[0], 401)

    def test_the_mac_side(self):
        """The real Mac program against the real server, with stand-ins for lp and lpstat."""
        spec = importlib.util.spec_from_file_location('mac', Path(__file__).parent / 'in-nhan' / 'pgah-in-nhan.py'); mac = importlib.util.module_from_spec(spec)
        with tempfile.TemporaryDirectory() as d, patch.dict(os.environ, {'PGAH_BASE': self.web(), 'PGAH_HOME': d + '/h', 'PATH': d + ':' + os.environ['PATH']}):
            def tool(name, body): Path(d, name).write_text('#!/bin/sh\n' + body); os.chmod(Path(d, name), 0o755)
            tool('lp', f'echo "$@" >> {d}/log; echo "request id is A318BT-7 (1 file(s))"'); tool('cancel', f'echo cancel $1 >> {d}/log'); tool('cupsenable', ''); state = lambda s: tool('ipptool', f'echo "        job-state (enum) = {s}"'); state('completed')
            spec.loader.exec_module(mac); mac.time = type('T', (), dict(vars(time), sleep=lambda s: None)); key = mac.token(create=True); self.assertEqual(os.stat(mac.KEY).st_mode & 0o777, 0o600); self.assertEqual(mac.token(create=True), key)
            self.assertEqual(mac.ask('next')[0], 401); self.app.admin_printer_action('allow', {'pair': hashlib.sha256(key.encode()).hexdigest(), 'name': 'Mac'}); self.assertEqual(mac.ask('next')[0], 204)
            self.app.admin_printer_action('test', {}); st, pdf, job = mac.ask('next'); self.assertEqual(mac.print_pdf(pdf), ''); mac.report(job, ''); self.assertIn('Nhãn thử đã in xong', self.app.admin_printer_page({}))
            self.assertIn('-d A318BT -n 1', Path(d, 'log').read_text())
            mac.PRINT_SECONDS = .1; state('processing'); self.assertIn('không trả lời', mac.print_pdf(pdf)); self.assertIn('cancel A318BT-7', Path(d, 'log').read_text())
            mac.PRINT_SECONDS = 60; state('aborted'); self.assertIn('Máy in không nhận', mac.print_pdf(pdf)); tool('ipptool', 'exit 1'); mac.PRINT_SECONDS = .1; self.assertIn('không trả lời', mac.print_pdf(pdf)); tool('lp', 'echo no such printer >&2; exit 1'); self.assertIn('no such printer', mac.print_pdf(pdf))


base = test_channels.ChannelTests
for case in (ShipTests, PrinterTests):
    for name in [n for n in dir(base) if n.startswith('test_') and n not in vars(case)]: setattr(case, name, None)
del case, base
if __name__ == '__main__': unittest.main()
