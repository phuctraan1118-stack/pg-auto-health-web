(() => {
  const picker = document.querySelector('[data-language-picker]');
  if (!picker) return;
  const links = new Map([...picker.querySelectorAll('[data-select-lang]')].map(link => [link.dataset.selectLang, link]));
  const here = new URL(location.href);
  const selected = document.documentElement.dataset.locale;
  const stored = () => {
    try { return localStorage.getItem('pgah-lang'); } catch { return null; }
  };
  const cookie = name => document.cookie.split('; ').find(value => value.startsWith(name + '='))?.split('=')[1];
  const remember = language => {
    document.cookie = 'pgah_lang=' + language + '; Path=/; Max-Age=31536000; SameSite=Lax; Secure';
    try { localStorage.setItem('pgah-lang', language); } catch { /* Navigation works without storage. */ }
  };
  const destination = (link, current = here) => {
    const target = new URL(link.href, location.origin);
    for (const [key, value] of current.searchParams) {
      if (key !== 'lang') target.searchParams.append(key, value);
    }
    if (current.hash && current.hash !== '#english') target.hash = current.hash;
    return target;
  };
  const legacy = here.searchParams.get('lang');
  const isPrivacy = document.documentElement.dataset.page === 'privacy';
  const isEnglishAnchor = here.hash === '#english' && isPrivacy;
  const automatic = cookie('pgah_auto') === '1';
  if (automatic) document.cookie = 'pgah_auto=; Path=/' + selected + '/; Max-Age=0; SameSite=Lax; Secure';
  const requested = isEnglishAnchor ? 'en' : legacy;
  if (links.has(requested)) {
    remember(requested);
    location.replace(destination(links.get(requested)));
    return;
  }
  if (automatic && !cookie('pgah_lang')) {
    const preferred = stored();
    if (links.has(preferred)) {
      remember(preferred);
      if (preferred !== selected) {
        location.replace(destination(links.get(preferred)));
        return;
      }
    }
  }
  for (const [language, link] of links) {
    const original = new URL(link.getAttribute('href'), location.origin);
    link.href = destination(original);
    link.addEventListener('click', () => {
      link.href = destination(original, new URL(location.href));
      remember(language);
    });
  }
  if (isPrivacy) {
    window.addEventListener('hashchange', () => {
      const current = new URL(location.href);
      if (current.hash !== '#english') return;
      remember('en');
      const target = new URL('/en/privacy.html', location.origin);
      target.search = current.search;
      target.searchParams.delete('lang');
      location.replace(target);
    });
  }
  document.querySelector('[data-original-policy]')?.addEventListener('click', () => remember('vi'));
  document.addEventListener('pointerdown', event => {
    if (picker.open && !picker.contains(event.target)) picker.open = false;
  });
  picker.addEventListener('keydown', event => {
    if (event.key === 'Escape' && picker.open) {
      event.preventDefault();
      picker.open = false;
      picker.querySelector('summary').focus();
    }
  });
})();
