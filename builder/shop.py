"""Vietnamese shop pages for pgautohealth.com: /vi/mua/, /vi/mua/ket-qua.html,
/vi/chinh-sach-ban-hang.html. Called from build.py after the home pages exist.

Orders and payment go to the shop service at /api/shop/ (shop-service/ in this
repo). Prices shown here are defaults; the page refreshes them from the API.
Every value marked TODO in SELLER must be filled before the shop opens:
check_ready() lists what is missing.
"""
from copy import deepcopy
from html import escape
from pathlib import Path
import json
import xml.etree.ElementTree as ET

import policies

from bs4 import BeautifulSoup

BASE = 'https://pgautohealth.com'
PRICE = 349000
WARRANTY_DAYS = 30
MAX_QTY = 5  # same as MAX_QTY in shop-service
TODO = None  # a value the shop owner still has to provide

# Seller and policy facts. Never guess these: leave TODO until the owner confirms.
SELLER = {
    'brand': 'Phạm Gia',
    'company': 'Công ty Cổ phần Truyền thông Phạm Gia Media',
    'tax_id': '1102098797',
    'address': 'Số 14 đường số 7, KDC đường 10, xã Bến Lức, tỉnh Tây Ninh, Việt Nam',  # như ĐKKD / online.gov.vn
    'phone': '0853 202 202',
    'email': 'phamgiamediajsc@gmail.com',
    'delivery_time': TODO,    # ví dụ: nội thành 1–2 ngày, tỉnh 2–5 ngày
    'carrier': TODO,          # đơn vị vận chuyển
    'return_days': 7,         # đổi trả khi lỗi do nhà sản xuất / giao sai (chủ shop, 15/12/2026)
    'moit_url': TODO,         # link xác nhận thông báo Bộ Công Thương (online.gov.vn)
}

PROVINCES = [
    'An Giang', 'Bắc Ninh', 'Cà Mau', 'Cao Bằng', 'Cần Thơ', 'Đà Nẵng', 'Đắk Lắk', 'Điện Biên',
    'Đồng Nai', 'Đồng Tháp', 'Gia Lai', 'Hà Nội', 'Hà Tĩnh', 'Hải Phòng', 'Huế', 'Hưng Yên',
    'Khánh Hòa', 'Lai Châu', 'Lạng Sơn', 'Lào Cai', 'Lâm Đồng', 'Nghệ An', 'Ninh Bình',
    'Phú Thọ', 'Quảng Ngãi', 'Quảng Ninh', 'Quảng Trị', 'Sơn La', 'Tây Ninh', 'Thái Nguyên',
    'Thanh Hóa', 'TP. Hồ Chí Minh', 'Tuyên Quang', 'Vĩnh Long',
]

IMAGES = [
    ('01-cover', 'Bộ ELM327 PG Auto Health cắm vào cổng OBD-II, kèm ứng dụng trên điện thoại', 'Ảnh dựng minh họa tem PG Auto Health'),
    ('02-product-white', 'Bộ ELM327 thân đen, giắc OBD đỏ, tem PG Auto Health', 'Ảnh dựng minh họa tem PG Auto Health'),
    ('03-specs', 'Thông số phần cứng ELM327: Bluetooth 2.0/4.0, 6–30 V, các giao thức OBD-II', 'Ảnh dựng minh họa'),
    ('04-setup', '3 bước kết nối bộ ELM327 với ứng dụng PG Auto Health', 'Ảnh dựng minh họa'),
    ('05-app-dashboard', 'Bảng thông số trực tiếp trong ứng dụng PG Auto Health', 'Giao diện app, dữ liệu DEMO'),
    ('06-app-diagnostics', 'Màn đọc mã lỗi trong ứng dụng PG Auto Health', 'Giao diện app, dữ liệu DEMO'),
]

SPECS = [
    ('Kết nối', 'Bluetooth 2.0 và 4.0'),
    ('Điện thoại', 'iPhone và Android, với ứng dụng tương thích'),
    ('Điện áp hoạt động', '6–30 V'),
    ('Dòng chờ', '5 mA'),
    ('Nhiệt độ hoạt động', '-30 đến 80 °C'),
    ('Giao thức', 'CAN, VPW, PWM, ISO9141-2, KWP2000'),
    ('Xe phù hợp', 'Xe tuân thủ OBD II/EOBD, cổng OBD II 16 chân'),
    ('Mẫu phần cứng', 'Leagend ELM327 (Shenzhen Leagend Optoelectronics Co., Ltd.)'),
    ('Bảo hành', f'{WARRANTY_DAYS} ngày tại shop'),
]


def vnd(n):
    return f'{n:,}'.replace(',', '.') + 'đ'


def missing(label):
    return f'<mark class="todo">[cần bổ sung: {escape(label)}]</mark>'


def fact(key, label):
    value = SELLER.get(key)
    return escape(str(value)) if value else missing(label)


OPTIONAL = ('delivery_time', 'carrier', 'moit_url')


def check_ready():
    """Required seller facts still missing. The shop must not open while this is non-empty."""
    return [k for k, v in SELLER.items() if not v and k not in OPTIONAL]


# ---------------------------------------------------------------- page shell

def shell(home, lang, path, title, description, body_html, extra_head='', noindex=False):
    doc = BeautifulSoup('<!DOCTYPE html><html><head></head><body></body></html>', 'html.parser')
    doc.html.attrs = dict(home.html.attrs)
    doc.html['data-page'] = 'shop'
    for element in home.head.contents:
        name = getattr(element, 'name', None)
        if name == 'script' and not element.get('src'):
            continue  # keep lang.js, drop inline helpers
        if name == 'link' and 'alternate' in element.get('rel', []):
            continue
        doc.head.append(deepcopy(element))
    doc.title.string = title
    doc.select_one('link[rel=canonical]')['href'] = BASE + path
    for prop in ('name', 'property'):
        for meta in doc.head.find_all('meta', attrs={prop: True}):
            if meta[prop] in ('description', 'og:description'):
                meta['content'] = description
            elif meta[prop] == 'og:title':
                meta['content'] = title
            elif meta[prop] == 'og:image':
                meta['content'] = f'{BASE}/assets/img/shop/elm327-og.jpg'
    if noindex:
        doc.head.append(doc.new_tag('meta', attrs={'name': 'robots', 'content': 'noindex'}))
    doc.head.append(doc.new_tag('link', rel='stylesheet', href='/assets/shop.css?v=1'))
    if extra_head:
        doc.head.append(BeautifulSoup(extra_head, 'html.parser'))

    header = deepcopy(home.header)
    header.select_one('a.brand')['href'] = f'/{lang}/'
    for anchor in header.select('a[href^="#"]'):
        anchor['href'] = f'/{lang}/' + anchor['href']
    for anchor in header.select('[data-select-lang]'):
        anchor['href'] = f'/{anchor["data-select-lang"]}/'
    for anchor in header.select('a[href="/vi/mua/"]'):
        if path.startswith('/vi/mua/'):
            anchor['aria-current'] = 'page'
    doc.body.append(header)
    doc.body.append(BeautifulSoup(body_html, 'html.parser'))
    doc.body.append(BeautifulSoup(FOOTER, 'html.parser'))
    doc.body.append(BeautifulSoup(MENU_JS, 'html.parser'))
    return doc


