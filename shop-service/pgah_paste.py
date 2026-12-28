"""Split the message a buyer sends on Zalo into the fields of the order form.

A guess for the owner to look over, never saved on its own: whatever is not certain stays empty.
"""
import re
import unicodedata

import pgah_address
from pgah_address import PROVINCE, bare_province, plain
from pgah_review import PLACE_RE

MAX_TEXT = 2000
MAX_PARTS = 30
EMAIL = re.compile(r'[\w.+\-]{1,64}@[\w\-]+(?:\.[\w\-]+)+', re.A)
PHONE = re.compile(r'(?<![\w])(?:\+?84[ .\-]?0?|0)[ .\-]?(?:[35789](?:[ .\-]?\d){8}|2(?:[ .\-]?\d){9})(?!\d)')
UNIT = r'(?:bộ|bo|cái|cai|máy|may|sp)\b(?:\s+(?:elm\s*327|obd\s*2?|máy|đọc lỗi|thiết bị))*'
QTY = re.compile(rf'(?:(?:cho|gửi|gui|ship|lấy|lay|đặt|dat|mua)\s+)*(?:(?:mình|(?<!chí )(?<!chi )minh|em|anh|chị|tôi|toi|a|e|c)\s+)?(?:(?:lấy|lay|đặt|dat|mua)\s+)?(?:số lượng\s*:?\s*|sl\s*:?\s*)?(?<!\d)(\d{{1,2}})\s*{UNIT}', re.I)
COD = re.compile(r'\b(?:ship\s*)?cod\b|thu hộ|(?:trả|thanh toán|thu)\s*(?:tiền\s*)?(?:khi|lúc)\s*nhận(?:\s*hàng)?|nhận hàng (?:trả|thanh toán)(?: tiền)?', re.I)
PAID = re.compile(r'(?:(?:mình|(?<!chí )(?<!chi )minh|em|anh|chị|tôi)\s+)?(?:(?:đã|da)\s*)?\b(?:ck\b|chuyển khoản|chuyen khoan|chuyển tiền|thanh toán)(?:\s*(?:rồi|xong))?', re.I)
LABEL = re.compile(r'^\s*(?:họ\s*(?:và|&)?\s*tên|tên(?:\s*(?:người nhận|khách(?: hàng)?|kh))?|người nhận|sđt|sdt|đt|dt|số\s*(?:điện thoại|đt)|điện thoại|phone|tel|'
                   r'địa chỉ(?:\s*(?:nhận hàng|giao hàng|nhận|giao))?|đ/c|đc|dc|e-?mail|gmail|mail|ghi chú|số lượng|sl)\s*[:\-–.]*\s*(?=$|[:\-–]|\S)', re.I)
CHAT = re.compile(r'^(?:shop ơi|ad ơi|dạ|vâng|ok|(?:nhé|nha|ạ)(?: (?:shop|ad|em|anh|chị))?|giúp (?:mình|em|anh)|cho (?:mình|em|anh)|ship(?: về)?|giao(?: về| tới| đến)?|gửi(?: về| tới| đến)?|cảm ơn.*|thanks?)\s*[.!]*$', re.I)
WARD = re.compile(r'(?:phường|phuong|xã|xa|đặc khu|dac khu|thị trấn|p\.|x\.|tt\.)\s*\S', re.I)
KIND = re.compile(r'phuong|xa|thi|dac|p\d*|x|tt|dk')          # first word of a typed ward
TYPED = re.compile(rf'{pgah_address.WARD_TYPE} \w')


def _words(text):
    """[(plain word, start, end)] of the text, so that a match on plain text can be cut from the original."""
    return [(plain(m[0]), m.start(), m.end()) for m in re.finditer(r'[^\s,.;:/\-]+', text) if plain(m[0])]


def _find(text, name, last=False):
    """Span of a name in the text, compared without accents."""
    want, words = plain(name).split(), _words(text)
    starts = range(len(words) - len(want), -1, -1)
    if last:
        starts = list(starts)[:1]
    for i in starts:
        if [w[0] for w in words[i:i + len(want)]] == want:
            return words[i][1], words[i + len(want) - 1][2]
    return None


def _cut(parts, i, span):
    """Take a span out of one part; what stood around it stays."""
    rest = [parts[i][:span[0]], parts[i][span[1]:]]
    parts[i:i + 1] = [x for x in (r.strip(' ,.-') for r in rest) if x]


def _province(parts):
    parts[MAX_PARTS:] = []
    for i in range(len(parts) - 1, -1, -1):
        name = PROVINCE.get(bare_province(parts[i]))
        if name:
            del parts[i]
            return name
    for i in range(len(parts) - 1, -1, -1):          # typed without commas: the province ends the part
        for key in sorted(PROVINCE, key=len, reverse=True):
            span = _find(parts[i], key, last=True)
            if span and len(parts[i]) > span[1] - span[0]:
                before = re.search(r'(?:\b(?:tỉnh|tinh|thành phố|thanh pho|tp)\.?\s*)$', parts[i][:span[0]], re.I)
                _cut(parts, i, (before.start() if before else span[0], span[1]))
                return PROVINCE[key]
    return ''


