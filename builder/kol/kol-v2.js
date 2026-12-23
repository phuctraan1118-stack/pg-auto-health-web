// KOL pages: sign-up with an estimate, the private dashboard, and "send my link again".
(() => {
  'use strict';
  const $ = s => document.querySelector(s);
  const money = n => new Intl.NumberFormat('vi-VN').format(n) + 'đ';
  const api = (path, data) => fetch('/api/shop/kol/' + path, {method: 'POST', headers: {'Content-Type': 'application/json'},
    body: JSON.stringify(data), signal: AbortSignal.timeout(20000)}).then(async r => ({r, b: await r.json().catch(() => ({}))}));
  const FAILED = 'Chưa gửi được. Kiểm tra kết nối rồi thử lại, hoặc nhắn Zalo 0845 646 648.';

  const range = $('#kol-range');
  if (range) {
    // 331.550đ per kit after the buyer's 5%: 15% for kits 1 to 499 in a year, 20% from kit 500.
    const LOW = 331550 * .15, HIGH = 331550 * .2;
    const draw = () => {
      const n = +range.value, year = n * 12, low = Math.min(year, 499);
      $('#kol-n').textContent = n + ' bộ';
      $('#kol-est').textContent = money(Math.round(n * LOW));
      $('#kol-year').textContent = 'mỗi tháng ở mức 15%. Cả năm khoảng ' + money(Math.round(low * LOW + (year - low) * HIGH))
        + (year > 499 ? ', trong đó từ bộ thứ 500 được 20%.' : '.');
    };
    range.addEventListener('input', draw); draw();
  }

  const form = $('#kol-form');
  if (form) {
    const msg = $('#kol-msg');
    let sending = false;
    form.addEventListener('submit', async e => {
      e.preventDefault(); if (sending) return;
      const data = Object.fromEntries(new FormData(form)); data.agree = !!form.elements.agree.checked;
      form.querySelectorAll('.err').forEach(x => x.textContent = '');
      const fields = {};
      if ((data.name || '').trim().length < 2) fields.name = 'Nhập họ tên.';
      if (!/^(\+?84|0)(3|5|7|8|9)\d{8}$/.test((data.phone || '').replace(/[\s.\-()]/g, ''))) fields.phone = 'Số điện thoại Việt Nam chưa đúng.';
      if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(data.email || '')) fields.email = 'Nhập email để nhận mã và link theo dõi.';
      if ((data.channel || '').trim().length < 4) fields.channel = 'Nhập link kênh hoặc trang bạn dùng để giới thiệu.';
      if (!data.agree) fields.agree = 'Cần đồng ý điều khoản chương trình.';
      const show = f => Object.entries(f).forEach(([k, v]) => { const x = form.querySelector('[data-for="' + k + '"]'); if (x) x.textContent = v; });
      if (Object.keys(fields).length) { show(fields); form.elements[Object.keys(fields)[0]].focus(); return; }
      sending = true; msg.hidden = false; msg.textContent = 'Đang gửi…';
      try {
        const {r, b} = await api('register', data);
        if (r.ok) { form.reset(); msg.textContent = 'Đã nhận đăng ký. Shop sẽ xem xét và báo kết quả qua email hoặc Zalo.'; }
        else if (r.status === 422) { show(b.fields || {}); msg.textContent = 'Vui lòng kiểm tra lại thông tin.'; }
        else msg.textContent = b.message || FAILED;
      } catch (_) { msg.textContent = FAILED; }
      sending = false;
    });
  }

  const dash = $('#kd');
  if (!dash) return;
  const status = $('#kd-status'), again = $('#kd-again');
  const lost = text => { status.hidden = true; $('#kd-why').textContent = text; again.hidden = false; };
  $('#kd-mail').addEventListener('submit', async e => {
    e.preventDefault();
    const said = $('#kd-said'), button = e.target.querySelector('button');
    button.disabled = true; said.textContent = 'Đang gửi…';
    try {
      const {r, b} = await api('link', {email: $('#kd-email').value.trim()});
      said.textContent = r.ok ? 'Nếu email này là của một KOL, link sẽ tới trong vài phút. Nhớ xem cả mục Spam.' : b.message || FAILED;
    } catch (_) { said.textContent = FAILED; }
    button.disabled = false;
  });
  const token = new URLSearchParams(location.hash.slice(1)).get('t') || '';
  addEventListener('hashchange', () => location.reload());
  if (!token) { lost('Trang này mở bằng link riêng của từng KOL. Nhập email bạn đã đăng ký, shop gửi lại link ngay.'); return; }

  const day = s => s ? s.slice(8, 10) + '/' + s.slice(5, 7) : '';
  const full = s => day(s) + '/' + s.slice(0, 4);
  const el = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text !== undefined) x.textContent = text; return x; };
  const copy = (button, text) => button.addEventListener('click', async () => {
    const was = button.textContent;
    try { await navigator.clipboard.writeText(text); button.textContent = 'Đã chép'; }
    catch (_) { $('#kd-link').select(); button.textContent = 'Chưa chép được'; }
    setTimeout(() => { button.textContent = was; }, 1600);
  });

  const drawQr = (canvas, text) => {
    const qr = qrcode(0, 'M'); qr.addData(text); qr.make();
    const n = qr.getModuleCount(), size = 12, edge = 4;
    canvas.width = canvas.height = (n + edge * 2) * size;
    const g = canvas.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, canvas.width, canvas.height); g.fillStyle = '#05080d';
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (qr.isDark(y, x)) g.fillRect((x + edge) * size, (y + edge) * size, size, size);
  };

  const render = d => {
    const pay = day(d.pay_day), s = d.stages, off = d.discount_bps / 100;
    $('#kd-name').textContent = 'Chào ' + d.name;
    $('#kd-sub').textContent = 'Bạn đã bán ' + d.units_year + ' bộ trong năm ' + d.year + '.';
    $('#kd-paused').hidden = d.status !== 'paused';
    $('#kd-when').textContent = s.due[0] ? 'Sẽ nhận vào ngày ' + pay : 'Kỳ trả tiếp theo là ngày ' + pay;
    $('#kd-due').textContent = money(s.due[0]);
    $('#kd-from').textContent = s.due[0] ? s.due[1] + ' bộ đã giao và qua ' + d.hold_days + ' ngày đổi trả' : 'Chưa có đơn nào đủ điều kiện nhận';
    $('#kd-bank').textContent = d.bank ? 'Chuyển vào ' + d.bank : 'Chưa có tài khoản nhận tiền, nhắn Zalo 0845 646 648 để thêm';
    $('#kd-code').textContent = d.code; $('#kd-off').textContent = 'Khách được giảm ' + off + '%';
    $('#kd-link').value = d.link;
    copy($('#kd-copy'), d.link);
    copy($('#kd-caption'), 'Bộ OBD-II ELM327 Bluetooth PG Auto Health. Nhập mã ' + d.code + ' hoặc mua qua link này để được giảm ' + off
      + '%, miễn phí giao hàng: ' + d.link + ' (Nội dung hợp tác quảng cáo)');
    try {
      drawQr($('#kd-qr'), d.link);
      $('#kd-save').addEventListener('click', () => { const a = el('a'); a.href = $('#kd-qr').toDataURL('image/png'); a.download = 'ma-qr-' + d.code + '.png'; a.click(); });
    } catch (_) { $('#kd-qr').hidden = $('#kd-save').hidden = true; }

    const next = d.orders.filter(o => o.state === 'waiting' && o.eligible_on).map(o => o.eligible_on).sort()[0];
    [['Chờ giao xong', s.moving, s.moving[1] + ' bộ khách đã trả tiền'],
     ['Chờ qua ' + d.hold_days + ' ngày đổi trả', s.window, s.window[1] + ' bộ' + (next ? ', sớm nhất ngày ' + day(next) : '')],
     ['Sẽ nhận ngày ' + pay, s.due, s.due[1] + ' bộ'],
     ['Đã nhận', s.paid, d.payouts.length + ' lần chuyển']].forEach(([name, v, note]) => {
      const li = el('li'); li.append(el('span', '', name), el('b', 'figs', money(v[0])), el('small', '', note)); $('#kd-flow').append(li);
    });

    const left = d.tier_unit - 1 - d.units_year, low = d.rate_bps / 100, high = d.rate2_bps / 100;
    $('#kd-tier').textContent = left > 0 ? 'Bán thêm ' + left + ' bộ nữa, các bộ tiếp theo được ' + high + '%' : 'Bạn đang ở mức ' + high + '%';
    $('#kd-bar').style.width = Math.min(100, d.units_year / (d.tier_unit - 1) * 100) + '%';
    $('#kd-now').textContent = d.units_year + ' bộ, đang nhận ' + (left > 0 ? low : high) + '%';
    $('#kd-goal').textContent = 'Từ bộ thứ ' + d.tier_unit + ' trong năm nhận ' + high + '%';

    const look = o => o.state === 'paid' ? ['past', 'Đã nhận'] : o.state === 'eligible' ? ['due', 'Sẽ nhận ngày ' + pay]
      : o.state === 'void' ? ['past', 'Hủy hoặc trả hàng, không tính']
      : o.eligible_on ? ['wait', 'Qua ' + d.hold_days + ' ngày đổi trả vào ' + day(o.eligible_on)] : ['wait', 'Chờ giao xong'];
    const TABS = [['Tất cả', () => true], ['Đang chờ', o => o.state === 'waiting'], ['Sẽ nhận', o => o.state === 'eligible'], ['Đã nhận', o => o.state === 'paid']];
    const list = keep => {
      const rows = d.orders.filter(keep).map(o => {
        const li = el('li'), [cls, text] = look(o), sum = el('span', 'amt figs', money(o.commission));
        sum.append(el('small', '', o.qty + ' bộ'));
        li.append(el('span', 'day mute', full(o.paid_at)), el('span', cls, text), sum); return li;
      });
      $('#kd-orders').replaceChildren(...(rows.length ? rows : [el('li', 'none', d.orders.length ? 'Không có đơn nào ở mục này.' : 'Chưa có đơn nào dùng mã của bạn. Chia sẻ link ở trên để bắt đầu.')]));
    };
    TABS.forEach(([name, keep], i) => {
      const b = el('button', '', name); b.type = 'button'; b.setAttribute('aria-pressed', i === 0);
      b.addEventListener('click', () => { $('#kd-tabs').querySelectorAll('button').forEach(x => x.setAttribute('aria-pressed', x === b)); list(keep); });
      $('#kd-tabs').append(b);
    });
    list(TABS[0][1]);
    $('#kd-payouts').replaceChildren(...(d.payouts.length ? d.payouts.map(p => {
      const li = el('li'); li.append(el('span', 'day mute', full(p.at)), el('span', '', p.note || 'Hoa hồng'), el('span', 'amt figs', money(p.amount))); return li;
    }) : [el('li', 'none', 'Chưa có lần chuyển nào.')]));
    status.hidden = true; dash.hidden = false;
  };

  fetch('/api/shop/kol/me', {headers: {'X-KOL-Token': token}, cache: 'no-store'}).then(async r => {
    if (r.status === 404) return lost('Link này không còn mở được. Nhập email bạn đã đăng ký, shop gửi lại link ngay.');
    if (!r.ok) throw Error();
    render(await r.json());
  }).catch(() => { status.hidden = false; status.textContent = 'Chưa tải được dữ liệu. Vui lòng thử lại sau.'; });
})();