MENU_JS = """<script>
(function(){
  var b=document.querySelector('.menu'), s=document.getElementById('sheet');
  if(!b||!s) return;
  function set(o){ s.hidden=!o; b.setAttribute('aria-expanded', o?'true':'false'); document.body.classList.toggle('locked', o); }
  b.addEventListener('click', function(){ set(s.hidden); });
  s.addEventListener('click', function(e){ if(e.target.closest('a')) set(false); });
  document.addEventListener('keydown', function(e){ if(e.key==='Escape') set(false); });
})();
</script>"""


def footer_html():
    company = SELLER['company'] or SELLER['brand']
    moit = ''
    if SELLER['moit_url']:
        moit = (f'<a class="moit" href="{escape(SELLER["moit_url"])}" rel="noopener">'
                'Đã thông báo Bộ Công Thương</a>')
    policy_links = ('<p class="shop-footer__policies">'
                    + ''.join(f'<a href="/vi/chinh-sach/{slug}.html">{escape(t)}</a>' for slug, t, _ in policy_sections())
                    + '</p>')
    return f"""<footer class="shop-footer">
<div class="wrap shop-footer__grid">
<div><b>{escape(company)}</b>
<p>MST: {fact('tax_id', 'mã số thuế')}<br>Địa chỉ: {fact('address', 'địa chỉ')}<br>
Điện thoại: {fact('phone', 'số điện thoại')} · Hotline/Zalo hỗ trợ: {escape(policies.val('hotline'))}<br>Email: <a href="mailto:{SELLER['email']}">{SELLER['email']}</a></p>{moit}{policy_links}</div>
<nav aria-label="Liên kết"><a href="/vi/">Trang chủ</a><a href="/vi/mua/">Mua bộ OBD</a><a href="/vi/chinh-sach-ban-hang.html">Chính sách bán hàng</a><a href="/vi/privacy.html">Quyền riêng tư</a><a href="/vi/sitemap.html">Sơ đồ trang web</a></nav>
</div>
<p class="wrap shop-footer__legal">© 2026 Phạm Gia · PG Auto Health. MoMo là nhãn hiệu của chủ sở hữu.</p>
</footer>"""


FOOTER = ''  # filled in add_shop() so SELLER edits apply


# ---------------------------------------------------------------- product page

CURRENT = ' aria-current="true"'


