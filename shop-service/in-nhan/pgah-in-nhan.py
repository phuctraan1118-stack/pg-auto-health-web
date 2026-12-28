#!/usr/bin/python3
"""In nhãn đơn TikTok của shop PG Auto Health trên máy Mac đang nối với máy in nhãn.

  pgah-in-nhan.py cai      cài và nối với trang quản trị (chạy lại cũng được)
  pgah-in-nhan.py go       gỡ
  pgah-in-nhan.py chay     vòng lặp, do macOS tự chạy khi đăng nhập

Máy Mac tự tạo khóa riêng, khóa không rời thư mục này. Trang quản trị chỉ giữ dấu SHA-256 của khóa.
Nhãn được in một lần. Nếu máy in lỗi thì hủy lệnh in và báo về, không tự in lại.
"""
import hashlib
import json
import os
import plistlib
import re
import secrets
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from urllib.parse import urlencode

BASE = os.environ.get('PGAH_BASE', 'https://pgautohealth.com').rstrip('/')
QUEUE = os.environ.get('PGAH_QUEUE', 'A318BT')
MEDIA = 'w213h283'                  # 75 x 100 mm, the rolls in use (added to the queue's PPD; the maker has no such size)
HOME = os.environ.get('PGAH_HOME', os.path.expanduser('~/Library/Application Support/pgah-in-nhan'))
LABEL = 'com.pgautohealth.in-nhan'
PLIST = os.path.expanduser(f'~/Library/LaunchAgents/{LABEL}.plist')
KEY = os.path.join(HOME, 'khoa')
POLL_SECONDS = 8
PRINT_SECONDS = 120
MAX_LABEL = 5_000_000
ASK_STATE = '''{
  OPERATION Get-Job-Attributes
  GROUP operation-attributes-tag
  ATTR charset attributes-charset utf-8
  ATTR naturalLanguage attributes-natural-language en
  ATTR uri job-uri $uri
  ATTR name requesting-user-name $user
  ATTR keyword requested-attributes job-id,job-state
}
'''


def say(text):
    print(time.strftime('%d/%m %H:%M:%S'), text, flush=True)


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, timeout=30, env={**os.environ, 'LC_ALL': 'C'})


