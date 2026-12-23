"""Fake Telegram Bot API for tests."""
import json, sys, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
TOKEN = '123456789:' + 'A' * 35


def start(port=0):
    state = {'sent': [], 'fail': 0, 'updates': [], 'calls': []}
    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass
        def do_POST(self):
            p = json.loads(self.rfile.read(int(self.headers['Content-Length']))); _, bot, method = self.path.split('/')
            code, res = 200, {}
            if bot != 'bot' + TOKEN: code = 401
            elif method == 'getMe': res = {'username': 'pgah_test_bot'}
            elif method == 'getUpdates': res = [u for u in state['updates'] if u['update_id'] >= p.get('offset', 0)]
            elif state['fail']: code = state['fail']
            else: state['sent'].append(p); state['calls'].append(method)
            body = json.dumps({'ok': code == 200, 'result': res} if code == 200 else {'ok': False, 'error_code': code, 'description': 'fake'}).encode()
            self.send_response(code); self.send_header('Content-Length', str(len(body))); self.end_headers(); self.wfile.write(body)
    srv = ThreadingHTTPServer(('127.0.0.1', port), H); threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, state
