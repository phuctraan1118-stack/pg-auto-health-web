/* PG Auto Health: nút Zalo gặp nhân viên và nút gọi điện thả nổi trên mọi trang.
   Đổi số: sửa TEL, SO (gọi) và ZALO, ZSO (Zalo của nhân viên tư vấn, không phải OA có bot) ngay dưới đây.
   Khung chat của bot tư vấn dùng chung góc này: thẻ <html> có lớp pgchat thì nút gọi nằm trên nút chat,
   có lớp pgchat-open (khung chat đang mở) thì nút gọi ẩn. */
(function () {
  var TEL = '+84965000068', SO = '0965 000 068', ZALO = 'https://zalo.me/0845646648', ZSO = '0845 646 648';
  var d = document, root = d.documentElement;
  if (d.querySelector('.lh') || !d.body) return;
  var T = { vi: 'Gọi hỗ trợ', en: 'Call support', es: 'Llamar a soporte', pt: 'Ligar para o suporte', fr: 'Appeler le support', de: 'Support anrufen', id: 'Telepon bantuan', th: 'โทรหาฝ่ายช่วยเหลือ', km: 'ហៅជំនួយ', hi: 'सहायता कॉल करें', ar: 'اتصل بالدعم', ja: 'サポートに電話', ko: '고객지원 전화', zh: '致電客服' };
  var Z = { vi: 'Nhân viên tư vấn qua Zalo', en: 'Chat on Zalo', es: 'Chat por Zalo', pt: 'Chat no Zalo', fr: 'Chat Zalo', de: 'Zalo-Chat', id: 'Chat Zalo', th: 'แชต Zalo', km: 'ជជែក Zalo', hi: 'Zalo चैट', ar: 'دردشة Zalo', ja: 'Zaloでチャット', ko: 'Zalo 채팅', zh: 'Zalo 聊天' };
  var lang = (root.lang || 'vi').slice(0, 2), t = T[lang] || T.en, tz = Z[lang] || Z.en;
  var LOGO = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12.49 10.2722v-.4496h1.3467v6.3218h-.7704a.576.576 0 01-.5763-.5729l-.0006.0005a3.273 3.273 0 01-1.9372.6321c-1.8138 0-3.2844-1.4697-3.2844-3.2823 0-1.8125 1.4706-3.2822 3.2844-3.2822a3.273 3.273 0 011.9372.6321l.0006.0005zM6.9188 7.7896v.205c0 .3823-.051.6944-.2995 1.0605l-.03.0343c-.0542.0615-.1815.206-.2421.2843L2.024 14.8h4.8948v.7682a.5764.5764 0 01-.5767.5761H0v-.3622c0-.4436.1102-.6414.2495-.8476L4.8582 9.23H.1922V7.7896h6.7266zm8.5513 8.3548a.4805.4805 0 01-.4803-.4798v-7.875h1.4416v8.3548H15.47zM20.6934 9.6C22.52 9.6 24 11.0807 24 12.9044c0 1.8252-1.4801 3.306-3.3066 3.306-1.8264 0-3.3066-1.4808-3.3066-3.306 0-1.8237 1.4802-3.3044 3.3066-3.3044zm-10.1412 5.253c1.0675 0 1.9324-.8645 1.9324-1.9312 0-1.065-.865-1.9295-1.9324-1.9295s-1.9324.8644-1.9324 1.9295c0 1.0667.865 1.9312 1.9324 1.9312zm10.1412-.0033c1.0737 0 1.945-.8707 1.945-1.9453 0-1.073-.8713-1.9436-1.945-1.9436-1.0753 0-1.945.8706-1.945 1.9436 0 1.0746.8697 1.9453 1.945 1.9453z"/></svg>';
  var PHONE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.6 2.6c.5-.2 1.1 0 1.4.5l2 3.5c.3.5.2 1.1-.2 1.5L8.3 9.7c-.2.2-.3.6-.1.9a13.5 13.5 0 0 0 5.2 5.2c.3.2.7.1.9-.1l1.6-1.5c.4-.4 1-.5 1.5-.2l3.5 2c.5.3.7.9.5 1.4-.7 2.2-2.7 3.7-5 3.6C9 20.6 3.4 15 3 7.6c-.1-2.3 1.4-4.3 3.6-5z"/></svg>';
  var box = d.createElement('div'); box.className = 'lh';
  box.innerHTML = '<a class="lh-b lh-z" href="' + ZALO + '" target="_blank" rel="noopener"><i class="lh-g"></i><span class="lh-l">' + tz + '<small>' + ZSO + '</small></span><span class="lh-i">' + LOGO + '</span></a>' +
    '<a class="lh-b" href="tel:' + TEL + '"><i class="lh-g"></i><span class="lh-l">' + SO + '<small>' + t + '</small></span><span class="lh-i">' + PHONE + '</span></a>';
  var z = box.firstChild, p = box.lastChild; p.setAttribute('aria-label', t + ' ' + SO); z.setAttribute('aria-label', tz + ' ' + ZSO);
  var css = d.createElement('link'); css.rel = 'stylesheet'; css.href = '/assets/lien-he.css?v=20261224d';
  css.onload = function () { d.body.appendChild(box); update(); }; d.head.appendChild(css);

  var small = matchMedia('(max-width: 1023px)'), hover = matchMedia('(hover: hover)');
  [z, p].forEach(function (b) {
    function label(on) { b.classList.toggle('show', on || (b === z && told)); }
    b.addEventListener('pointerenter', function (e) { if (e.pointerType === 'mouse' && hover.matches) label(true); });
    b.addEventListener('pointerleave', function () { label(false); });
    b.addEventListener('focus', function () { if (b.matches(':focus-visible') && !small.matches) label(true); });
    b.addEventListener('blur', function () { label(false); });
  });
  /* chữ trên nút Zalo hiện sẵn khi vào trang, thu lại khi khách bắt đầu xem trang; điện thoại chỉ có logo để không che nút mua */
  var told = !small.matches && scrollY < 200; z.classList.toggle('show', told);
  function fold() { if (told) { told = false; z.classList.remove('show'); } }
  /* Màn hẹp: né khi khách đang cuộn xuống, đang gõ, hoặc khi khối tính năng đang ghim; dừng tay là hiện lại. */
  var typing = false, down = false, lastY = scrollY, idle = 0, track = d.querySelector('.tn-track');
  /* nút sắp đè lên ô nhập hoặc ô chọn thì nhường chỗ, khách cuộn qua là hiện lại */
  function onField() {
    var r0 = box.getBoundingClientRect(), top = r0.top - 8, left = innerWidth - 66;
    return [].some.call(d.querySelectorAll('main input, main select, main textarea'), function (f) {
      var r = f.getBoundingClientRect(); return r.width > 40 && r.right > left && r.bottom > top && r.top < innerHeight - 10;
    });
  }
  function menu() { return !!d.querySelector('.nav .menu[aria-expanded="true"], .nav details[open]'); }
  function update() {
    var pin = false;
    if (track && d.querySelector('.tn-pinned')) { var r = track.getBoundingClientRect(); pin = r.top < innerHeight * .4 && r.bottom > innerHeight * .75; }
    box.classList.toggle('away', small.matches && (typing || down || pin || menu() || onField()));
  }
  addEventListener('scroll', function () {
    var y = scrollY; if (Math.abs(y - lastY) > 6) { down = y > lastY && y > 200; lastY = y; }
    if (y > 200) fold();
    clearTimeout(idle); idle = setTimeout(function () { down = false; update(); }, 450); update();
  }, { passive: true });
  addEventListener('resize', update);
  var nav = d.querySelector('.nav'); if (nav) new MutationObserver(update).observe(nav, { subtree: true, attributes: true, attributeFilter: ['aria-expanded', 'open'] });
  function field(e) { return e.target.matches && e.target.matches('input:not([type=checkbox]):not([type=radio]):not([type=button]):not([type=submit]), textarea, select'); }
  d.addEventListener('focusin', function (e) { if (field(e)) { typing = true; update(); } }); d.addEventListener('focusout', function (e) { if (field(e)) { typing = false; update(); } });
})();
