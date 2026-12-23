"""Rebuild the two KOL pages from copies of the pages of release 20261222-kiem-tra-xe:
only <main>, the stylesheet and the script change.

usage: build.py <old vi/kol/index.html> <old vi/kol/tai-khoan/index.html>   (writes ./web)
qrcode.js is qrcode-generator 1.4.4 by Kazuhiko Arase (MIT).
"""
import pathlib
import re
import shutil
import sys

V = '20261223k'
out = pathlib.Path('web'); shutil.rmtree(out, ignore_errors=True); (out / 'assets').mkdir(parents=True)
for src, main, rel in ((sys.argv[1], 'join.html', 'vi/kol/index.html'), (sys.argv[2], 'dash.html', 'vi/kol/tai-khoan/index.html')):
    s = open(src, encoding='utf-8').read()
    s, n = re.subn(r'<main.*?</main>', lambda m: open(main, encoding='utf-8').read().strip(), s, flags=re.S); assert n == 1
    old = '<script defer="" src="/assets/kol.js?v=20261222k"></script>'; assert s.count(old) == 1
    qr = f'<script defer="" src="/assets/qrcode.js?v={V}"></script>' if main == 'dash.html' else ''
    s = s.replace(old, f'{qr}<script defer="" src="/assets/kol-v2.js?v={V}"></script>')
    css = '<link href="/assets/commerce.css?v=20261222k" rel="stylesheet"/>'; assert s.count(css) == 1
    s = s.replace(css, css + f'<link href="/assets/kol-v2.css?v={V}" rel="stylesheet"/>')
    p = out / rel; p.parent.mkdir(parents=True, exist_ok=True); p.write_text(s, encoding='utf-8')
for f in ('kol-v2.css', 'kol-v2.js', 'qrcode.js'): shutil.copy(f, out / 'assets' / f)
