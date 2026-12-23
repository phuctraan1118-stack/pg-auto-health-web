import os, sqlite3, tempfile, unittest
from unittest.mock import patch
from pathlib import Path
import pgah_shop as shop
import pgah_email

class ShopTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ, {'DB_PATH':str(Path(self.tmp.name)/'orders.db'), 'SHOP_OPEN':'1','PRICE_VND':'349000','SHIPPING_FEE_VND':'30000','MAX_QTY':'50','VAT_RATE_BPS':'1000','SEPAY_API_KEY':'test-only','SEPAY_BANK':'MBBank','SEPAY_ACCOUNT':'test','MOMO_PARTNER_CODE':'test','MOMO_ACCESS_KEY':'test','MOMO_SECRET_KEY':'test','SMTP_HOST':''})
        self.env.start(); self.app=shop.App(shop.Config())
        self.order=dict(name='Khách kiểm thử',phone='0901234567',email='k@example.com',province='Tây Ninh',ward='Bến Lức',address='14 Đường số 7',qty=1,method='bank',agree=True,expected_amount=413900)
    def tearDown(self): self.env.stop();self.tmp.cleanup()
    def test_tax_and_shipping(self):
        self.assertEqual(self.app.totals(1)['amount'],413900)
        self.assertEqual(self.app.totals(2),dict(subtotal=698000,discount_bps=0,discount_amount=0,vat_rate_bps=1000,vat_included=False,vat_amount=69800,shipping_fee=30000,amount=797800))
        self.assertEqual(self.app.totals(50)['amount'],19225000)
    def test_saved_tax_receipt_and_no_personal_data(self):
        status,o=self.app.create_order(self.order,'test');self.assertEqual(status,201)
        self.assertIn('amount=413900',o['bank']['qr_url'])
        _,receipt=self.app.status(o['code']);self.assertEqual(receipt['vat_amount'],34900)
        self.assertFalse(set(receipt)&{'name','address','phone','email','ip'})
        self.app.cfg.vat_rate_bps=800
        self.assertEqual(self.app.status(o['code'])[1]['vat_amount'],34900)
        with self.app.store.connect() as db:
            row=db.execute('SELECT * FROM orders').fetchone()
            plain,html=pgah_email.buyer_email(row,self.app.cfg)[1:]
            self.assertIn('34.900đ',plain);self.assertIn('VAT (10%)',html)
    def test_stale_or_tampered_total_rejected(self):
        for val in (379000,0,'413900',None,True):
            status,_=self.app.create_order(dict(self.order,expected_amount=val),'test')
            self.assertEqual(status,409)
        with self.app.store.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM orders').fetchone()[0],0)
    def test_momo_gets_same_amount(self):
        with patch.object(self.app.momo,'create',return_value={'resultCode':0,'payUrl':'https://payment.momo.vn/test'}) as create:
            status,o=self.app.create_order(dict(self.order,method='momo'),'test')
            self.assertEqual(status,201);self.assertEqual(create.call_args.args[2],413900)
    def test_validation(self):
        for change in ({'qty':51},{'qty':0},{'ward':''},{'phone':'123'},{'agree':False},{'method':'cash'}):
            self.assertEqual(self.app.create_order(dict(self.order,**change),'test')[0],422)
    def test_migration_preserves_existing_order(self):
        path=str(Path(self.tmp.name)/'legacy.db')
        db=sqlite3.connect(path);db.executescript(shop.SCHEMA)
        db.execute("INSERT INTO orders(code,created_at,updated_at,status,sku,qty,unit_price,shipping_fee,amount,name,phone,address,province,method) VALUES('PG12345678','old','old','paid','SKU',1,349000,30000,379000,'test','test','test','test','bank')")
        db.commit();db.close();store=shop.Store(path)
        with store.connect() as db:
            row=db.execute('SELECT * FROM orders').fetchone()
            self.assertEqual(row['amount'],379000);self.assertEqual(row['vat_amount'],0);self.assertEqual(row['status'],'paid')
    def test_webhook_auth_amount_and_duplicate(self):
        self.app.notify_paid=lambda code:None
        _,o=self.app.create_order(self.order,'test')
        payload={'id':100,'transferType':'in','transferAmount':379000,'content':o['code']}
        self.assertEqual(self.app.handle_sepay('Apikey wrong',payload)[0],401)
        self.app.handle_sepay('Apikey test-only',payload)
        self.assertEqual(self.app.status(o['code'])[1]['status'],'pending')
        self.app.handle_sepay('Apikey test-only',dict(payload,id=101,transferAmount=34900))
        self.assertEqual(self.app.status(o['code'])[1]['status'],'paid')
        self.app.handle_sepay('Apikey test-only',dict(payload,id=101,transferAmount=34900))
        with self.app.store.connect() as db:self.assertEqual(db.execute('SELECT COUNT(*) FROM bank_tx').fetchone()[0],2)
    def test_momo_wrong_amount_rejected(self):
        _,o=self.app.create_order(self.order,'test')
        self.app.apply_result(o['code'], {'resultCode':0,'amount':379000},'test')
        self.assertEqual(self.app.status(o['code'])[1]['status'],'pending')


