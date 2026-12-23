(() => {
  'use strict';
  const KEY = 'pgah-cart-v1', SKU = 'PGAH-ELM327-BT', REF = 'pgah-ref-v1';
  (() => { try { const m = /[?&]ref=([^&#]*)/i.exec(location.search); if (!m) return; const c = decodeURIComponent(m[1]).toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 16); if (c.length >= 3) localStorage.setItem('pgah-ref-v1', JSON.stringify({code: c, exp: Date.now() + 30 * 864e5})); } catch (_) {} })();
  const $ = s => document.querySelector(s), all = s => [...document.querySelectorAll(s)];
  const money = n => new Intl.NumberFormat('vi-VN').format(n) + 'đ';
  let product, quantity = 0, reviewed = null, sending = false, ref = '';
  const normRef = v => String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 16);
  const savedRef = () => { try { const r = JSON.parse(localStorage.getItem(REF)); return r && r.exp > Date.now() ? normRef(r.code) : ''; } catch (_) { return ''; } };
  const storeRef = c => { try { c ? localStorage.setItem(REF, JSON.stringify({code: c, exp: Date.now() + 30 * 864e5})) : localStorage.removeItem(REF); } catch (_) {} };
  async function checkRef(c) {
    try { const r = await fetch('/api/shop/kol/check?code=' + encodeURIComponent(c), {cache: 'no-store', signal: AbortSignal.timeout(10000)}); if (r.status === 404) return false; if (!r.ok) return null; const b = await r.json(); return b.valid === true; } catch (_) { return null; }
  }
  const status = $('#shop-status');
  try { const saved = JSON.parse(localStorage.getItem(KEY)); quantity = saved?.sku === SKU && Number.isInteger(saved.qty) && saved.qty > 0 ? saved.qty : 0; } catch (_) {}
  const persist = () => {
    try { quantity ? localStorage.setItem(KEY, JSON.stringify({sku: SKU, qty: quantity})) : localStorage.removeItem(KEY); } catch (_) {}
    all('[data-cart-count]').forEach(e => e.textContent = quantity);
  };
  const totals = () => {
    const subtotal = product.price * quantity;
    const bps = ref ? (product.kol_discount_bps || 0) : 0;
    const discount = Math.floor((subtotal * bps + 5000) / 10000);
    const net = subtotal - discount, r = product.vat_rate_bps;
    if (product.price_includes_vat) {
      const vat = Math.floor((net * r + Math.floor((10000 + r) / 2)) / (10000 + r));
      return {subtotal, discount, vat, amount: net + product.shipping_fee};
    }
    const vat = Math.floor((net * r + 5000) / 10000);
    return {subtotal, discount, vat, amount: net + vat + product.shipping_fee};
  };
  const paint = () => {
    persist();
    if (!product) return;
    const t = totals();
    all('[data-subtotal]').forEach(e => e.textContent = money(t.subtotal));
    all('[data-vat]').forEach(e => e.textContent = money(t.vat));
    all('[data-discount-row], [data-ref-note]').forEach(e => e.hidden = !t.discount);
    all('[data-discount]').forEach(e => e.textContent = '-' + money(t.discount));
    all('[data-ref-code]').forEach(e => e.textContent = ref);
    all('[data-discount-rate]').forEach(e => e.textContent = (product.kol_discount_bps || 0) / 100 + '%');
    all('[data-vat-rate]').forEach(e => e.textContent = product.vat_rate_bps / 100 + '%');
    all('[data-ship]').forEach(e => e.textContent = product.shipping_fee ? money(product.shipping_fee) : 'Miễn phí');
    all('[data-total]').forEach(e => e.textContent = money(t.amount));
    all('[data-cart-quantity]').forEach(e => e.textContent = quantity);
    if ($('#cart-qty')) { $('#cart-qty').value = quantity; $('#cart-qty').max = product.max_qty; }
    if ($('#cart-empty')) { $('#cart-empty').hidden = !!quantity; $('#cart-filled').hidden = !quantity; }
    if ($('#order')) { $('#order').hidden = !quantity; $('#checkout-empty').hidden = !!quantity; }
    if ($('#checkout-link')) { $('#checkout-link').hidden = !product.open; }
    all('[data-add-cart], [data-buy-now]').forEach(e => e.disabled = !product.open);
    if ($('#add-qty')) $('#add-qty').max = product.max_qty;
    if ($('#order .pay')) $('#order .pay').disabled = !product.open;
  };
  function showStatus(text, retry = false) {
    if (!status) return;
    status.textContent = text;
    if (retry) {
      const b = document.createElement('button'); b.type = 'button'; b.textContent = 'Thử lại';
      b.addEventListener('click', () => location.reload()); status.append(' ', b);
    }
  }
  async function load() {
    try {
      const r = await fetch('/api/shop/product', {cache: 'no-store', signal: AbortSignal.timeout(15000)});
      if (!r.ok) throw Error();
      product = await r.json();
      if (product.sku !== SKU || !Number.isInteger(product.price) || !Number.isInteger(product.vat_rate_bps) || !Number.isInteger(product.shipping_fee)) throw Error();
      if (quantity > product.max_qty) { quantity = product.max_qty; showStatus('Số lượng đã được điều chỉnh theo giới hạn đặt hàng hiện tại.'); }
      else showStatus(product.open ? '' : 'Cửa hàng tạm ngừng nhận đơn online. Vui lòng liên hệ hotline 0845 646 648.');
      all('[data-price]').forEach(e => e.textContent = money(product.price));
      all('.method').forEach(e => { const enabled = product.payment.includes(e.dataset.method); e.hidden = !enabled; e.querySelector('input').disabled = !enabled; });
      const first = $('.method:not([hidden]) input'); if (first) first.checked = true;
      const pending = savedRef();
      if (pending) { const ok = await checkRef(pending); if (ok) ref = pending; else if (ok === false) storeRef(''); }
      if ($('#order-ref')) $('#order-ref').value = ref;
      paint();
    } catch (_) {
      product = null;
      showStatus('Chưa tải được thông tin giá và thanh toán. Kiểm tra kết nối rồi thử lại.', true);
      all('[data-add-cart], [data-buy-now], #order .pay').forEach(e => e.disabled = true);
    }
  }
  persist(); load();
  all('.thumb').forEach(t => t.addEventListener('click', () => {
    all('.thumb').forEach(e => {e.classList.remove('is-on'); e.removeAttribute('aria-current');});
    t.classList.add('is-on'); t.setAttribute('aria-current', 'true');
    $('#g-main').src = t.dataset.src; $('#g-main').alt = t.dataset.alt; $('#g-cap').textContent = t.dataset.cap;
  }));
  const addToCart = dest => {
    if (!product?.open) return;
    const n = Number($('#add-qty').value);
    if (!Number.isInteger(n) || n < 1 || n + quantity > product.max_qty) {
      showStatus('Mỗi đơn tối đa ' + product.max_qty + ' bộ. Vui lòng kiểm tra số lượng trong giỏ.'); return;
    }
    quantity += n; persist(); location.href = dest;
  };
  $('[data-add-cart]')?.addEventListener('click', () => addToCart('/vi/gio-hang/'));
  $('[data-buy-now]')?.addEventListener('click', () => addToCart('/vi/thanh-toan/'));
  $('#remove-cart')?.addEventListener('click', () => {quantity = 0; paint();});
  function changeQty(n) {
    if (!product) return;
    if (!Number.isInteger(n) || n < 1 || n > product.max_qty) { showStatus('Số lượng từ 1 đến ' + product.max_qty + '.'); return false; }
    quantity = n; showStatus(''); paint(); return true;
  }
  all('[data-cart-step]').forEach(b => b.addEventListener('click', () => changeQty(quantity + Number(b.dataset.cartStep))));
  $('#cart-qty')?.addEventListener('change', e => { if (!changeQty(Number(e.target.value))) e.target.value = quantity; });
  const form = $('#order');
  const refInput = $('#order-ref'), refMsg = $('#ref-msg');
  async function applyRef() {
    const c = normRef(refInput.value); refInput.value = c;
    const err = form.querySelector('[data-for="ref"]'); err.textContent = ''; refInput.removeAttribute('aria-invalid'); refMsg.hidden = true;
    if (!c) { ref = ''; storeRef(''); paint(); return true; }
    if (c === ref) return true;
    const ok = await checkRef(c);
    if (ok) { ref = c; storeRef(c); refMsg.textContent = 'Đã áp dụng mã ' + c + ', giảm ' + (product.kol_discount_bps / 100) + '% tiền hàng.'; refMsg.hidden = false; paint(); return true; }
    ref = ''; paint();
    err.textContent = ok === false ? 'Mã giới thiệu không đúng hoặc đã ngừng áp dụng.' : 'Chưa kiểm tra được mã, vui lòng thử lại.';
    refInput.setAttribute('aria-invalid', 'true'); return false;
  }
  refInput?.addEventListener('change', applyRef);
  if (form) {
    function errors(fields) {
      all('.err').forEach(e => e.textContent = '');
      all('[aria-invalid]').forEach(e => e.removeAttribute('aria-invalid'));
      let first;
      Object.entries(fields).forEach(([k,v]) => {
        const error = form.querySelector('[data-for="' + k + '"]'); if (error) error.textContent = v;
        const input = form.elements.namedItem(k); if (input && input.setAttribute) {input.setAttribute('aria-invalid','true'); first ||= input;}
      });
      first?.focus();
    }
    form.addEventListener('submit', async e => {
      e.preventDefault(); if (!product?.open || !quantity) return;
      if (refInput && !(await applyRef())) { refInput.focus(); return; }
      const data = Object.fromEntries(new FormData(form)); data.qty = quantity; data.ref = ref;
      const fields = {};
      if ((data.name || '').trim().length < 2) fields.name = 'Nhập họ tên người nhận.';
      if (!/^(\+?84|0)(3|5|7|8|9)\d{8}$/.test((data.phone || '').replace(/[\s.\-()]/g,''))) fields.phone = 'Số điện thoại Việt Nam chưa đúng.';
      if (!(data.email || '').trim()) fields.email = 'Nhập email để nhận xác nhận đơn và mã vận đơn.';
      else if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(data.email.trim())) fields.email = 'Email chưa đúng.';
      if (!data.province) fields.province = 'Chọn tỉnh/thành phố.';
      if ((data.ward || '').trim().length < 2) fields.ward = 'Nhập phường/xã nhận hàng.';
      if ((data.address || '').trim().length < 5) fields.address = 'Nhập số nhà, tên đường.';
      if (!product.payment.includes(data.method)) fields.method = 'Chọn phương thức thanh toán.';
      errors(fields); if (Object.keys(fields).length) return;
      reviewed = {...data, expected_amount: totals().amount};
      ['name','phone','email','note'].forEach(k => $('#review-'+k).textContent = data[k] || 'Không cung cấp');
      $('#review-address').textContent = [data.address, data.ward, data.province].join(', ');
      $('#review-method').textContent = data.method === 'bank' ? 'Chuyển khoản ngân hàng qua VietQR' : 'Ví MoMo';
      $('#review-agree').checked = false; $('#confirm-msg').hidden = true;
      form.hidden = true; $('#review').hidden = false; $('#review').focus();
      $('#review').scrollIntoView({behavior:'smooth',block:'start'});
    });
    $('#edit-order').addEventListener('click', () => {
      if (sending) return; reviewed = null; $('#review').hidden = true; form.hidden = false; form.elements.name.focus();
    });
    $('#confirm-order').addEventListener('click', async () => {
      if (sending || !reviewed) return;
      const msg = $('#confirm-msg'); msg.hidden = false;
      if (!$('#review-agree').checked) {msg.textContent = 'Vui lòng đọc và đồng ý điều khoản trước khi đặt hàng.'; $('#review-agree').focus(); return;}
      sending = true; $('#confirm-order').disabled = true; $('#edit-order').disabled = true;
      msg.textContent = 'Đang tạo đơn, vui lòng chờ…';
      try {
        const r = await fetch('/api/shop/orders', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({...reviewed, agree:true}), signal:AbortSignal.timeout(45000)});
        const body = await r.json();
        if (!r.ok) {
          if (r.status === 422) {if (body.fields?.ref) {ref = ''; storeRef(''); paint();} reviewed = null; $('#review').hidden = true; form.hidden = false; errors(body.fields || {});}
          if (r.status === 409) {reviewed = null; msg.textContent = body.message; const b=document.createElement('button'); b.textContent='Tải lại để kiểm tra giá'; b.onclick=()=>location.reload(); msg.append(' ',b);}
          else msg.textContent = body.message || 'Chưa tạo được thanh toán. Vui lòng liên hệ shop nếu đã chuyển tiền.';
          sending = false; $('#confirm-order').disabled = !reviewed; $('#edit-order').disabled = false; return;
        }
        try {sessionStorage.setItem('pgah-order', body.code); localStorage.removeItem(KEY);} catch (_) {}
        location.href = body.pay_url || '/vi/mua/ket-qua.html?orderId=' + encodeURIComponent(body.code);
      } catch (_) {
        // The server may already have created an order. Do not automatically retry POST.
        msg.textContent = 'Chưa nhận được kết quả tạo đơn. Đừng chuyển tiền hoặc đặt lại ngay; liên hệ 0845 646 648 để shop kiểm tra bằng số điện thoại của bạn.';
        $('#edit-order').disabled = false;
      }
    });
  }
  window.addEventListener('storage', e => {if (e.key === KEY) location.reload();});
})();