def token(create=False):
    if create and not os.path.exists(KEY):
        os.makedirs(HOME, mode=0o700, exist_ok=True)
        with open(os.open(KEY, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'w') as f:
            f.write(secrets.token_urlsafe(32))
    with open(KEY) as f:
        return f.read().strip()


def ask(path, data=None):
    """(status, body, job)"""
    req = urllib.request.Request(f'{BASE}/api/shop/print/{path}', data=None if data is None else json.dumps(data).encode(),
                                 headers={'Authorization': 'Bearer ' + token(), 'Content-Type': 'application/json', 'User-Agent': 'pgah-in-nhan/1.0'})
    try:
        with urllib.request.urlopen(req, timeout=20) as res:
            return res.status, res.read(MAX_LABEL + 1), res.headers.get('X-Job') or ''
    except urllib.error.HTTPError as exc:
        return exc.code, b'', ''


def job_state(job):
    """CUPS's word for one job: completed means the Mac sent all of it. '' when unknown."""
    with tempfile.NamedTemporaryFile('w', suffix='.test') as f:
        f.write(ASK_STATE)
        f.flush()
        out = run('ipptool', '-tv', 'ipp://localhost/jobs/' + job.rpartition('-')[2], f.name).stdout
    found = re.findall(r'^\s*job-state \(enum\) = ([a-z-]+)\s*$', out, re.M)
    return found[-1] if found else ''


def print_pdf(pdf):
    """'' when the printer took the whole page, or what went wrong."""
    with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
        f.write(pdf)
        f.flush()
        sent = run('lp', '-d', QUEUE, '-n', '1', '-t', 'nhan-pgah', '-o', f'media={MEDIA}', '-o', 'fit-to-page', f.name)
    if sent.returncode:
        return 'Mac không nhận lệnh in: ' + (sent.stderr.strip() or 'không rõ lý do')
    job = next((w for w in sent.stdout.split() if w.startswith(QUEUE + '-')), '')
    end, state = time.time() + PRINT_SECONDS, ''
    while job and time.time() < end:
        time.sleep(2)
        state = job_state(job)
        if state in ('completed', 'aborted', 'canceled'):
            break
    if state == 'completed':
        return ''
    if state not in ('aborted', 'canceled') and job:
        run('cancel', job)
    run('cupsenable', QUEUE)                 # CUPS may stop a queue after an error
    return {'aborted': 'Máy in không nhận nhãn. Bật máy in, để gần máy Mac rồi in lại.', 'canceled': 'Lệnh in đã bị hủy trên máy Mac.'}.get(
        state, 'Máy in không trả lời. Xem nhãn đã ra giấy chưa, rồi hãy in lại.')


def report(job, error):
    for wait in (0, 5, 15, 30, 60, 60):
        time.sleep(wait)
        try:
            if ask('done', {'job': job, 'ok': not error, 'error': error})[0] == 204:
                return
        except OSError:
            pass
    say('chưa báo được kết quả về trang quản trị')


def loop():
    say(f'bắt đầu, máy in {QUEUE}')
    if shutil.which('caffeinate'):           # an idle Mac sleeps after a minute and would print nothing
        subprocess.Popen(['caffeinate', '-i', '-w', str(os.getpid())])
    last = None
    while True:
        try:
            status, pdf, job = ask('next')
        except OSError as exc:
            status, pdf, job = type(exc).__name__, b'', ''
        if status != last:
            say({200: 'đã kết nối', 204: 'đã kết nối, chờ nhãn', 401: 'trang quản trị chưa cho phép máy này'}.get(status, f'chưa kết nối được ({status})'))
            last = 204 if status == 200 else status
        if status == 200 and job:
            error = print_pdf(pdf) if pdf.startswith(b'%PDF') else 'Nhãn nhận về bị hỏng.'
            say(f'nhãn {job}: ' + (error or 'đã in'))
            report(job, error)
            continue
        time.sleep(POLL_SECONDS if status in (200, 204) else 30)


def install():
    if run('lpstat', '-p', QUEUE).returncode:
        sys.exit(f'Mac chưa có máy in {QUEUE}.')
    key = token(create=True)
    program = os.path.join(HOME, 'pgah-in-nhan.py')
    if os.path.abspath(__file__) != program:
        shutil.copyfile(__file__, program)
    os.makedirs(os.path.dirname(PLIST), exist_ok=True)
    with open(PLIST, 'wb') as f:
        plistlib.dump({'Label': LABEL, 'ProgramArguments': ['/usr/bin/python3', program, 'chay'], 'RunAtLoad': True, 'KeepAlive': True, 'ThrottleInterval': 30,
                       'StandardOutPath': os.path.join(HOME, 'nhat-ky.txt'), 'StandardErrorPath': os.path.join(HOME, 'nhat-ky.txt')}, f)
    here = f'gui/{os.getuid()}'
    run('launchctl', 'bootout', f'{here}/{LABEL}')
    for _ in range(10):                      # bootout answers before the old one is gone
        time.sleep(1)
        started = run('launchctl', 'bootstrap', here, PLIST)
        if not started.returncode:
            break
    else:
        sys.exit('macOS chưa chạy được phần in nhãn: ' + started.stderr.strip())
    pair = hashlib.sha256(key.encode()).hexdigest()
    name = run('scutil', '--get', 'ComputerName').stdout.strip() or 'Máy Mac'
    url = f'{BASE}/api/shop/admin/printer?' + urlencode({'pair': pair, 'name': name})
    print(f'Đã cài. Mã của máy này: {pair[:6].upper()}\nTrang quản trị đang mở, so mã rồi bấm Đồng ý:\n{url}')
    run('open', url)


def remove():
    run('launchctl', 'bootout', f'gui/{os.getuid()}/{LABEL}')
    if os.path.exists(PLIST):
        os.unlink(PLIST)
    shutil.rmtree(HOME, ignore_errors=True)
    print('Đã gỡ. Bấm Ngắt máy in trên trang quản trị nữa là xong.')


if __name__ == '__main__':
    todo = {'cai': install, 'go': remove, 'chay': loop}.get(sys.argv[1] if len(sys.argv) == 2 else '')
    if not todo:
        sys.exit(__doc__)
    todo()