def product_body():
    main_img, main_alt, main_cap = IMAGES[0]
    thumbs = ''.join(
        f'<li><button type="button" class="thumb{" is-on" if i == 0 else ""}" data-src="/assets/img/shop/elm327-{key}.webp" '
        f'data-cap="{escape(cap)}" data-alt="{escape(alt)}" aria-label="Xem ảnh {i + 1}: {escape(alt)}"'
        f'{CURRENT if i == 0 else ""}>'
        f'<img src="/assets/img/shop/elm327-{key}-480.webp" alt="" width="96" height="96" loading="lazy" decoding="async"></button></li>'
        for i, (key, alt, cap) in enumerate(IMAGES))
    specs = ''.join(f'<tr><th scope="row">{escape(k)}</th><td>{escape(v)}</td></tr>' for k, v in SPECS)
    provinces = ''.join(f'<option>{escape(p)}</option>' for p in PROVINCES)
    return f"""<main id="top" class="shop">
<div class="wrap">
<nav class="crumbs" aria-label="Đường dẫn"><a href="/vi/">Trang chủ</a><span aria-hidden="true">/</span><span>Mua bộ OBD</span></nav>
<section class="buy" aria-labelledby="p-h">
<div class="gallery">
<figure class="gallery__main">
<img id="g-main" src="/assets/img/shop/elm327-{main_img}.webp" alt="{escape(main_alt)}" width="960" height="960" fetchpriority="high">
<figcaption id="g-cap">{escape(main_cap)}</figcaption>
</figure>
<ul class="gallery__thumbs" aria-label="Ảnh sản phẩm">{thumbs}</ul>
</div>
<div class="buy__info">
<p class="kicker">Thiết bị · Dùng cùng PG Auto Health</p>
<h1 id="p-h">Bộ OBD-II ELM327 Bluetooth</h1>
<p class="buy__price"><b data-price>{vnd(PRICE)}</b><span>Bảo hành {WARRANTY_DAYS} ngày tại shop</span></p>
<ul class="ticks">
<li>Cắm vào cổng OBD-II 16 chân, kết nối Bluetooth với iPhone hoặc Android.</li>
<li>Xem thông số ECU cung cấp như vòng tua, tốc độ, nhiệt độ nước làm mát, điện áp khi xe hỗ trợ.</li>
<li>Đọc và tra cứu mã lỗi được hỗ trợ trong ứng dụng PG Auto Health, giao diện tiếng Việt.</li>
</ul>
<p class="note">Ứng dụng tải miễn phí. Một số tính năng cần gói PRO và không kèm trong giá thiết bị.</p>
<a class="btn btn--accent buy__jump" href="#dat-hang">Đặt mua</a>
</div>
</section>

<section class="order" id="dat-hang" aria-labelledby="o-h">
<div class="order__head"><p class="kicker">Đặt hàng</p><h2 id="o-h">Thông tin giao hàng</h2></div>
<div class="order__closed" id="closed" hidden>
<p><b>Đơn online sắp mở.</b> Shop đang hoàn tất cổng thanh toán. Bạn cần mua ngay, hãy gửi email cho Phạm Gia.</p>
<a class="btn btn--light" href="mailto:{SELLER['email']}?subject=Mua%20b%E1%BB%99%20ELM327%20PG%20Auto%20Health">Gửi email đặt hàng</a>
</div>
<form class="order__form" id="order" novalidate>
<div class="fields">
<label class="f"><span>Họ tên người nhận</span><input name="name" autocomplete="name" required maxlength="80"><small class="err" data-for="name"></small></label>
<label class="f"><span>Số điện thoại</span><input name="phone" type="tel" inputmode="tel" autocomplete="tel" required maxlength="20"><small class="err" data-for="phone"></small></label>
<label class="f f--wide"><span>Email <i>(không bắt buộc, để nhận xác nhận đơn)</i></span><input name="email" type="email" autocomplete="email" maxlength="254"><small class="err" data-for="email"></small></label>
<label class="f"><span>Tỉnh/Thành phố</span><select name="province" required autocomplete="address-level1"><option value="">Chọn tỉnh/thành</option>{provinces}</select><small class="err" data-for="province"></small></label>
<label class="f"><span>Phường/Xã</span><input name="ward" autocomplete="address-level3" maxlength="80"></label>
<label class="f f--wide"><span>Số nhà, tên đường</span><input name="address" autocomplete="street-address" required maxlength="200"><small class="err" data-for="address"></small></label>
<label class="f f--wide"><span>Ghi chú <i>(không bắt buộc)</i></span><textarea name="note" rows="2" maxlength="500"></textarea></label>
<label class="hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label>
</div>
<aside class="summary" aria-label="Tóm tắt đơn">
<div class="qty"><span>Số lượng</span><div class="stepper"><button type="button" data-step="-1" aria-label="Giảm">−</button><input name="qty" type="number" min="1" max="5" value="1" inputmode="numeric" aria-label="Số lượng"><button type="button" data-step="1" aria-label="Tăng">+</button></div></div>
<small class="err" data-for="qty"></small>
<dl>
<div><dt>Tạm tính</dt><dd data-subtotal>{vnd(PRICE)}</dd></div>
<div><dt>Phí vận chuyển</dt><dd data-ship>…</dd></div>
<div class="total"><dt>Tổng thanh toán</dt><dd data-total>…</dd></div>
</dl>
<fieldset class="methods" id="methods"><legend>Thanh toán</legend>
<label class="method" data-method="momo"><input type="radio" name="method" value="momo"><span class="momo" aria-hidden="true">MoMo</span><span><b>Ví MoMo</b><small>Chuyển sang trang MoMo để thanh toán</small></span></label>
<label class="method" data-method="bank"><input type="radio" name="method" value="bank"><span class="bankico" aria-hidden="true">QR</span><span><b>Chuyển khoản ngân hàng</b><small>Quét mã VietQR, xác nhận tự động</small></span></label>
</fieldset>
<small class="err" data-for="method"></small>
<label class="agree"><input type="checkbox" name="agree" required> <span>Tôi đồng ý <a href="/vi/chinh-sach-ban-hang.html" target="_blank">chính sách bán hàng</a>.</span></label>
<small class="err" data-for="agree"></small>
<button class="btn btn--accent pay" type="submit">Đặt hàng</button>
<p class="fine">Shop không thu và không lưu thông tin thẻ, ví hay tài khoản ngân hàng của bạn.</p>
<p class="form-msg" id="form-msg" role="alert" hidden></p>
</aside>
</form>
</section>

<section class="detail" aria-labelledby="s-h">
<div class="detail__col">
<h2 id="s-h">Thông số phần cứng</h2>
<p class="src">Theo công bố của nhà sản xuất Leagend.</p>
<table class="specs">{specs}</table>
</div>
<div class="detail__col">
<h2>Kết nối trong 3 bước</h2>
<ol class="howto">
<li><b>Cắm bộ đọc</b><span>Đỗ xe an toàn, xác định cổng OBD theo hướng dẫn của xe và cắm bộ đọc vào.</span></li>
<li><b>Bật khóa điện và Bluetooth</b><span>Bật khóa điện theo hướng dẫn xe, bật Bluetooth rồi mở PG Auto Health.</span></li>
<li><b>Chọn thiết bị trong app</b><span>Chọn Kết nối OBD, chọn thiết bị và để giao thức Tự động. Trên iPhone, chọn bộ OBD ngay trong ứng dụng.</span></li>
</ol>
<h3>Lưu ý</h3>
<p>Dữ liệu và chức năng phụ thuộc vào xe, ECU, bộ OBD và ứng dụng. Có cổng 16 chân không bảo đảm xe cung cấp mọi thông số. Không thao tác ứng dụng khi đang lái xe.</p>
<p class="src">Ảnh có tem PG Auto Health là bản dựng minh họa thiết kế tem mới. Giao diện ứng dụng trong ảnh dùng dữ liệu DEMO, không phải kết quả chẩn đoán xe thực tế.</p>
</div>
</section>
</div>
</main>"""