class KolTests(ShopTests):
    def kol(self, code='HUNG', **kw):
        err=self.app.admin_kol_action('add',dict(name='Nguyễn Văn Hùng',phone='0912345678',email='kol@example.com',code=code,**kw))
        self.assertIsNone(err)
        with self.app.store.connect() as db: return db.execute('SELECT * FROM kols WHERE code=?',(code,)).fetchone()
    def paid(self, code, qty, paid_at, fulfilment='done', done_at='2026-01-01T10:00:00+07:00'):
        with self.app.store.connect() as db:
            n=db.execute('SELECT COUNT(*) FROM orders').fetchone()[0]
            t=self.app.totals(qty,500)
            db.execute("INSERT INTO orders(code,created_at,updated_at,status,fulfilment,sku,qty,unit_price,shipping_fee,amount,name,phone,address,province,method,discount_bps,discount_amount,kol_code,paid_at,done_at) VALUES(?,?,?,'paid',?,'SKU',?,349000,30000,?,'x','x','x','x','bank',500,?,?,?,?)",
                       ('PG%08d'%(10000000+n),paid_at,paid_at,fulfilment,qty,t['amount'],t['discount_amount'],code,paid_at,done_at))
    def test_discount_totals(self):
        self.assertEqual(self.app.totals(1,500),dict(subtotal=349000,discount_bps=500,discount_amount=17450,vat_rate_bps=1000,vat_included=False,vat_amount=33155,shipping_fee=30000,amount=394705))
        self.assertEqual(self.app.product()['kol_discount_bps'],500)
    def test_order_with_ref(self):
        self.assertEqual(self.app.create_order(dict(self.order,ref='NOPE'),'t')[0],422)
        self.kol()
        st,o=self.app.create_order(dict(self.order,ref=' hung ',expected_amount=394705),'t')
        self.assertEqual(st,201); self.assertEqual(o['discount_amount'],17450)
        _,r=self.app.status(o['code']); self.assertEqual((r['kol_code'],r['amount'],r['discount_amount']),('HUNG',394705,17450))
        # full price is refused when a code is used, stale pages must reload
        self.assertEqual(self.app.create_order(dict(self.order,ref='HUNG'),'t')[0],409)
        with self.app.store.connect() as db:
            row=db.execute('SELECT * FROM orders WHERE code=?',(o['code'],)).fetchone()
            plain,html=pgah_email.buyer_email(row,self.app.cfg)[1:]
        self.assertIn('-17.450đ',plain); self.assertIn('Giảm giá mã HUNG (5%)',html)
    def test_paused_code_refused(self):
        k=self.kol(); self.app.admin_kol_action('status',dict(id=str(k['id']),status='paused'))
        self.assertEqual(self.app.kol_check('HUNG')[0],404)
        self.assertEqual(self.app.create_order(dict(self.order,ref='HUNG',expected_amount=394705),'t')[0],422)
    def test_tier_split_year_and_states(self):
        from datetime import datetime
        k=self.kol()
        self.paid('HUNG',50,'2026-01-02T10:00:00+07:00',fulfilment='returned')   # not counted
        for i in range(9): self.paid('HUNG',50,'2026-02-%02dT10:00:00+07:00'%(i+1))  # units 1..450
        self.paid('HUNG',48,'2026-03-01T10:00:00+07:00')   # 451..498
        self.paid('HUNG',3,'2026-03-02T10:00:00+07:00')    # 499 @15%, 500-501 @20%
        self.paid('HUNG',1,'2026-03-03T10:00:00+07:00',fulfilment='shipped',done_at=None)  # waiting
        self.paid('HUNG',1,'2027-01-05T10:00:00+07:00')    # new year: unit 1 @15%
        now=datetime.fromisoformat('2027-02-01T00:00:00+07:00')
        with self.app.store.connect() as db:
            led,units=self.app.kol_ledger(db,'HUNG',now)
        self.assertEqual(units,{'2026':502,'2027':1})
        self.assertEqual(led[0]['state'],'void'); self.assertEqual(led[0]['commission'],0)
        net1=331550
        self.assertEqual(led[1]['commission'],net1*50*15//100)
        cross=led[11]; self.assertEqual((cross['low'],cross['high']),(1,2))
        self.assertEqual(cross['commission'],round(net1*(0.15+0.2*2)))
        self.assertEqual(led[12]['state'],'waiting'); self.assertEqual(led[12]['commission'],round(net1*0.2))
        self.assertEqual(led[13]['commission'],49733)  # 49.732,5 rounds up
        # 7-day hold after delivery
        early=datetime.fromisoformat('2027-01-03T00:00:00+07:00')
        with self.app.store.connect() as db:
            self.assertEqual(self.app.kol_ledger(db,'HUNG',early)[0][-1]['state'],'eligible')  # 2026-01-01 done
            db.execute("UPDATE orders SET done_at='2027-01-01T10:00:00+07:00' WHERE paid_at LIKE '2027%'")
            last=self.app.kol_ledger(db,'HUNG',early)[0][-1]
        self.assertEqual((last['state'],last['eligible_on']),('waiting','2027-01-08'))
    def test_payout_balance_and_dashboard(self):
        k=self.kol(); self.paid('HUNG',2,'2026-03-02T10:00:00+07:00')
        st,d=self.app.kol_dashboard(k['token']); self.assertEqual(st,200)
        self.assertEqual(d['eligible'],round(663100*0.15)); self.assertEqual(d['balance'],99465)
        self.assertIsNone(self.app.admin_kol_action('payout',dict(id=str(k['id']),amount='99.465')))
        d=self.app.kol_dashboard(k['token'])[1]; self.assertEqual((d['paid_out'],d['balance']),(99465,0))
        self.assertTrue(d['orders'][0]['ref'].startswith('…'))
        self.assertNotIn('x',[v for o in d['orders'] for v in o.values()])
        self.assertEqual(self.app.kol_dashboard('wrong-token-wrong-token')[0],404)
        old=k['token']; self.app.admin_kol_action('link',dict(id=str(k['id'])))
        self.assertEqual(self.app.kol_dashboard(old)[0],404)
        self.assertIn('HUNG',self.app.admin_kol_page())
    def test_register_and_approve(self):
        reg=dict(name='Trần B',phone='0987654321',email='b@example.com',channel='https://tiktok.com/@b',agree=True)
        self.assertEqual(self.app.kol_register(dict(reg,email=''),'ip')[0],422)
        self.assertEqual(self.app.kol_register(reg,'ip')[0],201)
        self.assertEqual(self.app.kol_register(reg,'ip')[0],201)   # duplicate phone kept once
        with self.app.store.connect() as db:
            rows=db.execute('SELECT * FROM kols').fetchall()
        self.assertEqual(len(rows),1); self.assertEqual(rows[0]['status'],'pending'); self.assertIsNone(rows[0]['token'])
        self.assertIsNotNone(self.app.admin_kol_action('approve',dict(id=str(rows[0]['id']),code='a!')))
        self.assertIsNone(self.app.admin_kol_action('approve',dict(id=str(rows[0]['id']),code='tranb')))
        self.assertEqual(self.app.kol_check('TRANB'),(200,{'valid':True,'code':'TRANB','discount_bps':500}))
        self.assertIsNotNone(self.app.admin_kol_action('add',dict(name='X Y',phone='0911111111',code='TRANB')))
    def test_suggest_code(self):
        self.assertRegex(shop.suggest_kol_code('Nguyễn Văn Đức'),r'^DUC\d\d$')


class InclusiveTests(unittest.TestCase):
    """Owner 22/12/2026: 349.000đ is the final price, VAT included, free shipping."""
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ, {'DB_PATH':str(Path(self.tmp.name)/'orders.db'),'SHOP_OPEN':'1','PRICE_VND':'349000','SHIPPING_FEE_VND':'0','MAX_QTY':'50','VAT_RATE_BPS':'1000','PRICE_INCLUDES_VAT':'1','SEPAY_API_KEY':'k','SEPAY_BANK':'MBBank','SEPAY_ACCOUNT':'1','SMTP_HOST':''})
        self.env.start(); self.app=shop.App(shop.Config())
        self.order=dict(name='Khách',phone='0901234567', email='k@example.com',province='Tây Ninh',ward='Bến Lức',address='14 Đường số 7',qty=1,method='bank',agree=True)
    def tearDown(self): self.env.stop();self.tmp.cleanup()
    def test_totals(self):
        self.assertEqual(self.app.totals(1),dict(subtotal=349000,discount_bps=0,discount_amount=0,vat_rate_bps=1000,vat_included=True,vat_amount=31727,shipping_fee=0,amount=349000))
        self.assertEqual(self.app.totals(2)['amount'],698000)
        t=self.app.totals(1,500); self.assertEqual((t['amount'],t['vat_amount'],t['discount_amount']),(331550,30141,17450))
        self.assertTrue(self.app.product()['price_includes_vat'])
    def test_order_receipt_and_commission_base(self):
        self.app.admin_kol_action('add',dict(name='A B',phone='0912345678',code='ABC'))
        st,o=self.app.create_order(dict(self.order,ref='ABC',expected_amount=331550),'t'); self.assertEqual(st,201)
        self.assertIn('amount=331550',o['bank']['qr_url'])
        _,r=self.app.status(o['code']); self.assertTrue(r['vat_included']); self.assertEqual(r['vat_amount'],30141)
        with self.app.store.connect() as db:
            db.execute("UPDATE orders SET status='paid',fulfilment='done',paid_at='2026-12-22T10:00:00+07:00',done_at='2026-12-01T10:00:00+07:00'")
            row=db.execute('SELECT * FROM orders').fetchone()
            led,_=self.app.kol_ledger(db,'ABC')
            plain,html=pgah_email.buyer_email(row,self.app.cfg)[1:]
        self.assertEqual((led[0]['net'],led[0]['commission']),(331550,49733))
        self.assertIn('Đã gồm VAT (10%): 30.141đ',plain); self.assertIn('Miễn phí',plain); self.assertIn('Đã gồm VAT',html)

if __name__=='__main__':unittest.main(verbosity=2)