def _tail(text):
    """A district or province with its type, as "huyện Củ Chi" or "q3"."""
    return re.match(rf'{pgah_address.AREA_TYPE} \w', pgah_address.full(text))


def _bare_ok(text):
    return not re.match(r'\d', text) and not PLACE_RE.search(plain(text))


def _ward(parts, province):
    """(what was typed, its [Hit]), taken out of the parts."""
    parts[MAX_PARTS:] = []
    around = ', '.join(parts)
    tries = []                                       # (place in the parts, span, text)
    for i in range(len(parts) - 1, -1, -1):          # "xã X" anywhere in a part, the longest name first
        words = _words(parts[i])
        starts = [a for a, w in enumerate(words) if KIND.fullmatch(w[0])]
        for a in reversed(starts[-9:]):
            for b in range(min(len(words), a + 8), a, -1):
                text = parts[i][words[a][1]:words[b - 1][2]]
                if TYPED.match(pgah_address.full(text)):
                    tries.append((i, (words[a][1], words[b - 1][2]), text))
    for i in range(len(parts) - 1, -1, -1):          # only the bare name, as a part of its own; "Tam Xuân 2, Núi Thành" starts with the ward
        for k in (i - 1, i):
            if k >= 0 and _bare_ok(parts[k]) and (k == i or province and all(
                    pgah_address.bare(parts[i]) == pgah_address.bare(h.was.split(', ')[1]) if h.was else False
                    for h in pgah_address.resolve(parts[k], province, parts[i]) or [pgah_address.Hit('', '')])):
                tries.append((k, (0, len(parts[k])), parts[k]))
    for i, span, text in tries:
        if province:
            hits = pgah_address.resolve(text, province, around)
        else:                                        # no province in the message: the district has to tell
            rest = [p for k, p in enumerate(parts) if k != i and _tail(p)]
            found = [h for h in pgah_address.search(' '.join([text, *rest])) if pgah_address.bare(text) in (pgah_address.bare(h.ward), pgah_address.bare(h.was.split(',')[0]))]
            hits = found if len(found) == 1 else []
        if hits:
            _cut(parts, i, span)
            return text, hits
    for i in range(len(parts) - 1, -1, -1):
        if WARD.match(parts[i]):                     # a name the list does not have
            return parts.pop(i), []
    return '', []


def _is_name(text):
    return not re.search(r'\d', text) and 1 <= len(text.split()) <= 6 and not PLACE_RE.search(plain(text)) and not WARD.match(text) and not _tail(text)


def parse(text):
    """{name, phone, email, address, ward, province, was, ward_picked, qty, pay}; an unknown field is ''.
    `ward_picked` is '1' when the ward is certain, and `was` then holds the old name the buyer used."""
    text = unicodedata.normalize('NFC', str(text or ''))[:MAX_TEXT]
    out = dict.fromkeys(('name', 'phone', 'email', 'address', 'ward', 'province', 'was', 'ward_picked'), '')

    def take(pattern):
        nonlocal text
        m = pattern.search(text)
        if m:
            text = text[:m.start()] + '\n' + text[m.end():]
        return m
    m = take(EMAIL)
    out['email'] = m[0] if m else ''
    m = take(PHONE)
    if m:
        digits = re.sub(r'\D', '', m[0])
        out['phone'] = '0' + digits[2:].lstrip('0') if digits.startswith('84') else digits
    m = take(QTY)
    out['qty'] = str(max(1, min(int(m[1]), 50))) if m else '1'
    cod, paid = take(COD), take(PAID)
    out['pay'] = 'bank' if paid and not cod else 'cod'
    parts, named = [], ''
    for line in re.split(r'[\n;|]+', text):
        for part in re.split(r',|\s[-–]\s', line):
            m = LABEL.match(part)
            label, part = plain(m[0]) if m and m.end() < len(part) + 1 else '', part[m.end():] if m else part
            part = re.sub(r'\s+', ' ', part).strip(' ,.:-–')
            if not part or CHAT.match(part):
                continue
            if not named and re.match(r'(ho|ten|nguoi nhan)\b', label):
                named = part
            else:
                parts.append(part)
    called = parts and re.match(r'(?:anh|chị|cô|chú|bác|em)\s+\S', parts[0], re.I)
    if not named and parts and _is_name(parts[0]) and (len(parts) > 1 or called) and not PROVINCE.get(bare_province(parts[0])):
        named = parts.pop(0)
    out['name'] = named
    out['province'] = _province(parts)
    out['ward'], hits = _ward(parts, out['province'])
    if len(hits) == 1:
        out.update(zip(('ward', 'province', 'was'), hits[0]), ward_picked='1')
        beside = {pgah_address.bare(x) for x in hits[0].was.split(',')[1:]} | {bare_province(hits[0].province)}
        parts = [p for p in parts if not _tail(p) and (pgah_address.bare(p) not in beside or re.search(r'\d', p))]     # the old district goes with the old name
    out['address'] = ', '.join(parts)
    return out