PRODUCT_JS = """<script>
(function(){
  var fmt=function(n){return n.toLocaleString('vi-VN').replace(/,/g,'.')+'đ'};
  var main=document.getElementById('g-main'), cap=document.getElementById('g-cap');
  document.querySelectorAll('.thumb').forEach(function(t){
    t.addEventListener('click',function(){
      document.querySelectorAll('.thumb').forEach(function(x){x.classList.remove('is-on');x.removeAttribute('aria-current')});
      t.classList.add('is-on'); t.setAttribute('aria-current','true');
      main.src=t.dataset.src; main.alt=t.dataset.alt; cap.textContent=t.dataset.cap;
    });
  });
  var form=document.getElementById('order'), qty=form.qty, msg=document.getElementById('form-msg');
  var product={price:__PRICE__, shipping_fee:null, max_qty:5, open:false};
  function total(){
    var q=Math.max(1,Math.min(product.max_qty,parseInt(qty.value,10)||1));
    var sub=q*product.price;
    form.querySelector('[data-subtotal]').textContent=fmt(sub);
    var ship=product.shipping_fee;
    form.querySelector('[data-ship]').textContent=ship==null?'Báo khi mở bán':(ship===0?'Miễn phí':fmt(ship));
    form.querySelector('[data-total]').textContent=ship==null?'…':fmt(sub+ship);
  }
  function methods(list){
    var first=null;
    form.querySelectorAll('.method').forEach(function(m){
      var on=list.indexOf(m.dataset.method)>=0; m.hidden=!on;
      m.querySelector('input').disabled=!on;
      if(on && !first) first=m.querySelector('input');
    });
    if(first && !form.querySelector('.method input:checked:not(:disabled)')) first.checked=true;
    label();
  }
  function label(){
    var m=(form.querySelector('.method input:checked')||{}).value;
    form.querySelector('.pay').textContent=m==='bank'?'Đặt hàng và lấy mã QR':(m==='momo'?'Thanh toán qua MoMo':'Đặt hàng');
  }
  form.querySelectorAll('.method input').forEach(function(i){ i.addEventListener('change',label); });
  function closed(on){
    document.getElementById('closed').hidden=!on;
    form.querySelector('.pay').disabled=on;
    form.classList.toggle('is-closed',on);
  }
  form.querySelectorAll('[data-step]').forEach(function(b){
    b.addEventListener('click',function(){
      qty.value=Math.max(1,Math.min(product.max_qty,(parseInt(qty.value,10)||1)+parseInt(b.dataset.step,10))); total();
    });
  });
  qty.addEventListener('input',total);
  methods(['momo','bank']); closed(true); total();
  fetch('/api/shop/product',{cache:'no-store'}).then(function(r){return r.ok?r.json():Promise.reject()}).then(function(p){
    product=p; qty.max=p.max_qty;
    document.querySelectorAll('[data-price]').forEach(function(e){e.textContent=fmt(p.price)});
    methods(p.payment||[]); closed(!p.open); total();
  }).catch(function(){ closed(true); });
  function showErrors(fields){
    form.querySelectorAll('.err').forEach(function(e){e.textContent=''});
    form.querySelectorAll('[aria-invalid]').forEach(function(e){e.removeAttribute('aria-invalid')});
    var first=null;
    Object.keys(fields||{}).forEach(function(k){
      var e=form.querySelector('.err[data-for="'+k+'"]'); if(e) e.textContent=fields[k];
      var input=form.elements[k]; if(input){ input.setAttribute('aria-invalid','true'); first=first||input; }
    });
    if(first) first.focus();
  }
  form.addEventListener('submit',function(ev){
    ev.preventDefault();
    if(!product.open) return;
    var data={}; new FormData(form).forEach(function(v,k){data[k]=v});
    data.agree=form.agree.checked; data.qty=parseInt(qty.value,10)||1;
    var local={};
    if((data.name||'').trim().length<2) local.name='Nhập họ tên người nhận.';
    if(!/^(\\+?84|0)(3|5|7|8|9)\\d{8}$/.test((data.phone||'').replace(/[\\s.\\-()]/g,''))) local.phone='Số điện thoại Việt Nam chưa đúng.';
    if(!data.province) local.province='Chọn tỉnh/thành phố.';
    if((data.address||'').trim().length<5) local.address='Nhập số nhà, tên đường.';
    if(!data.method) local.method='Chọn phương thức thanh toán.';
    if(!data.agree) local.agree='Cần đồng ý chính sách bán hàng.';
    if(Object.keys(local).length) return showErrors(local);
    showErrors({});
    var btn=form.querySelector('.pay'); btn.disabled=true; btn.classList.add('is-busy');
    msg.hidden=true;
    fetch('/api/shop/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(data)})
      .then(function(r){return r.json().then(function(j){return {ok:r.ok,status:r.status,body:j}})})
      .then(function(res){
        if(res.ok){
          try{ sessionStorage.setItem('pgah-order',res.body.code); }catch(e){}
          location.href=res.body.pay_url||('/vi/mua/ket-qua.html?orderId='+encodeURIComponent(res.body.code)); return;
        }
        if(res.status===422) showErrors(res.body.fields);
        else { msg.textContent=res.body.message||'Chưa tạo được đơn. Vui lòng thử lại.'; msg.hidden=false; }
        btn.disabled=false; btn.classList.remove('is-busy');
      })
      .catch(function(){
        msg.textContent='Mất kết nối. Vui lòng thử lại.'; msg.hidden=false;
        btn.disabled=false; btn.classList.remove('is-busy');
      });
  });
})();
</script>"""


# ---------------------------------------------------------------- result page

RESULT_BODY = f"""<main id="top" class="shop">
<div class="wrap result" id="result" data-state="loading">
<div class="result__icon" aria-hidden="true"></div>
<h1 id="r-title">Đang kiểm tra thanh toán…</h1>
<p id="r-text">Vui lòng chờ trong giây lát.</p>
<div class="bankpay" id="bankpay" hidden>
<img id="b-qr" alt="Mã VietQR chuyển khoản cho đơn hàng" width="300" height="300">
<dl>
<div><dt>Ngân hàng</dt><dd id="b-bank"></dd></div>
<div><dt>Số tài khoản</dt><dd><span id="b-acc"></span> <button type="button" class="copy" data-copy="b-acc">Chép</button></dd></div>
<div><dt>Chủ tài khoản</dt><dd id="b-holder"></dd></div>
<div><dt>Số tiền</dt><dd><span id="b-amount"></span> <button type="button" class="copy" data-copy="b-amount-raw">Chép</button><span id="b-amount-raw" hidden></span></dd></div>
<div><dt>Nội dung</dt><dd><b id="b-content"></b> <button type="button" class="copy" data-copy="b-content">Chép</button></dd></div>
</dl>
<p class="fine">Giữ đúng số tiền và nội dung chuyển khoản để đơn được xác nhận tự động. Trang này tự cập nhật khi shop nhận được tiền.</p>
</div>
<dl class="result__meta" hidden><div><dt>Mã đơn</dt><dd id="r-code"></dd></div><div><dt>Số tiền</dt><dd id="r-amount"></dd></div></dl>
<div class="result__actions"><a class="btn btn--accent" id="r-primary" href="/vi/">Về trang chủ</a><a class="btn btn--ghost" href="mailto:{SELLER['email']}?subject=%C4%90%C6%A1n%20h%C3%A0ng%20PG%20Auto%20Health">Liên hệ shop</a></div>
</div>
</main>"""

