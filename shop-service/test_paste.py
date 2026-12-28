"""Splitting a buyer's message into the order form. Run: python3 -m unittest test_paste"""
import time
import unittest

from pgah_paste import parse

HC = ('Phường Hải Châu', 'Đà Nẵng')
CASES = [      # (message, name, phone, address, (ward, province), qty, pay)
    ('Khách Mẫu An, 0900 000 123\nkhach@example.com\n12 đường số 3, Phường Hải Châu, Đà Nẵng\nlấy 1 bộ, ship cod', 'Khách Mẫu An', '0900000123', '12 đường số 3', HC, '1', 'cod'),
    ('Tên: Khách Mẫu Bình\nSĐT: 0900.000.124\nĐịa chỉ: 5 ngõ 8 Lê Lợi, phường hải châu, tp đà nẵng\nEmail: khach@example.com\nMình đã ck rồi, 2 bộ nhé', 'Khách Mẫu Bình', '0900000124', '5 ngõ 8 Lê Lợi', HC, '2', 'bank'),
    ('Khách Mẫu Chi +84 900 000 125 khach@example.com 12 Lê Lợi phường Hải Châu Đà Nẵng', 'Khách Mẫu Chi', '0900000125', '12 Lê Lợi', HC, '1', 'cod'),
    ('khach@example.com 0900000126\nKhách Mẫu Dũng\nthôn 2 - Hải Châu - Đà Nẵng', 'Khách Mẫu Dũng', '0900000126', 'thôn 2', HC, '1', 'cod'),
    ('Cho mình 3 bộ, Khách Mẫu Hà, 0900000127, khach@example.com, 7 Trần Phú, Hải Châu, Quảng Nam', 'Khách Mẫu Hà', '0900000127', '7 Trần Phú', HC, '3', 'cod'),
    ('Khách Mẫu Phú 0900000130 12 Lê Lợi, Hải Châu, Đà Nẵng, khach@example.com', 'Khách Mẫu Phú', '0900000130', '12 Lê Lợi', HC, '1', 'cod'),
    ('Khách Mẫu Lan\n0900000128 khach@example.com\nẤp 3, xã Bến Lức, huyện Bến Lức, tỉnh Long An. Thanh toán khi nhận hàng', 'Khách Mẫu Lan', '0900000128', 'Ấp 3', ('Xã Bến Lức', 'Tây Ninh'), '1', 'cod'),
]


class PasteTests(unittest.TestCase):
    def test_messages(self):
        for text, name, phone, address, place, qty, pay in CASES:
            with self.subTest(text):
                self.assertEqual(parse(text), dict(name=name, phone=phone, email='khach@example.com', address=address, ward=place[0], province=place[1], was='', ward_picked='1', qty=qty, pay=pay))

    def test_old_names(self):
        for tail, address, ward, was in (('Số 7 đường Hòa Bình, xã Tân Thạnh Đông, huyện Củ Chi, TP Hồ Chí Minh', 'Số 7 đường Hòa Bình', 'Xã Phú Hòa Đông', 'Xã Tân Thạnh Đông'),
                                         ('12 Lê Lợi, p5, q3, hcm', '12 Lê Lợi', 'Phường Bàn Cờ', 'Phường 5'), ('thôn 2, Tam Xuân 2, Núi Thành, Quảng Nam', 'thôn 2', 'Xã Tam Xuân', 'Xã Tam Xuân II'),
                                         ('thôn 2, xã Tam Xuân II, huyện Núi Thành', 'thôn 2', 'Xã Tam Xuân', 'Xã Tam Xuân II')):
            o = parse('Khách Mẫu, 0900000129, ' + tail); self.assertEqual((o['address'], o['ward'], o['was'].split(',')[0], o['ward_picked']), (address, ward, was, '1'), tail)
        o = parse('Khách Mẫu, 0900000129, 61 CMT8, phường Bùi Hữu Nghĩa, Cần Thơ'); self.assertEqual((o['ward'], o['ward_picked']), ('phường Bùi Hữu Nghĩa', ''))      # split: the owner chooses

    def test_unsure_stays_empty(self):
        o = parse('0900000129')
        self.assertEqual((o['name'], o['address'], o['ward'], o['province'], o['qty']), ('', '', '', '', '1'))
        o = parse('Khách Mẫu Em, 12 Lê Lợi, Phường Không Có, Đà Nẵng'); self.assertEqual((o['ward'], o['phone'], o['address']), ('Phường Không Có', '', '12 Lê Lợi'))
        o = parse('Khách Mẫu Em, 9 Nguyễn Huệ, Phường Hải Châu, Đà Nẵng'); self.assertEqual((o['address'], o['province']), ('9 Nguyễn Huệ', 'Đà Nẵng'))
        self.assertEqual(parse('chị Mẫu 0900000129')['name'], 'chị Mẫu')
        for tail in ('lấy 1 bộ cod', 'đã ck', 'mình đã ck 1 bộ'):          # the "Minh" of the city is not a buyer speaking
            o = parse('Em Mẫu, 0900000129, thôn 3, xã Phú Mỹ, TP Hồ Chí Minh ' + tail); self.assertEqual((o['province'], o['address']), ('Hồ Chí Minh', 'thôn 3'), tail)
        for junk in ('', None, ',,,\n;;', '<b>', 'a' * 9000, '0' * 3000, ' - ' * 900):
            parse(junk)
        start = time.time(); parse('phường a ' * 250); parse(' - '.join(['xã Hoà'] * 300)); self.assertLess(time.time() - start, 3)


if __name__ == '__main__':
    unittest.main()
