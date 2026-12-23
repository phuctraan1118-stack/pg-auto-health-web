"""Does the OBD kit fit this car? Same three levels and rules as /vi/kiem-tra-xe/ (owner, 23/12/2026).

Keep in step with assets/kiem-tra-xe.js on the website; xe-ho-tro.json is a copy of its data file.
Entry: [model, type, ev]; type c = car or pickup, v = van or light truck, h = heavy truck or bus;
ev 1 = also sold as an EV the app can read, above 1 = electric only.
"""
import json
import os
import re
import unicodedata

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'xe-ho-tro.json')
LABEL = {'yes': 'Sử dụng được', 'maybe': 'Có thể sử dụng được', 'no': 'Không sử dụng được'}
TYPES = {'xe_con_hoac_ban_tai': 'c', 'xe_van_hoac_tai_nhe': 'v', 'xe_tai_nang_hoac_xe_khach': 'h'}


def fold(s):
    s = unicodedata.normalize('NFD', str(s or '').lower())
    s = ''.join(c for c in s if not unicodedata.combining(c)).replace('đ', 'd')
    return re.sub(r'[^a-z0-9]+', ' ', s).strip()


def load():
    with open(DATA, encoding='utf-8') as f:
        return json.load(f)['brands']


def find(brands, brand, model):
    """(brand, entry) for an exact name, else (None, [names that look alike])."""
    b, m = fold(brand), fold(model)
    joined = lambda s: s.replace(' ', '')
    if m.startswith(b + ' '):
        m = m[len(b) + 1:]
    known = [name for name in brands if joined(fold(name)) == joined(b)]
    for name in known or brands:
        for entry in brands[name]:
            if m and joined(fold(entry[0])) in (joined(m), joined(fold(name) + m)):
                if known or not b:
                    return name, entry
    words = m.split()
    alike = [f'{name} {e[0]}' for name in (known or brands) for e in brands[name]
             if words and all(w in fold(f'{name} {e[0]}').split() for w in words)]
    return None, alike[:6]


def verdict(kind, ev, year, electric, seen_port):
    if kind == 'h':
        return 'no', ['Xe tải nặng và xe khách thường dùng chuẩn chẩn đoán J1939, thiết bị chưa được xác nhận hỗ trợ chuẩn này.']
    if year < 1996:
        return 'no', ['Xe sản xuất trước 1996, khi chưa có chuẩn OBD-II.']
    if electric and not ev:
        return 'no', ['Xe điện không thuộc chuẩn OBD-II về khí thải, và ứng dụng chưa có phần đọc pin cho mẫu xe này.']
    if kind == 'c' and not electric and year >= 2022:
        return 'yes', ['Xe từ 2022 theo quy chuẩn khí thải mức 5 của Việt Nam phải có hệ thống OBD.',
                       'Số thông số xem được tùy dữ liệu mà xe cung cấp.']
    share = sum((kind == 'c', not electric, year >= 2006, year >= 2022, seen_port)) / 5
    level = 'yes' if share >= 0.8 else 'maybe' if share >= 0.5 else 'no'
    reasons = []
    if electric:
        level = 'maybe' if level == 'yes' else level
        reasons.append('Ứng dụng có phần đọc pin cho mẫu xe điện này ở bản thử nghiệm.' if ev == 3 else
                       'Ứng dụng có phần đọc pin cho mẫu xe điện này theo dữ liệu cộng đồng, shop chưa tự thử.')
    elif kind == 'v':
        reasons.append('Xe tải nhẹ và xe van có phiên bản dùng cổng hoặc giao thức khác, nên để nhân viên shop xác nhận trước khi mua.')
    if year < 2006:
        reasons.append('Xe trước 2006 có thể dùng giao thức riêng của hãng và không đọc được.')
    if level == 'yes':
        reasons.append('Số thông số xem được tùy dữ liệu mà xe cung cấp.')
    if not seen_port:
        reasons.append('Nếu khách nhìn thấy cổng OBD-II 16 chân trên xe thì kiểm tra lại, kết quả có thể tốt hơn.')
    return level, reasons


def check(brands, brand, model, year, fuel, kind, seen_port):
    """Result for the assistant, as a dict."""
    name, entry = find(brands, brand, model)
    if name is None and kind not in TYPES:
        return {'can_hoi_them': 'Mẫu xe không có trong danh sách. Hỏi lại tên mẫu, hoặc hỏi đây là xe con/bán tải, xe van/tải nhẹ hay xe tải nặng/xe khách.',
                'mau_gan_giong': entry}
    car_type, ev = (entry[1], entry[2] if len(entry) > 2 else 0) if name else (TYPES[kind], 0)
    if ev > 1:
        fuel = 'dien'
    if fuel == 'khong_ro' and car_type != 'h' and year >= 1996:
        return {'can_hoi_them': 'Chưa rõ xe chạy xăng, dầu, hybrid hay điện.'}
    level, reasons = verdict(car_type, ev, year, fuel == 'dien', seen_port)
    return {'xe': f'{name} {entry[0]}' if name else f'{brand} {model}'.strip(), 'trong_danh_sach': bool(name),
            'ket_qua': LABEL[level], 'ly_do': reasons}