RESULT_JS = """<script>
(function(){
  var q=new URLSearchParams(location.search), code=q.get('orderId');
  try{ code=code||sessionStorage.getItem('pgah-order'); }catch(e){}
  var box=document.getElementById('result'), title=document.getElementById('r-title'), text=document.getElementById('r-text');
  var fmt=function(n){return n.toLocaleString('vi-VN').replace(/,/g,'.')+'đ'};
  var tries=0;
  function show(state,t,x){ box.dataset.state=state; title.textContent=t; text.textContent=x; }
  if(!code || !/^PG([1-9]\\d{7}|\\d{6}[A-Z2-9]{6})$/.test(code)){
    show('failed','Không tìm thấy đơn hàng','Liên kết thiếu mã đơn. Nếu bạn đã thanh toán, hãy liên hệ shop kèm số điện thoại đặt hàng.');
    return;
  }
  function check(){
    fetch('/api/shop/orders/'+encodeURIComponent(code),{cache:'no-store'}).then(function(r){return r.ok?r.json():Promise.reject(r.status)}).then(function(o){
      document.querySelector('.result__meta').hidden=false;
      document.getElementById('r-code').textContent=o.code;
      document.getElementById('r-amount').textContent=fmt(o.amount);
      if(o.status==='paid'){
        document.getElementById('bankpay').hidden=true;
        try{ sessionStorage.removeItem('pgah-order'); }catch(e){}
        show('paid','Thanh toán thành công','Cảm ơn bạn. Shop đã nhận đơn và sẽ liên hệ qua số điện thoại khi giao hàng. Hãy lưu lại mã đơn.');
      } else if(o.status==='pending' && o.bank){
        var b=o.bank, bp=document.getElementById('bankpay');
        if(bp.hidden){
          document.getElementById('b-qr').src=b.qr_url;
          document.getElementById('b-bank').textContent=b.name;
          document.getElementById('b-acc').textContent=b.account;
          document.getElementById('b-holder').textContent=b.holder||'';
          document.getElementById('b-amount').textContent=fmt(o.amount);
          document.getElementById('b-amount-raw').textContent=String(o.amount);
          document.getElementById('b-content').textContent=b.content;
          bp.hidden=false;
        }
        tries++;
        show('bank','Quét mã để chuyển khoản','Mở ứng dụng ngân hàng, quét mã VietQR bên dưới hoặc chuyển khoản theo thông tin này.');
        if(tries<300) setTimeout(check,4000);
      } else if(o.status==='pending' && tries<12){
        tries++; show('loading','Đang chờ MoMo xác nhận…','Nếu bạn vừa thanh toán, kết quả sẽ hiện sau vài giây.'); setTimeout(check,3000);
      } else if(o.status==='pending'){
        show('pending','Chưa nhận được xác nhận','MoMo chưa báo kết quả. Nếu tiền đã bị trừ, đừng thanh toán lại; hãy liên hệ shop kèm mã đơn.');
      } else {
        var p=document.getElementById('r-primary'); p.href='/vi/mua/#dat-hang'; p.textContent='Đặt lại';
        show('failed','Thanh toán chưa thành công','Đơn chưa được thanh toán nên shop chưa giao hàng. Bạn có thể đặt lại.');
      }
    }).catch(function(){
      show('pending','Chưa kiểm tra được đơn','Không kết nối được máy chủ. Hãy tải lại trang sau ít phút hoặc liên hệ shop kèm mã đơn '+code+'.');
    });
  }
  document.querySelectorAll('.copy').forEach(function(b){
    b.addEventListener('click',function(){
      var t=document.getElementById(b.dataset.copy).textContent;
      if(navigator.clipboard) navigator.clipboard.writeText(t).then(function(){ b.textContent='Đã chép'; setTimeout(function(){b.textContent='Chép'},1500); });
    });
  });
  check();
})();
</script>"""


# ---------------------------------------------------------------- policy page

def policy_sections():
    return policies.sections(SELLER, vnd(PRICE), WARRANTY_DAYS, MAX_QTY)


def seller_block():
    return f"""<ul class="seller">
<li>Doanh nghiệp: {fact('company', 'tên doanh nghiệp')}</li>
<li>Mã số doanh nghiệp: {fact('tax_id', 'mã số thuế')}</li>
<li>Địa chỉ: {fact('address', 'địa chỉ')}</li>
<li>Điện thoại: {fact('phone', 'số điện thoại')}</li>
<li>Hotline hỗ trợ (có Zalo): {escape(policies.val('hotline'))}</li>
<li>Email: <a href="mailto:{SELLER['email']}">{SELLER['email']}</a></li>
<li>Website: <a href="/vi/">pgautohealth.com</a></li>
</ul>"""


def policy_nav(current=None):
    items = []
    for slug, title, _ in policy_sections():
        attr = CURRENT if slug == current else ''
        items.append(f'<li><a href="/vi/chinh-sach/{slug}.html"{attr}>{escape(title)}</a></li>')
    return '<nav class="policy-nav" aria-label="Các chính sách"><ul>' + ''.join(items) + '</ul></nav>'


def policy_body():
    """All policies on one page, one numbered section each."""
    toc, parts = [], []
    for i, (slug, title, html) in enumerate(policy_sections(), 1):
        toc.append(f'<li><a href="#{slug}">{escape(title)}</a></li>')
        parts.append(f'<section id="{slug}"><h2>{i}. {escape(title)}</h2>{html}\n'
                     f'<p class="policy-link"><a href="/vi/chinh-sach/{slug}.html">Xem riêng trang {escape(title.lower())}</a></p></section>')
    n = len(parts) + 1
    return f"""<main id="top" class="shop">
<article class="wrap policy">
<nav class="crumbs" aria-label="Đường dẫn"><a href="/vi/">Trang chủ</a><span aria-hidden="true">/</span><span>Chính sách bán hàng</span></nav>
<h1>Chính sách bán hàng</h1>
<p class="lead">Áp dụng cho đơn đặt bộ OBD-II ELM327 PG Auto Health trên pgautohealth.com. Cập nhật ngày {policies.UPDATED}.</p>
<ol class="toc">{''.join(toc)}<li><a href="#thong-tin">Thông tin người bán</a></li></ol>
{''.join(parts)}
<section id="thong-tin"><h2>{n}. Thông tin người bán</h2>
{seller_block()}</section>
</article>
</main>"""


def single_policy_body(slug):
    title, html = next((t, h) for s_, t, h in policy_sections() if s_ == slug)
    return f"""<main id="top" class="shop">
<div class="wrap policy-page">
<article class="policy">
<nav class="crumbs" aria-label="Đường dẫn"><a href="/vi/">Trang chủ</a><span aria-hidden="true">/</span><a href="/vi/chinh-sach-ban-hang.html">Chính sách bán hàng</a><span aria-hidden="true">/</span><span>{escape(title)}</span></nav>
<h1>{escape(title)}</h1>
<p class="lead">Áp dụng cho đơn đặt bộ OBD-II ELM327 PG Auto Health trên pgautohealth.com. Cập nhật ngày {policies.UPDATED}.</p>
{html}
<h2>Thông tin người bán</h2>
{seller_block()}
</article>
{policy_nav(slug)}
</div>
</main>"""


# ---------------------------------------------------------------- styles

