#!/usr/bin/env python3
"""Thêm hai mục riêng tư (báo lỗi OBD, thông báo và thời tiết) vào website đang chạy.

Chạy trên máy chủ web: sudo python3 update.py
Chép bản đang chạy sang bản mới, chỉ sửa 15 trang riêng tư, đổi liên kết, kiểm tra, tự quay lại nếu lỗi.
"""
import filecmp, html, os, shutil, subprocess, sys
sys.dont_write_bytecode = True
from noi_dung import T

ROOT = os.environ.get('PG_WEB_ROOT', '/var/www/pgautohealth')
NAME = '20261229-rieng-tu'
TEST = 'PG_WEB_ROOT' in os.environ

def stop(m): sys.exit(m)
def sections(items): return ''.join(f'<h2>{html.escape(h, False)}</h2><p>{html.escape(p, False)}</p>' for h, p in items)

def plan(live):
    """{relative path: new text}. Stops when a page is not as expected."""
    out = {}
    for lang, (old, new, items) in T.items():
        rel = f'{lang}/privacy.html'
        s = open(os.path.join(live, rel), encoding='utf-8').read()
        if items[0][0] in s: stop(f'{rel} đã có mục mới, dừng lại, chưa đổi gì')
        if s.count(old) != 1 or s.count('</main>') != 1: stop(f'{rel} khác bản đã xem, dừng lại, chưa đổi gì')
        out[rel] = s.replace(old, new).replace('</main>', sections(items) + '</main>')
    rel = 'en/app-privacy.html'
    s = open(os.path.join(live, rel), encoding='utf-8').read()
    for old, new in (('Cập nhật 05/12/2026', 'Cập nhật 29/12/2026'), ('Updated December 5, 2026', 'Updated December 29, 2026')):
        if s.count(old) != 1: stop(f'{rel} khác bản đã xem, dừng lại, chưa đổi gì')
        s = s.replace(old, new)
    add = sections([x for pair in zip(T['vi'][2], T['en'][2]) for x in pair])
    if '</main>' in s: s = s.replace('</main>', add + '</main>')
    elif '</body>' in s: s = s.replace('</body>', add + '</body>')
    else: s = s.rstrip('\n') + add + '\n'
    out[rel] = s
    return out

def files(d): return {os.path.relpath(os.path.join(a, f), d) for a, _, fs in os.walk(d) for f in fs}

def point(target):
    tmp = os.path.join(ROOT, '.current-rieng-tu')
    if os.path.lexists(tmp): os.unlink(tmp)
    os.symlink(target, tmp); os.replace(tmp, os.path.join(ROOT, 'current'))

def check(pages):
    if TEST: return
    for path in ['vi/', 'en/', *pages]:
        # đi thẳng tới nginx trên máy này, vẫn kiểm chứng chỉ của tên miền
        r = subprocess.run(['curl', '-fsS', '-m', '15', '--resolve', 'pgautohealth.com:443:127.0.0.1', f'https://pgautohealth.com/{path}'], capture_output=True)
        if r.returncode: raise RuntimeError(f'{path}: {r.stderr.decode()[:200]}')
        if path in pages and r.stdout != pages[path].encode(): raise RuntimeError(f'{path}: nội dung chưa đúng')

def main():
    if not TEST and os.geteuid() != 0: stop('Cần chạy bằng sudo')
    link = os.path.join(ROOT, 'current')
    raw, live = os.readlink(link), os.path.realpath(link)
    new = os.path.join(ROOT, 'releases', NAME)
    if os.path.exists(new): stop('Bản này đã cài rồi, dừng lại, chưa đổi gì')
    pages = plan(live)
    try:
        subprocess.run(['cp', '-a', live, new], check=True)
        for rel, text in pages.items():
            p = os.path.join(new, rel); st = os.stat(p)
            if os.path.exists(p + '.gz') or os.path.exists(p + '.br'): raise RuntimeError(rel + ' có bản nén sẵn')
            with open(p, 'w', encoding='utf-8') as f: f.write(text)
            os.chmod(p, st.st_mode)
        a = files(live)
        if a != files(new): raise RuntimeError('số tệp khác nhau')
        diff = {f for f in a if not filecmp.cmp(os.path.join(live, f), os.path.join(new, f), False)}
        if diff != set(pages): raise RuntimeError('có tệp khác bị đổi')
        if os.path.realpath(link) != live: raise RuntimeError('website vừa có bản khác')
    except Exception as e:
        shutil.rmtree(new, ignore_errors=True); stop(f'Lỗi: {e}. Website giữ nguyên.')
    try:
        point(new if os.path.isabs(raw) else os.path.join('releases', NAME)); check(pages)
    except Exception as e:
        point(raw); shutil.rmtree(new, ignore_errors=True); stop(f'Lỗi: {e}. Đã quay lại bản cũ.')
    print(f'HOÀN TẤT: {len(pages)} trang riêng tư đã cập nhật. Bản trước: {live}')

if __name__ == '__main__': main()
