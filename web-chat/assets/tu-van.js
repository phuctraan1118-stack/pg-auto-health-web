/* PG Auto Health: khung chat tư vấn và đặt hàng trên các trang tiếng Việt.
   Câu hỏi đi tới /api/tu-van/chat. Phiếu đặt hàng đi thẳng tới /api/shop/orders, không qua bot; đơn chỉ được
   duyệt khi hệ thống thanh toán báo đã nhận đủ tiền. Hội thoại lưu trong sessionStorage, thông tin nhận hàng thì không lưu. */
(() => {
  'use strict';
  const d = document, root = d.documentElement, KEY = 'pgah-tu-van', REF = 'pgah-ref-v1', TEL = '0965 000 068';
  if (d.querySelector('.tv-b') || !d.body) return;
  const PROVINCES = 'An Giang|Bắc Ninh|Cà Mau|Cao Bằng|Cần Thơ|Đà Nẵng|Đắk Lắk|Điện Biên|Đồng Nai|Đồng Tháp|Gia Lai|Hà Nội|Hà Tĩnh|Hải Phòng|Huế|Hưng Yên|Khánh Hòa|Lai Châu|Lạng Sơn|Lào Cai|Lâm Đồng|Nghệ An|Ninh Bình|Phú Thọ|Quảng Ngãi|Quảng Ninh|Quảng Trị|Sơn La|Tây Ninh|Thái Nguyên|Thanh Hóa|TP. Hồ Chí Minh|Tuyên Quang|Vĩnh Long'.split('|');
  const HELLO = 'Chào anh/chị, em là trợ lý AI của PG Auto Health. Em tư vấn bộ OBD, ứng dụng, kiểm tra xe có dùng được không và lên đơn ngay tại đây.';
  const QUICK = ['Xe của tôi có dùng được không?', 'Bộ OBD này đọc được những gì?', 'Bảo hành và đổi trả thế nào?', 'Kiểm tra đơn hàng của tôi'];
  const ICON = {
    chat: '<path d="M4 5.5h16v11H11l-4.5 3.5v-3.5H4z"/><path d="M8.5 11h.01M12 11h.01M15.5 11h.01"/>', close: '<path d="M6 6l12 12M18 6 6 18"/>', send: '<path d="M12 19V5M6 11l6-6 6 6"/>',
    phone: '<path d="M6.6 3.5 9 4l1.2 3.6-2 1.8a12 12 0 0 0 6.4 6.4l1.8-2L20 15l.5 2.4c.2 1.6-1 3-2.6 3A14.4 14.4 0 0 1 3.6 6.1c0-1.6 1.4-2.8 3-2.6z"/>', fresh: '<path d="M19.5 12a7.5 7.5 0 1 1-2.200-5.300L20 9M20 4.5V9h-4.5"/>'
  };
  const ZALO = '<svg class="tv-zl" viewBox="0 0 24 24" aria-hidden="true"><path d="M12.49 10.2722v-.4496h1.3467v6.3218h-.7704a.576.576 0 01-.5763-.5729l-.0006.0005a3.273 3.273 0 01-1.9372.6321c-1.8138 0-3.2844-1.4697-3.2844-3.2823 0-1.8125 1.4706-3.2822 3.2844-3.2822a3.273 3.273 0 011.9372.6321l.0006.0005zM6.9188 7.7896v.205c0 .3823-.051.6944-.2995 1.0605l-.03.0343c-.0542.0615-.1815.206-.2421.2843L2.024 14.8h4.8948v.7682a.5764.5764 0 01-.5767.5761H0v-.3622c0-.4436.1102-.6414.2495-.8476L4.8582 9.23H.1922V7.7896h6.7266zm8.5513 8.3548a.4805.4805 0 01-.4803-.4798v-7.875h1.4416v8.3548H15.47zM20.6934 9.6C22.52 9.6 24 11.0807 24 12.9044c0 1.8252-1.4801 3.306-3.3066 3.306-1.8264 0-3.3066-1.4808-3.3066-3.306 0-1.8237 1.4802-3.3044 3.3066-3.3044zm-10.1412 5.253c1.0675 0 1.9324-.8645 1.9324-1.9312 0-1.065-.865-1.9295-1.9324-1.9295s-1.9324.8644-1.9324 1.9295c0 1.0667.865 1.9312 1.9324 1.9312zm10.1412-.0033c1.0737 0 1.945-.8707 1.945-1.9453 0-1.073-.8713-1.9436-1.945-1.9436-1.0753 0-1.945.8706-1.945 1.9436 0 1.0746.8697 1.9453 1.945 1.9453z"/></svg>';
  const svg = name => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${ICON[name]}</svg>`;
  const money = n => new Intl.NumberFormat('vi-VN').format(n) + 'đ';
  const fold = s => String(s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[đĐ]/g, 'd').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
  const code = v => String(v || '').toUpperCase().replace(/[^A-Z0-9]/g, '').slice(0, 16);
  function el(tag, props = {}, ...kids) {
    const n = d.createElement(tag);
    for (const [k, v] of Object.entries(props)) k in n ? n[k] = v : n.setAttribute(k, v);
    n.append(...kids.filter(k => k != null));
    return n;
  }
  async function api(url, body, wait = 100000) {
    const r = await fetch(url, {cache: 'no-store', signal: AbortSignal.timeout(wait), ...(body && {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify(body)})});
    return [r.status, await r.json()];
  }

  let state = {phien: '', tin: [], don: '', mo: false};
  try { const s = JSON.parse(sessionStorage.getItem(KEY)); if (s && Array.isArray(s.tin)) state = {...state, ...s}; } catch (_) {}
  const save = () => { try { sessionStorage.setItem(KEY, JSON.stringify({...state, tin: state.tin.slice(-60)})); } catch (_) {} };
  const seen = {phone: '', email: ''};             // khách tự viết trong tin thì điền sẵn vào phiếu, chỉ giữ trong trang này
  let product = null, waiting = false, formCard = null, pollId = 0, started = false;

  /* ---------- khung */
  const button = el('button', {className: 'tv-b', type: 'button', innerHTML: svg('chat')});
  button.setAttribute('aria-label', 'Mở khung chat tư vấn và đặt hàng');
  button.setAttribute('aria-haspopup', 'dialog');
  const panel = el('section', {className: 'tv-p', hidden: true});
  panel.setAttribute('role', 'dialog'); panel.setAttribute('aria-label', 'Tư vấn PG Auto Health');
  panel.innerHTML = `<header class="tv-h"><img src="/assets/img/pg-auto-health-app-v5.png" alt="" width="42" height="42"><div><strong>Tư vấn PG Auto Health</strong><small>Trợ lý AI, trả lời cả ngày</small></div>
    <a class="tv-x" href="tel:+84965000068" aria-label="Gọi ${TEL}">${svg('phone')}</a><button class="tv-x" type="button" data-new aria-label="Bắt đầu lại hội thoại">${svg('fresh')}</button><button class="tv-x" type="button" data-close aria-label="Đóng khung chat">${svg('close')}</button></header>
    <a class="tv-z" href="https://zalo.me/0845646648" target="_blank" rel="noopener">${ZALO}<span><b>Gặp nhân viên tư vấn qua Zalo</b><small>0845 646 648</small></span></a>
    <div class="tv-l" role="log" aria-live="polite" tabindex="-1"></div>
    <form class="tv-w"><textarea rows="1" maxlength="1000" placeholder="Nhập câu hỏi" aria-label="Nhập câu hỏi"></textarea><button type="submit" aria-label="Gửi" disabled>${svg('send')}</button></form>
    <p class="tv-foot">Trợ lý AI có thể nhầm. <a href="/vi/chinh-sach/bao-mat.html" target="_blank" rel="noopener">Chính sách bảo mật</a></p>`;
  const $ = s => panel.querySelector(s), log = $('.tv-l'), input = $('.tv-w textarea'), send = $('.tv-w button');
  const toEnd = () => { log.scrollTop = log.scrollHeight; };
  const show = (node, top) => { log.append(node); top ? log.scrollTop = node.offsetTop - log.offsetTop - 12 : toEnd(); return node; };

  function linked(text) {
    const out = d.createDocumentFragment(); let at = 0;
    for (const m of text.matchAll(/https?:\/\/[^\s<>"]+/g)) {
      const url = m[0].replace(/[.,;:!?)\]]+$/, '');
      let u; try { u = new URL(url); } catch (_) { continue; }
      if (!/(^|\.)(pgautohealth\.com|apps\.apple\.com|play\.google\.com|zalo\.me)$/.test(u.hostname)) continue;
      const mine = u.hostname === location.hostname;
      out.append(text.slice(at, m.index), el('a', {href: url, textContent: u.hostname + (u.pathname.length > 1 ? u.pathname : ''), ...(!mine && {target: '_blank', rel: 'noopener'})}));
      at = m.index + url.length;
    }
    out.append(text.slice(at));
    return out;
  }
  const bubble = (who, text) => el('div', {className: 'tv-m ' + who}, who === 'bot' ? linked(text) : text);
  function add(who, text) { state.tin.push([who, text]); save(); return show(bubble(who, text)); }

  /* ---------- lời chào */
  async function loadProduct() {
    if (product) return product;
    const [status, body] = await api('/api/shop/product', null, 15000);
    if (status !== 200 || !Number.isInteger(body.price)) throw Error();
    return product = body;
  }
  function welcome() {
    show(bubble('bot', HELLO));
    const card = el('div', {className: 'tv-c'}); card.innerHTML = '<div class="tv-sp"><img src="/assets/img/shop/elm327-01-cover-480.webp" alt="Bộ OBD-II ELM327 PG Auto Health" width="92" height="92"><div><h3>Bộ OBD-II ELM327 PG Auto Health</h3><b hidden></b><p>Đã gồm VAT, miễn phí giao hàng</p></div></div>';
    card.append(el('button', {className: 'tv-go', type: 'button', textContent: 'Đặt mua ngay', onclick: () => openForm({})}));
    show(card);
    loadProduct().then(p => { const b = card.querySelector('b'); b.textContent = money(p.price); b.hidden = false; }).catch(() => {});
    const quick = el('div', {className: 'tv-q'}, ...QUICK.map(q => el('button', {type: 'button', textContent: q, onclick: () => ask(q)})));
    show(quick, false); log.scrollTop = 0;
  }
  function start() {
    if (started) return; started = true;
    welcome();
    for (const [who, text] of state.tin) show(bubble(who, text));
    if (state.don) resume();
  }

  /* ---------- hỏi đáp */
  async function ask(text) {
    text = text.trim(); if (!text || waiting) return;
    seen.phone = (text.match(/(?:\+?84|0)(?:[\s.\-]?\d){9}(?!\d)/) || [seen.phone])[0]; seen.email = (text.match(/[^\s@<>()]+@[^\s@<>()]+\.[A-Za-z]{2,}/) || [seen.email])[0];
    log.querySelector('.tv-q')?.remove();
    add('khach', text); waiting = true; ready();
    const dots = show(el('div', {className: 'tv-m bot tv-d', innerHTML: '<i></i><i></i><i></i>'})); dots.setAttribute('aria-label', 'Đang trả lời');
    let body;
    try { [, body] = await api('/api/tu-van/chat', {phien: state.phien, tin: text, don: state.don}); }
    catch (_) { body = {loi: 'Mạng đang chập chờn nên em chưa trả lời được. Anh/chị thử gửi lại giúp em.', lien_he: true}; }
    dots.remove(); waiting = false; ready();
    if (body.phien) state.phien = body.phien;
    if (body.tra_loi) add('bot', body.tra_loi); else show(bubble('bot', body.loi || 'Em chưa trả lời được, anh/chị thử lại giúp em.'));
    if (body.phieu) openForm(body.phieu);
    if (body.lien_he) contact();
  }
  function contact() {
    log.querySelector('.tv-ct')?.remove();
    const card = el('form', {className: 'tv-c tv-ct', noValidate: true});
    card.innerHTML = `<h3>Gặp nhân viên shop</h3><p>Làm việc 8:00–17:30, thứ Hai đến thứ Bảy.</p><a class="tv-go" href="tel:+84965000068">Gọi ${TEL}</a><a class="tv-go zalo" href="https://zalo.me/0845646648" target="_blank" rel="noopener">${ZALO}Chat Zalo với nhân viên</a><div class="tv-f"><label><span>Hoặc để lại số, shop gọi lại</span><input name="sdt" type="tel" inputmode="tel" autocomplete="tel" maxlength="20"><small class="tv-e" role="alert"></small></label></div><button class="tv-go line" type="submit">Nhờ shop gọi lại</button>`;
    card.sdt.value = seen.phone;
    card.addEventListener('submit', async e => {
      e.preventDefault(); const b = card.querySelector('button'), err = card.querySelector('.tv-e'); b.disabled = true; err.textContent = '';
      try {
        const [status, body] = await api('/api/tu-van/goi-lai', {phien: state.phien, sdt: card.sdt.value}, 30000);
        if (status !== 200) throw Error(body.loi);
        state.phien = body.phien; card.remove(); add('bot', 'Shop đã nhận số của anh/chị và sẽ gọi lại trong giờ làm việc.');
      } catch (x) { err.textContent = x.name === 'Error' && x.message || `Chưa gửi được. Anh/chị gọi ${TEL} giúp em.`; b.disabled = false; }
    });
    show(card);
  }

  /* ---------- phiếu đặt hàng: điền, kiểm tra lại, xác nhận */
  const totals = (qty, bps) => {                  // cùng cách tính với trang thanh toán; máy chủ kiểm tra lại tổng tiền
    const p = product, sub = p.price * qty, off = Math.floor((sub * bps + 5000) / 10000), net = sub - off, r = p.vat_rate_bps;
    const vat = p.price_includes_vat ? Math.floor((net * r + Math.floor((10000 + r) / 2)) / (10000 + r)) : Math.floor((net * r + 5000) / 10000);
    return {sub, off, vat, amount: net + (p.price_includes_vat ? 0 : vat) + p.shipping_fee};
  };
  const rows = (list, cls = '') => { const dl = el('dl', {className: 'tv-t ' + cls}); for (const [k, v, c] of list) if (v != null) { const dt = el('dt'), dd = el('dd'); dt.textContent = k; dd.append(...[].concat(v)); dl.append(el('div', {className: c || ''}, dt, dd)); } return dl; };
  const sumRows = (qty, ref, t) => [['Tiền hàng', `${qty} × ${money(product.price)}`], ['Mã ' + ref, t.off ? '-' + money(t.off) : null], [`${product.price_includes_vat ? 'Trong đó ' : ''}VAT ${product.vat_rate_bps / 100}%`, money(t.vat)], ['Giao hàng', product.shipping_fee ? money(product.shipping_fee) : 'Miễn phí'], ['Tổng thanh toán', money(t.amount), 'tv-sum']];

  async function openForm(pre) {
    log.querySelector('.tv-q')?.remove();
    try { await loadProduct(); } catch (_) { show(bubble('bot', 'Em chưa tải được giá và cách thanh toán. Anh/chị thử lại sau ít giây giúp em.')); return; }
    if (!product.open) { show(bubble('bot', `Cửa hàng đang tạm ngừng nhận đơn online. Anh/chị gọi ${TEL} giúp em.`)); return; }
    const old = formCard && formCard.isConnected ? Object.fromEntries(new FormData(formCard.querySelector('form'))) : {};
    formCard?.remove();
    let qty = Math.min(Math.max(pre.so_bo || +old.qty || 1, 1), product.max_qty), ref = '', reviewed = null, sending = false, savedRef = '';
    try { const r = JSON.parse(localStorage.getItem(REF)); if (r && r.exp > Date.now()) savedRef = code(r.code); } catch (_) {}
    const card = formCard = el('div', {className: 'tv-c'});
    const both = product.payment.length > 1;
    card.innerHTML = `<form novalidate><h3>Phiếu đặt hàng</h3><p>Bộ OBD-II ELM327 Bluetooth PG Auto Health</p>
      <div class="tv-n"><span>Số lượng (bộ)</span><div><button type="button" data-step="-1" aria-label="Bớt một bộ">−</button><output></output><button type="button" data-step="1" aria-label="Thêm một bộ">+</button></div></div><input type="hidden" name="qty">
      <div class="tv-f"><label><span>Họ tên người nhận</span><input name="name" autocomplete="name" maxlength="80"><small class="tv-e"></small></label>
      <label><span>Số điện thoại</span><input name="phone" type="tel" inputmode="tel" autocomplete="tel" maxlength="20"><small class="tv-e"></small></label>
      <label><span>Email nhận xác nhận đơn và mã vận đơn</span><input name="email" type="email" autocomplete="email" maxlength="254"><small class="tv-e"></small></label>
      <label class="half"><span>Tỉnh/Thành phố</span><select name="province" autocomplete="address-level1"><option value="">Chọn</option>${PROVINCES.map(p => `<option>${p}</option>`).join('')}</select><small class="tv-e"></small></label>
      <label class="half"><span>Phường/Xã</span><input name="ward" autocomplete="address-level3" maxlength="80"><small class="tv-e"></small></label>
      <label><span>Số nhà, tên đường</span><input name="address" autocomplete="street-address" maxlength="200"><small class="tv-e"></small></label>
      <label><span>Ghi chú (không bắt buộc)</span><textarea name="note" maxlength="500"></textarea></label>
      <label><span>Mã giới thiệu (không bắt buộc)</span><input name="ref" autocomplete="off" autocapitalize="characters" spellcheck="false" maxlength="16"><small class="tv-e"></small></label>
      <fieldset${both ? '' : ' hidden'}><legend>Thanh toán trước khi giao</legend>
      ${product.payment.includes('bank') ? '<label class="tv-r"><input type="radio" name="method" value="bank"><span>Chuyển khoản VietQR<small>Quét mã ngay tại đây, xác nhận tự động</small></span></label>' : ''}
      ${product.payment.includes('momo') ? '<label class="tv-r"><input type="radio" name="method" value="momo"><span>Ví MoMo<small>Mở trang MoMo để thanh toán</small></span></label>' : ''}</fieldset>
      <label class="tv-hp" aria-hidden="true">Website<input name="website" tabindex="-1" autocomplete="off"></label></div>
      <div data-sum></div><button class="tv-go" type="submit">Kiểm tra đơn hàng</button></form><div data-review hidden></div>`;
    const form = card.querySelector('form'), f = form.elements, review = card.querySelector('[data-review]');
    const t = pre.tinh ? fold(pre.tinh).replace(/^(tinh|thanh pho|tp) /, '') : '';
    const province = t && (/^(hcm|tphcm|sai gon|ho chi minh)$/.test(t) ? 'TP. Hồ Chí Minh' : PROVINCES.find(p => fold(p) === t));
    const values = {name: pre.ten || old.name, phone: old.phone || seen.phone, email: old.email || seen.email, province: province || old.province, ward: pre.xa || old.ward, address: pre.dia_chi || old.address, note: old.note, ref: pre.ma || old.ref || savedRef};
    for (const [k, v] of Object.entries(values)) if (v) f[k].value = v;
    (form.querySelector(`[name=method][value="${old.method}"]`) || form.querySelector('[name=method]')).checked = true;
    const paint = () => { f.qty.value = qty; form.querySelector('output').textContent = qty; form.querySelector('[data-sum]').replaceChildren(rows(sumRows(qty, ref, totals(qty, ref ? product.kol_discount_bps || 0 : 0)))); };
    form.querySelectorAll('[data-step]').forEach(b => b.onclick = () => { qty = Math.min(Math.max(qty + +b.dataset.step, 1), product.max_qty); paint(); });
    const errors = fields => {
      let first; form.querySelectorAll('.tv-e').forEach(e => e.textContent = ''); form.querySelectorAll('[aria-invalid]').forEach(e => e.removeAttribute('aria-invalid'));
      for (const [k, v] of Object.entries(fields)) { const n = f[k]; if (!n || !n.closest) continue; n.setAttribute('aria-invalid', 'true'); const e = n.closest('label').querySelector('.tv-e'); if (e) e.textContent = v; first ||= n; }
      first?.focus(); return !!first;
    };
    async function applyRef() {
      const c = f.ref.value = code(f.ref.value); if (c === ref) return ''; ref = ''; paint(); if (!c) return '';
      try { const [status, body] = await api('/api/shop/kol/check?code=' + encodeURIComponent(c), null, 10000); if (status === 200 && body.valid === true) { ref = c; paint(); return ''; } if (status === 404 || status === 200) return 'Mã giới thiệu không đúng hoặc đã ngừng áp dụng.'; } catch (_) {}
      return 'Chưa kiểm tra được mã, vui lòng thử lại.';
    }
    f.ref.addEventListener('change', async () => { const e = await applyRef(); f.ref.closest('label').querySelector('.tv-e').textContent = e; });
    form.addEventListener('submit', async e => {
      e.preventDefault(); const go = form.querySelector('.tv-go'); if (go.disabled) return; go.disabled = true;
      const refError = await applyRef(); go.disabled = false;
      const v = Object.fromEntries(new FormData(form)), bad = {};
      for (const k in v) v[k] = v[k].trim();
      if (v.name.length < 2) bad.name = 'Nhập họ tên người nhận.';
      if (!/^(\+?84|0)(3|5|7|8|9)\d{8}$/.test(v.phone.replace(/[\s.\-()]/g, ''))) bad.phone = 'Số điện thoại Việt Nam chưa đúng.';
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(v.email)) bad.email = v.email ? 'Email chưa đúng.' : 'Nhập email để nhận xác nhận đơn.';
      if (!v.province) bad.province = 'Chọn tỉnh/thành phố.';
      if (v.ward.length < 2) bad.ward = 'Nhập phường/xã.';
      if (v.address.length < 5) bad.address = 'Nhập số nhà, tên đường.';
      if (refError) bad.ref = refError;
      if (errors(bad)) return;
      reviewed = {...v, qty, ref, expected_amount: totals(qty, ref ? product.kol_discount_bps || 0 : 0).amount};
      const tick = el('input', {type: 'checkbox'}), msg = el('small', {className: 'tv-e'}); msg.setAttribute('role', 'alert');
      const agree = el('label', {className: 'tv-a'}, tick, el('span', {innerHTML: 'Tôi đã kiểm tra đơn và đồng ý <a href="/vi/chinh-sach/dieu-kien-giao-dich-chung.html" target="_blank" rel="noopener">điều kiện giao dịch chung</a>, <a href="/vi/chinh-sach-ban-hang.html" target="_blank" rel="noopener">chính sách bán hàng</a> và <a href="/vi/chinh-sach/bao-mat.html" target="_blank" rel="noopener">bảo mật thông tin</a>.'}));
      const ok = el('button', {className: 'tv-go', type: 'button', textContent: 'Xác nhận đặt hàng'}), edit = el('button', {className: 'tv-go line', type: 'button', textContent: 'Sửa thông tin'});
      review.replaceChildren(el('h3', {textContent: 'Kiểm tra và xác nhận'}), rows([['Người nhận', v.name], ['Điện thoại', v.phone], ['Email', v.email], ['Địa chỉ', [v.address, v.ward, v.province].join(', ')], ['Ghi chú', v.note || null], ['Thanh toán', v.method === 'bank' ? 'Chuyển khoản VietQR' : 'Ví MoMo']]),
        rows(sumRows(qty, ref, totals(qty, ref ? product.kol_discount_bps || 0 : 0))), agree, msg, ok, edit);
      form.hidden = true; review.hidden = false; log.scrollTop = card.offsetTop - log.offsetTop - 12;
      edit.onclick = () => { if (sending) return; review.hidden = true; form.hidden = false; };
      ok.onclick = async () => {
        if (sending) return;
        if (!tick.checked) { msg.textContent = 'Vui lòng đọc và đồng ý điều khoản trước khi đặt hàng.'; tick.focus(); return; }
        sending = ok.disabled = edit.disabled = true; msg.textContent = ''; ok.textContent = 'Đang tạo đơn…';
        const again = text => { sending = ok.disabled = edit.disabled = false; ok.textContent = 'Xác nhận đặt hàng'; msg.textContent = text; };
        let status, body;
        try { [status, body] = await api('/api/shop/orders', {...reviewed, agree: true}, 45000); }
        catch (_) {     // đơn có thể đã được tạo, nên không tự gửi lại
          ok.remove(); edit.remove(); msg.textContent = `Chưa nhận được kết quả tạo đơn. Đừng chuyển tiền hoặc đặt lại ngay, anh/chị gọi ${TEL} để shop kiểm tra.`; return;
        }
        if (status === 201) { state.don = body.code; state.pay = body.pay_url || ''; card.remove(); formCard = null; add('bot', `Em đã ghi nhận đơn ${body.code}, đang chờ thanh toán. Đơn được duyệt ngay khi hệ thống nhận đủ tiền.`); payment({status: 'pending', ...body}); return; }
        if (status === 422) { again(''); review.hidden = true; form.hidden = false; if (body.fields?.ref) { ref = ''; paint(); } errors(body.fields || {}); return; }
        if (status === 409) { product = null; again(body.message); ok.remove(); edit.textContent = 'Cập nhật giá mới'; edit.onclick = () => openForm({}); return; }
        if (status === 502 && product.payment.includes('bank')) { again('MoMo chưa tạo được thanh toán. Anh/chị bấm Sửa thông tin và chọn Chuyển khoản VietQR giúp em.'); form.querySelector('[value=bank]').checked = true; ok.remove(); return; }
        again(body.message || 'Chưa tạo được đơn. Vui lòng thử lại.');
      };
    });
    paint(); show(card, true);
    if (values.ref) applyRef().then(e => { f.ref.closest('label').querySelector('.tv-e').textContent = e; });
  }

  /* ---------- thanh toán: chỉ máy chủ mới nói được đơn đã trả tiền */
  function copyRow(text, shown = text) {
    const b = el('button', {type: 'button', textContent: 'Chép'}); b.setAttribute('aria-label', 'Chép ' + shown);
    b.onclick = async () => { try { await navigator.clipboard.writeText(text); b.textContent = 'Đã chép'; setTimeout(() => b.textContent = 'Chép', 1600); } catch (_) {} };
    return [shown, b];
  }
  function payment(o) {
    log.querySelector('.tv-pay')?.remove();
    const card = el('div', {className: 'tv-c tv-pay'}), head = el('div', {className: 'tv-s', textContent: 'Chờ thanh toán'}); head.setAttribute('role', 'status');
    card.append(head);
    if (o.bank) {
      const img = el('img', {className: 'tv-qr', alt: 'Mã VietQR để chuyển khoản đơn ' + o.code, width: 216}); img.onload = () => { if (log.scrollHeight - log.scrollTop - log.clientHeight < 300) card.scrollIntoView({block: 'nearest'}); }; img.src = o.bank.qr_url;
      card.append(img, rows([['Ngân hàng', o.bank.name], ['Số tài khoản', copyRow(o.bank.account)], ['Chủ tài khoản', o.bank.holder || null], ['Số tiền', copyRow(String(o.amount), money(o.amount))], ['Nội dung', copyRow(o.bank.content)]], 'pay'));
      card.append(el('p', {textContent: 'Giữ nguyên số tiền và nội dung. Hệ thống thường xác nhận trong vài phút, anh/chị cứ để khung này mở.'}));
    } else {
      card.append(rows([['Mã đơn', o.code], ['Số tiền', money(o.amount), 'tv-sum']]));
      if (o.pay_url && /^https:\/\//.test(o.pay_url)) card.append(el('a', {className: 'tv-go', href: o.pay_url, target: '_blank', rel: 'noopener', textContent: 'Thanh toán bằng MoMo'}));
      card.append(el('p', {textContent: 'Thanh toán xong, trạng thái ở đây tự cập nhật.'}));
    }
    show(card, true); follow(o.code, card, head);
  }
  function settled(o, card) {
    const paid = o.status === 'paid';
    card.replaceChildren(el('div', {className: 'tv-s ' + (paid ? 'ok' : 'bad'), textContent: paid ? 'Đã nhận thanh toán, đơn đã duyệt' : 'Thanh toán chưa thành công'}), rows([['Mã đơn', o.code], ['Số lượng', o.qty + ' bộ'], ['Tổng tiền', money(o.amount), 'tv-sum']]),
      el('p', {textContent: paid ? 'Shop gửi xác nhận qua email và giao hàng trong 2–5 ngày làm việc. Anh/chị giữ mã đơn để tra cứu.' : `Đơn này chưa được duyệt. Nếu đã bị trừ tiền, anh/chị đừng thanh toán lại mà gọi ${TEL}.`}));
    if (!paid) card.append(el('button', {className: 'tv-go', type: 'button', textContent: 'Đặt lại đơn', onclick: () => { state.don = ''; save(); openForm({so_bo: o.qty}); }}));
  }
  function follow(order, card, head) {
    clearTimeout(pollId); const began = Date.now();
    const next = () => { const age = Date.now() - began; if (age > 2 * 3600e3) { head.textContent = 'Chờ thanh toán. Tải lại trang để kiểm tra.'; return; } pollId = setTimeout(look, d.hidden ? 20000 : age < 600e3 ? 4000 : 15000); };
    const look = async () => {
      if (!card.isConnected || state.don !== order) return;
      try {
        const [status, o] = await api('/api/shop/orders/' + encodeURIComponent(order), null, 15000);
        if (status === 200 && o.status !== 'pending') { settled(o, card); if (o.status === 'paid') { add('bot', `Shop đã nhận đủ tiền, đơn ${order} đã được duyệt. Cảm ơn anh/chị!`); if (panel.hidden) dot(true); } toEnd(); return; }
      } catch (_) {}
      next();
    };
    next();
  }
  async function resume() {
    try {
      const [status, o] = await api('/api/shop/orders/' + encodeURIComponent(state.don), null, 15000);
      if (status !== 200) return;
      if (o.status === 'pending') payment({...o, pay_url: state.pay}); else { const card = el('div', {className: 'tv-c tv-pay'}); settled(o, card); show(card); }
    } catch (_) {}
  }

  /* ---------- mở, đóng, gõ */
  const small = matchMedia('(max-width: 600px)');
  const dot = on => { button.querySelector('i')?.remove(); if (on) button.append(el('i')); };
  const ready = () => { send.disabled = waiting || !input.value.trim(); };
  function fit() { const v = window.visualViewport; if (panel.hidden || !v || !small.matches) { panel.style.height = panel.style.top = panel.style.bottom = ''; return; } panel.style.height = v.height + 'px'; panel.style.top = v.offsetTop + 'px'; panel.style.bottom = 'auto'; }
  function open(on, focus = true) {
    hi?.remove(); panel.hidden = !on; root.classList.toggle('pgchat-open', on); state.mo = on; save(); dot(false); fit();
    if (on) { const first = !started; start(); if (state.tin.length && first) toEnd(); if (focus && !small.matches) input.focus(); else if (focus) log.focus({preventScroll: true}); }
    else if (focus) button.focus({preventScroll: true});
  }
  button.onclick = () => open(true); $('[data-close]').onclick = () => open(false);
  let sure = 0;
  $('[data-new]').onclick = e => {
    const b = e.currentTarget;
    if (state.don && log.querySelector('.tv-pay .tv-s:not(.ok):not(.bad)') && Date.now() - sure > 8000) { sure = Date.now(); show(bubble('bot', `Đơn ${state.don} đang chờ thanh toán. Bấm nút bắt đầu lại một lần nữa nếu anh/chị muốn đóng phiếu thanh toán này.`)); return; }
    if (waiting) return;
    clearTimeout(pollId); state = {phien: '', tin: [], don: '', mo: true}; save(); seen.phone = seen.email = ''; formCard = null; log.replaceChildren(); welcome(); b.blur();
  };
  panel.addEventListener('keydown', e => { if (e.key === 'Escape') open(false); });
  const grow = () => { input.style.height = '44px'; input.style.height = Math.min(input.scrollHeight, 120) + 'px'; ready(); };
  input.addEventListener('input', grow);
  input.addEventListener('keydown', e => { if (e.key === 'Enter' && !e.shiftKey && !e.isComposing) { e.preventDefault(); $('.tv-w').requestSubmit(); } });
  $('.tv-w').addEventListener('submit', e => { e.preventDefault(); if (waiting || !input.value.trim()) return; const text = input.value; input.value = ''; grow(); ask(text); });
  window.visualViewport?.addEventListener('resize', fit); window.visualViewport?.addEventListener('scroll', fit); small.addEventListener('change', fit);

  /* màn hẹp: nút nhường chỗ khi khách cuộn xuống hoặc đang gõ */
  const narrow = matchMedia('(max-width: 1023px)'); let lastY = scrollY, idle = 0, typing = false;
  addEventListener('scroll', () => { const y = scrollY; if (Math.abs(y - lastY) > 6) { button.classList.toggle('away', narrow.matches && y > lastY && y > 200); lastY = y; } clearTimeout(idle); idle = setTimeout(() => button.classList.toggle('away', narrow.matches && typing), 450); }, {passive: true});
  const field = e => e.target.matches?.('main input:not([type=checkbox]):not([type=radio]), main textarea, main select');
  d.addEventListener('focusin', e => { if (field(e)) { typing = true; button.classList.toggle('away', narrow.matches); } }); d.addEventListener('focusout', e => { if (field(e)) { typing = false; button.classList.remove('away'); } });

  let hi = null;
  function greet() {
    if (d.hidden || !panel.hidden || !matchMedia('(min-width: 1024px)').matches) return;
    try { if (sessionStorage.getItem(KEY + '-hi')) return; sessionStorage.setItem(KEY + '-hi', '1'); } catch (_) { return; }
    hi = el('div', {className: 'tv-hi'}, el('button', {type: 'button', innerHTML: '<b>Xe của anh/chị có dùng được không?</b>Em kiểm tra và lên đơn ngay tại đây.', onclick: () => open(true)}), el('button', {type: 'button', innerHTML: svg('close').replace('<svg', '<svg width="16" height="16"'), onclick: () => hi.remove()}));
    hi.lastChild.setAttribute('aria-label', 'Đóng lời chào'); d.body.append(hi); setTimeout(() => hi.remove(), 14000);
  }

  api('/api/tu-van/trang-thai', null, 10000).then(([status, body]) => {
    if (status !== 200 || !body.bat) return;
    const css = el('link', {rel: 'stylesheet', href: '/assets/tu-van.css?v=20261224b'});
    css.onload = () => {
      d.body.append(button, panel); root.classList.add('pgchat');
      if (state.mo && !small.matches) open(true, false); else if (state.don) { start(); }
      if (!/gio-hang|thanh-toan|ket-qua|\/kol\//.test(location.pathname)) setTimeout(greet, 6000);
      d.querySelectorAll('[data-tu-van]').forEach(b => b.addEventListener('click', () => open(true)));
    };
    d.head.append(css);
  }).catch(() => {});
})();
