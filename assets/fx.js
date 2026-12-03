/* PG Auto Health — motion. Reveal on scroll, count-ups, live DEMO cockpit, 3-D head unit, card spotlight, map route.
   Skips all movement when the visitor prefers reduced motion. */
(function () {
  var d = document, root = d.documentElement;
  var reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var fine = matchMedia('(hover: hover) and (pointer: fine)').matches;
  var hasIO = 'IntersectionObserver' in window;
  function fmt(n) { return Math.round(n).toLocaleString(root.lang === 'en' ? 'en-US' : 'vi-VN'); }

  /* progress bar, nav state, head unit lying back at the top of the page */
  var nav = d.querySelector('.nav'), bar = d.querySelector('.progress'), stage = d.querySelector('.unit-stage'), unit = d.querySelector('.unit');
  var busy = false;
  function onScroll() {
    if (busy) return; busy = true;
    requestAnimationFrame(function () {
      busy = false;
      var y = scrollY, h = root.scrollHeight - innerHeight;
      if (bar) bar.style.setProperty('--p', h > 0 ? (y / h).toFixed(4) : 0);
      if (nav) nav.classList.toggle('is-top', y < 8);
      if (unit && !reduce) unit.style.setProperty('--sx', ((1 - Math.min(1, y / (innerHeight * .55))) * 14).toFixed(2) + 'deg');
    });
  }
  addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); onScroll();

  /* tilt and glare follow the pointer */
  if (fine && !reduce && stage && unit) {
    stage.addEventListener('pointermove', function (e) {
      var r = stage.getBoundingClientRect(), x = (e.clientX - r.left) / r.width - .5, y = (e.clientY - r.top) / r.height - .5;
      unit.style.setProperty('--ry', (x * 7).toFixed(2) + 'deg');
      unit.style.setProperty('--rx', (-y * 5).toFixed(2) + 'deg');
      unit.style.setProperty('--gx', ((x + .5) * 100).toFixed(1) + '%');
      unit.style.setProperty('--gy', ((y + .5) * 100).toFixed(1) + '%');
    });
    stage.addEventListener('pointerleave', function () { unit.style.setProperty('--ry', '0deg'); unit.style.setProperty('--rx', '0deg'); });
  }

  /* card spotlight */
  if (fine) d.querySelectorAll('.tile, .plan, .steps li').forEach(function (el) {
    el.addEventListener('pointermove', function (e) {
      var r = el.getBoundingClientRect();
      el.style.setProperty('--mx', (e.clientX - r.left) + 'px'); el.style.setProperty('--my', (e.clientY - r.top) + 'px');
    });
  });

  /* reveal on scroll, with count-ups inside */
  function count(el) {
    if (el._c) return; el._c = 1;
    var to = +el.getAttribute('data-count');
    if (reduce) { el.textContent = fmt(to); return; }
    var t0 = 0, dur = 1500;
    (function step(t) { if (!t0) t0 = t; var k = Math.min(1, (t - t0) / dur); el.textContent = fmt(to * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(step); })(performance.now());
  }
  function show(el) { el.classList.add('in'); el.querySelectorAll('[data-count]').forEach(count); }
  var groups = [['.statement__h', 0], ['.facts > div', 1], ['.section .head', 0], ['.win', 0], ['.bento .tile', 1], ['.overlay__text', 0], ['.map', 0], ['.steps li', 1], ['.plan', 1], ['.faq > div', 1], ['.cta', 0]];
  var els = [];
  groups.forEach(function (g) { d.querySelectorAll(g[0]).forEach(function (el, i) { if (el.classList.contains('rv')) return; el.classList.add('rv'); if (g[1]) el.style.setProperty('--d', i % 4); els.push(el); }); });
  if (reduce || !hasIO) els.forEach(show);
  else {
    var io = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) { show(e.target); io.unobserve(e.target); } }); }, { rootMargin: '0px 0px -8% 0px', threshold: .1 });
    els.forEach(function (el) { io.observe(el); });
  }

  /* DEMO cockpit: values drift like a real drive, clock shows the visitor's time */
  var clk = d.querySelector('[data-clock]');
  function clock() { if (!clk) return; var n = new Date(); clk.textContent = String(n.getHours()).padStart(2, '0') + ':' + String(n.getMinutes()).padStart(2, '0'); }
  clock(); setInterval(clock, 30000);
  var sEl = d.querySelector('[data-live="spd"]'), rEl = d.querySelector('[data-live="rpm"]'), gS = d.querySelector('[data-gauge="spd"]'), gR = d.querySelector('[data-gauge="rpm"]');
  if (sEl && rEl && gS && gR && !reduce) {
    var spd = 62, vis = true, dir = 1;
    setTimeout(function () { gS.style.animation = gR.style.animation = 'none'; }, 2200);
    setInterval(function () {
      if (!vis || d.hidden) return;
      if (Math.random() < .2) dir = -dir;
      spd = Math.max(46, Math.min(84, spd + dir * (1 + Math.random() * 3)));
      var rpm = Math.round((spd * 29.5 + (Math.random() - .5) * 140) / 10) * 10;
      sEl.textContent = Math.round(spd); rEl.textContent = fmt(rpm);
      gS.style.setProperty('--v', (spd * 1.18).toFixed(1)); gR.style.setProperty('--v', (rpm / 30).toFixed(1));
    }, 1500);
    if (hasIO) new IntersectionObserver(function (es) { vis = es[0].isIntersecting; }).observe(sEl);
  }

  /* the car follows the route on the map */
  var path = d.getElementById('route-bg'), car = d.querySelector('.car'), map = d.querySelector('.map');
  if (path && car && map && !reduce && hasIO && path.getTotalLength) {
    var L = path.getTotalLength(), on = false, t0 = 0;
    function run(t) {
      if (!on) return; if (!t0) t0 = t;
      var k = ((t - t0) / 16000) % 1, p = path.getPointAtLength(L * (.06 + k * .86));
      car.setAttribute('transform', 'translate(' + p.x.toFixed(1) + ' ' + p.y.toFixed(1) + ')');
      requestAnimationFrame(run);
    }
    new IntersectionObserver(function (es) { var v = es[0].isIntersecting; if (v && !on) { on = true; requestAnimationFrame(run); } else if (!v) on = false; }).observe(map);
  }
})();
