"""Find a ward by any name people use for it: today's, or one from before the mergers of 1 July 2025.

An old name with exactly one ward of today is changed without asking (owner's decision, 28/12/2026).
An old ward that was split, or a name that several places had, comes back as a list to choose from.
"""
import re
import unicodedata
from typing import NamedTuple

from pgah_wards import PLACES, WARDS

# Province names before July 2025 -> today's province.
OLD = {'Kiên Giang': 'An Giang', 'Bắc Giang': 'Bắc Ninh', 'Bạc Liêu': 'Cà Mau', 'Sóc Trăng': 'Cần Thơ', 'Hậu Giang': 'Cần Thơ',
       'Quảng Nam': 'Đà Nẵng', 'Phú Yên': 'Đắk Lắk', 'Bình Phước': 'Đồng Nai', 'Tiền Giang': 'Đồng Tháp', 'Bình Định': 'Gia Lai',
       'Hải Dương': 'Hải Phòng', 'Thừa Thiên Huế': 'Huế', 'Thái Bình': 'Hưng Yên', 'Ninh Thuận': 'Khánh Hòa', 'Yên Bái': 'Lào Cai',
       'Đắk Nông': 'Lâm Đồng', 'Bình Thuận': 'Lâm Đồng', 'Hà Nam': 'Ninh Bình', 'Nam Định': 'Ninh Bình', 'Vĩnh Phúc': 'Phú Thọ',
       'Hòa Bình': 'Phú Thọ', 'Kon Tum': 'Quảng Ngãi', 'Quảng Bình': 'Quảng Trị', 'Long An': 'Tây Ninh', 'Bắc Kạn': 'Thái Nguyên',
       'Bình Dương': 'Hồ Chí Minh', 'Bà Rịa - Vũng Tàu': 'Hồ Chí Minh', 'Vũng Tàu': 'Hồ Chí Minh', 'Sài Gòn': 'Hồ Chí Minh',
       'HCM': 'Hồ Chí Minh', 'Hà Giang': 'Tuyên Quang', 'Bến Tre': 'Vĩnh Long', 'Trà Vinh': 'Vĩnh Long'}
ROMAN = {'i': '1', 'ii': '2', 'iii': '3', 'iv': '4', 'v': '5', 'vi': '6'}
SHORT = {'p': 'phuong', 'x': 'xa', 'tt': 'thi tran', 'q': 'quan', 'h': 'huyen', 'tx': 'thi xa', 'tp': 'thanh pho', 'dk': 'dac khu'}
WARD_TYPE = r'(?:phuong|xa|thi tran|dac khu)'
AREA_TYPE = r'(?:quan|huyen|thi xa|thanh pho|tinh)'


def plain(text):
    """Lower case without accents or punctuation, for comparing what people type."""
    text = unicodedata.normalize('NFD', str(text or '').casefold().replace('đ', 'd'))
    return ' '.join(re.sub(r'[^a-z0-9]+', ' ', ''.join(ch for ch in text if not unicodedata.combining(ch))).split())


def bare_province(text):
    return re.sub(r'^(tinh|thanh pho|tp) ', '', plain(text))


PROVINCE = {plain(name): name for name in WARDS} | {plain(old): new for old, new in OLD.items()}


def full(text):
    """plain() with the short words written out: "P.5, Q.3" -> "phuong 5 quan 3"."""
    text = re.sub(r'\b(p|q)(\d+)\b', r'\1 \2', plain(text))
    text = re.sub(r'\b(p|x|tt|q|h|tx|tp|dk)(?= \w)', lambda m: SHORT[m[1]], text)
    return re.sub(r'\b0+(\d)', r'\1', text)


def bare(text):
    """The name alone; the last word "II" counts as "2"."""
    words = re.sub(rf'^(?:{WARD_TYPE}|{AREA_TYPE}) (?=\w)', '', full(text)).split()
    if len(words) > 1:
        words[-1] = ROMAN.get(words[-1], words[-1])
    return ' '.join(words)


class Hit(NamedTuple):
    ward: str
    province: str
    was: str = ''          # "old ward, old district, old province"


class Name(NamedTuple):
    hit: Hit
    bare: str
    full: str              # with its type
    district: str
    old_province: str      # plain
    around: str            # words that may stand beside the name in a search


def _names():
    for province, text in PLACES.items():
        now = bare_province(province)
        for line in text.strip().split('\n'):
            ward, *groups = line.split('|')
            yield Name(Hit(ward, province), bare(ward), full(ward), '', now, f' {now} ')
            for group in groups:
                area, _, olds = group.partition(': ')
                district, _, old = area.partition(', ')
                for name in olds.split('; '):
                    name = name.rstrip('*')
                    yield Name(Hit(ward, province, f'{name}, {district}, {old}'), bare(name), full(name), full(district),
                               bare_province(old), f' {bare(district)} {bare_province(old)} {now} ')


NAMES = list(_names())
BY_NAME = {}
for _n in NAMES:
    BY_NAME.setdefault((_n.hit.province, _n.bare), []).append(_n)


