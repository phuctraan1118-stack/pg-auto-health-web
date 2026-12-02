/* Vietnamese is written in the page; English sits in data-en (text or HTML) and data-en-<attr> (attributes).
   The choice is kept in the URL (?lang=en) and, when the browser allows it, in localStorage. */
(function () {
  var META = {
    vi: { title: document.title, desc: (document.querySelector('meta[name="description"]') || {}).content },
    en: {
      title: document.documentElement.getAttribute('data-title-en') || document.title,
      desc: document.documentElement.getAttribute('data-desc-en') || ''
    }
  };
  var current = 'vi';

  function attrsOf(el) {
    var out = [];
    for (var i = 0; i < el.attributes.length; i++) {
      var n = el.attributes[i].name;
      if (n.indexOf('data-en-') === 0) out.push(n.slice(8));
    }
    return out;
  }

  function apply(lang) {
    if (lang !== 'en') lang = 'vi';
    if (lang === current) return;
    document.querySelectorAll('[data-en]').forEach(function (el) {
      if (!el.hasAttribute('data-vi')) el.setAttribute('data-vi', el.innerHTML);
      el.innerHTML = lang === 'en' ? el.getAttribute('data-en') : el.getAttribute('data-vi');
    });
    document.querySelectorAll('*').forEach(function (el) {
      attrsOf(el).forEach(function (a) {
        var keep = 'data-vi-' + a;
        if (!el.hasAttribute(keep)) el.setAttribute(keep, el.getAttribute(a) || '');
        el.setAttribute(a, lang === 'en' ? el.getAttribute('data-en-' + a) : el.getAttribute(keep));
      });
    });
    document.documentElement.lang = lang;
    document.title = META[lang].title;
    var d = document.querySelector('meta[name="description"]');
    if (d && META[lang].desc) d.content = META[lang].desc;
    document.querySelectorAll('[data-lang-toggle]').forEach(function (b) {
      b.textContent = lang === 'en' ? 'VI' : 'EN';
      b.setAttribute('lang', lang === 'en' ? 'vi' : 'en');
    });
    current = lang;
    try { localStorage.setItem('pgah-lang', lang); } catch (e) {}
    try {
      var u = new URL(location.href);
      if (lang === 'en') u.searchParams.set('lang', 'en'); else u.searchParams.delete('lang');
      history.replaceState(null, '', u);
    } catch (e) {}
  }

  var start = 'vi';
  try {
    var q = new URLSearchParams(location.search).get('lang');
    if (q) start = q; else start = localStorage.getItem('pgah-lang') || 'vi';
  } catch (e) {}
  if (start === 'en') apply('en');

  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('[data-lang-toggle]');
    if (b) apply(current === 'en' ? 'vi' : 'en');
  });
})();