CSS = """
.shop{padding-top:clamp(84px,10vw,112px);padding-bottom:64px}
.crumbs{display:flex;gap:8px;font-size:14px;color:var(--mute);margin:8px 0 24px}
.crumbs a{color:var(--mute);text-decoration:none}.crumbs a:hover{color:var(--teal)}
.buy{display:grid;grid-template-columns:minmax(0,1.05fr) minmax(0,1fr);gap:clamp(28px,5vw,64px);align-items:start}
.gallery__main{margin:0;border-radius:22px;overflow:hidden;background:var(--panel);border:1px solid var(--line)}
.gallery__main img{display:block;width:100%;height:auto;aspect-ratio:1}
.gallery__main figcaption{font-size:12px;color:var(--mute);padding:8px 14px;border-top:1px solid var(--line)}
.gallery__thumbs{list-style:none;padding:0;margin:12px 0 0;display:grid;grid-template-columns:repeat(6,1fr);gap:8px}
.thumb{padding:0;border:1px solid var(--line-2);border-radius:12px;overflow:hidden;background:var(--panel);cursor:pointer;display:block;width:100%}
.thumb img{display:block;width:100%;height:auto;aspect-ratio:1}
.thumb.is-on{border-color:var(--teal);box-shadow:0 0 0 1px var(--teal)}
.thumb:focus-visible,.shop a:focus-visible,.shop button:focus-visible,.shop input:focus-visible,.shop select:focus-visible,.shop textarea:focus-visible{outline:2px solid var(--teal);outline-offset:2px}
.buy__info{position:sticky;top:96px;display:grid;gap:18px}
.buy__info h1{font:600 clamp(32px,4.6vw,52px)/1.05 var(--display);letter-spacing:-.035em;margin:0}
.buy__price{display:flex;flex-wrap:wrap;align-items:baseline;gap:8px 16px;margin:0}
.buy__price b{font:600 clamp(30px,3.6vw,40px)/1 var(--display);color:var(--teal);letter-spacing:-.02em}
.buy__price span{font-size:14px;color:var(--ink);padding:6px 12px;border:1px solid var(--line-2);border-radius:999px}
.ticks{list-style:none;padding:0;margin:0;display:grid;gap:10px;color:var(--ink)}
.ticks li{position:relative;padding-left:28px;line-height:1.5}
.ticks li:before{content:"";position:absolute;left:2px;top:.45em;width:14px;height:8px;border-left:2px solid var(--teal);border-bottom:2px solid var(--teal);transform:rotate(-45deg)}
.note,.src,.fine{color:var(--mute);font-size:14px;line-height:1.55;margin:0}
.buy__jump{justify-self:start}
.order{margin-top:clamp(56px,7vw,96px);scroll-margin-top:88px}
.order__head{display:grid;gap:10px;margin-bottom:24px}.order__head h2,.detail h2,.policy h2{font:600 clamp(24px,3vw,34px)/1.15 var(--display);letter-spacing:-.025em;margin:0}
.order__closed{display:flex;flex-wrap:wrap;align-items:center;gap:16px;justify-content:space-between;padding:18px 20px;margin-bottom:20px;border:1px solid rgb(245 178 92 / .45);background:rgb(245 178 92 / .08);border-radius:16px}
.order__closed[hidden]{display:none}
.order__closed p{margin:0;line-height:1.5}
.order__form{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(280px,1fr);gap:24px;align-items:start}
.order__form.is-closed .fields{opacity:.55}
.fields{display:grid;grid-template-columns:1fr 1fr;gap:16px;padding:24px;border:1px solid var(--line);border-radius:20px;background:var(--panel)}
.f{display:grid;gap:8px;font-size:14px;color:var(--mute)}.f--wide{grid-column:1/-1}.f i{font-style:normal;opacity:.8}
.f input,.f select,.f textarea,.stepper input{font:16px/1.3 var(--font);color:var(--ink);background:var(--bg-2);border:1px solid var(--line-2);border-radius:12px;padding:12px 14px;width:100%;box-sizing:border-box}
.f select{appearance:none;background-image:linear-gradient(45deg,transparent 50%,var(--mute) 50%),linear-gradient(135deg,var(--mute) 50%,transparent 50%);background-position:calc(100% - 20px) 50%,calc(100% - 15px) 50%;background-size:5px 5px;background-repeat:no-repeat}
.f textarea{resize:vertical}
[aria-invalid=true]{border-color:var(--red)!important}
.err{color:var(--red);font-size:13px;min-height:0}.err:empty{display:none}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.summary{position:sticky;top:96px;display:grid;gap:14px;padding:24px;border:1px solid var(--line-2);border-radius:20px;background:var(--panel-2)}
.qty{display:flex;align-items:center;justify-content:space-between;gap:12px}
.stepper{display:flex;align-items:center;border:1px solid var(--line-2);border-radius:999px;overflow:hidden}
.stepper button{width:44px;height:44px;border:0;background:transparent;color:var(--ink);font-size:20px;cursor:pointer}
.stepper input{width:48px;text-align:center;border:0;border-radius:0;padding:10px 0;background:transparent;-moz-appearance:textfield}
.stepper input::-webkit-outer-spin-button,.stepper input::-webkit-inner-spin-button{-webkit-appearance:none;margin:0}
.summary dl{margin:0;display:grid;gap:10px;border-top:1px solid var(--line);padding-top:14px}
.summary dl div{display:flex;justify-content:space-between;gap:12px}.summary dt{color:var(--mute)}.summary dd{margin:0}
.summary .total{border-top:1px solid var(--line);padding-top:12px;font-weight:600}.summary .total dd{color:var(--teal);font-size:22px}
.agree{display:flex;gap:10px;align-items:flex-start;font-size:14px;line-height:1.45}.agree input{width:18px;height:18px;margin-top:1px;accent-color:var(--teal)}
.agree a{color:var(--teal)}
.pay{width:100%;gap:12px}.pay[disabled]{opacity:.45;cursor:not-allowed;box-shadow:none}
.pay.is-busy{opacity:.7;cursor:progress}
.methods{border:0;padding:0;margin:0;display:grid;gap:8px}.methods legend{color:var(--mute);font-size:14px;margin-bottom:8px;padding:0}
.method{display:flex;align-items:center;gap:12px;padding:12px 14px;border:1px solid var(--line-2);border-radius:14px;cursor:pointer;background:var(--bg-2)}
.method[hidden]{display:none}.method input{accent-color:var(--teal);width:18px;height:18px;margin:0}
.method:has(input:checked){border-color:var(--teal);box-shadow:0 0 0 1px var(--teal)}
.method b{display:block;font-weight:500}.method small{color:var(--mute);font-size:13px}
.bankico{display:inline-grid;place-items:center;height:26px;padding:0 7px;border-radius:7px;background:var(--blue);color:#04121f;font:700 12px/1 var(--font)}
.bankpay{display:grid;grid-template-columns:auto minmax(0,1fr);gap:20px 28px;align-items:center;text-align:left;padding:20px;border:1px solid var(--line-2);border-radius:20px;background:var(--panel);width:100%;box-sizing:border-box}
.bankpay[hidden]{display:none}
.bankpay img{width:220px;height:auto;border-radius:12px;background:#fff;padding:8px}
.bankpay dl{margin:0;display:grid;gap:10px}.bankpay dl div{display:grid;gap:2px}.bankpay dt{font-size:13px;color:var(--mute)}.bankpay dd{margin:0;font-size:16px;word-break:break-all}
.bankpay .fine{grid-column:1/-1}
.copy{margin-left:6px;font:500 12px/1 var(--font);padding:5px 9px;border-radius:999px;border:1px solid var(--line-2);background:transparent;color:var(--teal);cursor:pointer}
[data-state=bank] .result__icon{display:none}
.momo{display:inline-grid;place-items:center;height:26px;padding:0 7px;border-radius:7px;background:#a50064;color:#fff;font:700 12px/1 var(--font);letter-spacing:.02em}
.form-msg{margin:0;color:var(--red);font-size:14px}
.detail{display:grid;grid-template-columns:1fr 1fr;gap:clamp(28px,5vw,64px);margin-top:clamp(56px,7vw,96px);padding-top:clamp(40px,5vw,64px);border-top:1px solid var(--line)}
.detail__col{display:grid;gap:16px;align-content:start}.detail h3{margin:8px 0 0;font-size:18px}.detail p{margin:0;line-height:1.6}
.specs{width:100%;border-collapse:collapse;font-size:15px}.specs th,.specs td{text-align:left;padding:12px 0;border-bottom:1px solid var(--line);vertical-align:top}
.specs th{color:var(--mute);font-weight:400;width:42%;padding-right:16px}
.howto{list-style:none;counter-reset:s;padding:0;margin:0;display:grid;gap:14px}
.howto li{counter-increment:s;display:grid;gap:4px;padding:16px 16px 16px 60px;position:relative;border:1px solid var(--line);border-radius:16px;background:var(--panel)}
.howto li:before{content:"0" counter(s);position:absolute;left:16px;top:16px;font:500 14px/1 var(--mono);color:var(--teal)}
.howto span{color:var(--mute);line-height:1.5}
.result{max-width:640px;text-align:center;display:grid;justify-items:center;gap:16px;padding-block:48px}
.result h1{font:600 clamp(28px,4vw,40px)/1.15 var(--display);letter-spacing:-.03em;margin:0}.result p{margin:0;color:var(--mute);line-height:1.6}
.result__icon{width:72px;height:72px;border-radius:50%;border:2px solid var(--line-2);position:relative}
[data-state=loading] .result__icon{border-top-color:var(--teal);animation:spin 1s linear infinite}
[data-state=paid] .result__icon{border-color:var(--teal);background:rgb(52 224 176 / .12)}
[data-state=paid] .result__icon:after{content:"";position:absolute;left:22px;top:22px;width:24px;height:12px;border-left:3px solid var(--teal);border-bottom:3px solid var(--teal);transform:rotate(-45deg)}
[data-state=failed] .result__icon{border-color:var(--red)}
[data-state=failed] .result__icon:after{content:"!";position:absolute;inset:0;display:grid;place-items:center;color:var(--red);font:700 32px/1 var(--font)}
[data-state=pending] .result__icon{border-color:var(--amber)}
[data-state=pending] .result__icon:after{content:"…";position:absolute;inset:0;display:grid;place-items:center;color:var(--amber);font:700 28px/1 var(--font)}
@keyframes spin{to{transform:rotate(360deg)}}
.result__meta{display:flex;gap:24px;margin:8px 0;padding:14px 20px;border:1px solid var(--line);border-radius:14px}
.result__meta div{display:grid;gap:4px}.result__meta dt{font-size:13px;color:var(--mute)}.result__meta dd{margin:0;font:500 16px/1.2 var(--mono)}
.result__actions{display:flex;flex-wrap:wrap;gap:12px;justify-content:center}
.policy{max-width:820px}.policy h1{font:600 clamp(32px,5vw,52px)/1.05 var(--display);letter-spacing:-.035em;margin:0 0 12px}
.policy h2{font-size:22px!important;margin-top:36px!important;margin-bottom:10px!important}
.policy p,.policy li{line-height:1.7;color:var(--ink)}.policy p{margin:0 0 12px}.policy .lead{color:var(--mute);font-size:17px;line-height:1.6;margin:0 0 28px}
.policy a{color:var(--teal)}.seller{padding-left:20px}
.policy h3{font-size:17px;margin:22px 0 6px}
.toc{margin:20px 0 8px;padding:18px 18px 18px 40px;border:1px solid var(--line);border-radius:16px;background:var(--panel);display:grid;gap:6px}
.toc a{text-decoration:none}.policy section{scroll-margin-top:96px}
.policy-link{font-size:14px}.policy-link a{color:var(--mute)!important}
.policy-page{display:grid;grid-template-columns:minmax(0,820px) minmax(200px,260px);gap:clamp(28px,5vw,64px);align-items:start}
.policy-nav{position:sticky;top:96px;margin-top:72px}.policy-nav ul{list-style:none;padding:0;margin:0;display:grid;gap:4px;border-left:1px solid var(--line)}
.policy-nav a{display:block;padding:8px 14px;color:var(--mute);text-decoration:none;font-size:14px;line-height:1.4;margin-left:-1px;border-left:2px solid transparent}
.policy-nav a:hover{color:var(--ink)}.policy-nav a[aria-current]{color:var(--teal);border-left-color:var(--teal)}
@media (max-width:860px){.policy-page{grid-template-columns:1fr}.policy-nav{position:static;margin-top:0}}
.shop-footer__policies{display:flex;flex-wrap:wrap;gap:6px 18px;max-width:600px;font-size:13px;margin-top:18px;margin-bottom:0}.shop-footer__policies a{color:var(--mute);text-decoration:none}
mark.todo{background:rgb(245 178 92 / .18);color:var(--amber);border-radius:6px;padding:1px 6px}
.shop-footer{border-top:1px solid var(--line);padding:36px 0 28px;color:var(--mute);font-size:14px}
.shop-footer__grid{display:flex;flex-wrap:wrap;justify-content:space-between;gap:24px}
.shop-footer b{color:var(--ink)}.shop-footer p{line-height:1.7;margin:8px 0 0}
.shop-footer nav{display:grid;gap:8px;align-content:start}.shop-footer a{color:var(--mute)}.shop-footer a:hover{color:var(--teal)}
.shop-footer p.shop-footer__legal{margin:20px auto 0;font-size:12px}
[data-state=bank] .result__meta{display:none}
.nav__links a[aria-current=page]{color:var(--teal)}
@media(max-width:900px){.buy,.order__form,.detail{grid-template-columns:1fr}.buy__info,.summary{position:static}}
@media(max-width:600px){.bankpay{grid-template-columns:1fr;justify-items:center}.bankpay dl{width:100%}.fields{grid-template-columns:1fr;padding:18px}.gallery__thumbs{grid-template-columns:repeat(6,1fr);gap:6px}.result__meta{flex-direction:column;gap:12px}}
@media(prefers-reduced-motion:reduce){[data-state=loading] .result__icon{animation:none}}
""".strip() + '\n'