# Communes that became wards in 2026 without any other change; a courier's list may still say "Xã".
NEW_TYPE = {'Đồng Nai': 'Dầu Giây|Long Thành|Lộc Ninh|Nhơn Trạch|Trảng Bom|Trị An|Tân Khai|Tân Phú|Xuân Lộc|Đồng Phú'.split('|'),
            'Bắc Ninh': 'Bố Hạ|Chi Lăng|Gia Bình|Hiệp Hòa|Kép|Lương Tài|Lạng Giang|Lục Nam|Nhân Thắng|Phù Lãng|Tiên Du|Yên Phong'.split('|')}


def earlier_type(ward, province):
    """"Xã Long Thành" for "Phường Long Thành", or None for a ward that kept its type."""
    name = ward.removeprefix('Phường ')
    return f'Xã {name}' if name != ward and name in NEW_TYPE.get(PROVINCE.get(bare_province(province)), ()) else None


def _unique(names):
    """One hit for each ward of today; its present name comes before an old one."""
    out = {}
    for n in sorted(names, key=lambda n: bool(n.hit.was)):
        out.setdefault((n.hit.ward, n.hit.province), n.hit)
    return [h if full(h.was.split(', ')[0]) != full(h.ward) else Hit(h.ward, h.province) for h in out.values()]


def resolve(ward, province, around='', picked=False):
    """Wards of today that a typed ward can mean. `around`: the rest of the address, where a district may be named.
    `picked`: the name came from the list of the page, so it is a present name."""
    now = PROVINCE.get(bare_province(province))
    if not now or not plain(ward):
        return []
    ward = unicodedata.normalize('NFC', ward)
    names = BY_NAME.get((now, bare(ward)), [])
    if not names and ',' in ward:
        ward, _, rest = ward.partition(',')
        around = f'{rest}, {around}'
        names = BY_NAME.get((now, bare(ward)), [])
    exact = [n for n in names if not n.hit.was and n.hit.ward.casefold() == ward.strip().casefold()]
    if picked and exact:
        return _unique(exact)
    typed = [n for n in names if n.full == full(ward)]
    if re.match(rf'{WARD_TYPE} \w', full(ward)) and typed:
        names = typed
    beside = f' {full(around)} '
    parts = {bare(p) for p in around.split(',') if not re.fullmatch(r'\d*', bare(p))}
    local = [n for n in names if n.district and (f' {n.district} ' in beside or bare(n.district) in parts)]
    if local:
        return _unique(local)
    if exact:
        return _unique(exact)
    present = [n for n in names if not n.hit.was]
    if present and re.match(rf'{WARD_TYPE} \w', full(ward)):
        return _unique(present)
    old = [n for n in names if n.hit.was and n.old_province == bare_province(province)]
    if old and bare_province(province) != plain(now):          # an old province was named, so its old wards are meant
        return _unique(old + present)
    return _unique(names)


def also(ward, province):
    """Other wards of today that hold a place which had this very name before: [Hit]."""
    now = PROVINCE.get(bare_province(province))
    names = [n for n in BY_NAME.get((now, bare(ward)), []) if n.full == full(ward)]
    if not any(not n.hit.was for n in names):
        return []
    here = {n.district for n in names if n.hit.was and full(n.hit.ward) == full(ward)}
    return _unique(n for n in names if n.hit.was and full(n.hit.ward) != full(ward) and n.district not in here)


def search(text, limit=8):
    """[Hit] for a box that is being typed in: the ward name first, then any part of its district or province."""
    words = re.sub(rf'\b{AREA_TYPE} (?=\w)', '', full(text)).split()
    kind = re.match(rf'{WARD_TYPE} (?=\w)', ' '.join(words))
    if kind:
        words = ' '.join(words)[kind.end():].split()
    if len(''.join(words)) < 2 and not (kind and words) or len(words) > 14:
        return []
    alike = [{w, ROMAN.get(w, w)} for w in words]
    best = {}
    for n in NAMES:
        name = n.bare.split()
        for start in range(len(words)):
            k = 0
            while start + k < len(words) and k < len(name) and name[k] in alike[start + k]:
                k += 1
            whole = k == len(name)
            if not whole and start + k == len(words) - 1 and name[k].startswith(words[-1]):
                k += 1                                              # the last word is still being typed
            elif not whole and start + k < len(words):
                continue
            if not k or start and not whole:
                continue
            rest = words[:start] + words[start + k:]
            if rest and not all(f' {w}' in n.around if i == len(rest) - 1 and start + k < len(words) else f' {w} ' in n.around for i, w in enumerate(rest)):
                continue
            score = 10 * k + 40 * whole - len(name) - 2 * bool(n.hit.was) - 3 * start + 3 * bool(kind and n.full.startswith(kind[0]))
            key = n.hit[:2]
            if key not in best or score > best[key][0]:
                best[key] = (score, n.hit)
            break
    again = re.sub(rf'\b{WARD_TYPE} (?=\w)', '', ' '.join(words))         # "q3 p5": the type stands inside; tried last, "Phương" is also a name
    if not best and again != ' '.join(words):
        return search(again, limit)
    return [hit for _, hit in sorted(best.values(), key=lambda x: (-x[0], plain(x[1].ward), x[1].province))[:limit]]