# ---------------------------------------------------------------- entry points

def add_shop(site):
    """Write the shop pages and link them from the Vietnamese home page."""
    global FOOTER
    site = Path(site)
    FOOTER = footer_html()
    home_path = site / 'vi' / 'index.html'
    content = home_path.read_text()
    if 'href="/vi/mua/"' not in content:
        nav_link = '<a href="#hoi-dap">Hỏi đáp</a>\n</nav>'
        assert nav_link in content, 'vi nav not found'
        content = content.replace(nav_link, '<a href="#hoi-dap">Hỏi đáp</a>\n<a class="nav__shop" href="/vi/mua/">Mua bộ OBD</a>\n</nav>', 1)
        sheet_link = '<a href="#hoi-dap">Hỏi đáp</a>\n<a class="btn btn--light" href="#tai-app">'
        assert sheet_link in content, 'vi sheet not found'
        content = content.replace(sheet_link, '<a href="#hoi-dap">Hỏi đáp</a>\n<a href="/vi/mua/">Mua bộ OBD</a>\n<a class="btn btn--light" href="#tai-app">', 1)
        step_head = '<span>Chỉ cần một bộ ELM327 Bluetooth.</span></h2>'
        assert step_head in content, 'vi steps heading not found'
        content = content.replace(step_head, step_head + '\n<p class="buy-obd"><a class="btn btn--ghost" href="/vi/mua/">Mua bộ ELM327 PG Auto Health · ' + vnd(PRICE) + '</a></p>', 1)
        foot = '<a href="#hoi-dap">Hỏi đáp</a></div>'
        assert foot in content, 'vi footer column not found'
        content = content.replace(foot, '<a href="#hoi-dap">Hỏi đáp</a><a href="/vi/mua/">Mua bộ OBD</a><a href="/vi/chinh-sach-ban-hang.html">Chính sách bán hàng</a></div>', 1)
        home_path.write_text(content)
    home = BeautifulSoup(content, 'html.parser')

    (site / 'assets' / 'shop.css').write_text(CSS)
    (site / 'vi' / 'mua').mkdir(parents=True, exist_ok=True)
    product = shell(home, 'vi', '/vi/mua/',
                    'Mua bộ OBD-II ELM327 Bluetooth – PG Auto Health',
                    f'Bộ OBD-II ELM327 Bluetooth dùng cùng ứng dụng PG Auto Health. {vnd(PRICE)}, bảo hành {WARRANTY_DAYS} ngày, thanh toán MoMo hoặc chuyển khoản QR.',
                    product_body())
    product.body.append(BeautifulSoup(PRODUCT_JS.replace('__PRICE__', str(PRICE)), 'html.parser'))
    (site / 'vi' / 'mua' / 'index.html').write_text(str(product))
    result = shell(home, 'vi', '/vi/mua/ket-qua.html', 'Kết quả thanh toán – PG Auto Health',
                   'Kết quả thanh toán đơn hàng PG Auto Health.', RESULT_BODY, noindex=True)
    result.body.append(BeautifulSoup(RESULT_JS, 'html.parser'))
    (site / 'vi' / 'mua' / 'ket-qua.html').write_text(str(result))
    policy = shell(home, 'vi', '/vi/chinh-sach-ban-hang.html', 'Chính sách bán hàng – PG Auto Health',
                   'Thanh toán, vận chuyển, bảo hành và đổi trả khi mua bộ OBD-II ELM327 PG Auto Health.',
                   policy_body())
    (site / 'vi' / 'chinh-sach-ban-hang.html').write_text(str(policy))
    (site / 'vi' / 'chinh-sach').mkdir(exist_ok=True)
    for slug, title, _ in policy_sections():
        page = shell(home, 'vi', f'/vi/chinh-sach/{slug}.html', f'{title} – PG Auto Health',
                     f'{title} khi mua bộ OBD-II ELM327 PG Auto Health trên pgautohealth.com.',
                     single_policy_body(slug))
        (site / 'vi' / 'chinh-sach' / f'{slug}.html').write_text(str(page))


def add_shop_index(site):
    """After add_sitemap(): list the shop pages in the vi HTML sitemap and sitemap.xml."""
    site = Path(site)
    links = [('/vi/mua/', 'Mua bộ OBD'), ('/vi/chinh-sach-ban-hang.html', 'Chính sách bán hàng')]
    links += [(f'/vi/chinh-sach/{slug}.html', title) for slug, title, _ in policy_sections()]
    for path in (site / 'vi' / 'sitemap.html', site / 'sitemap.html'):
        doc = BeautifulSoup(path.read_text(), 'html.parser')
        listing = doc.select_one('.sitemap-links')
        if listing:
            for href, label in links:
                if listing.select_one(f'a[href="{href}"]'):
                    continue
                li = doc.new_tag('li')
                a = doc.new_tag('a', href=href)
                a.string = label
                li.append(a)
                listing.append(li)
            path.write_text(str(doc))
    ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
    tree = ET.parse(site / 'sitemap.xml')
    root = tree.getroot()
    known = {loc.text for loc in root.iter(f'{{{ns}}}loc')}
    for href, _ in links:
        if BASE + href not in known:
            url = ET.SubElement(root, f'{{{ns}}}url')
            ET.SubElement(url, f'{{{ns}}}loc').text = BASE + href
    ET.indent(root)
    tree.write(site / 'sitemap.xml', encoding='utf-8', xml_declaration=True)


if __name__ == '__main__':
    print(json.dumps({'missing_seller_facts': check_ready(), 'unconfirmed_policy': policies.check_policy()}, ensure_ascii=False))
