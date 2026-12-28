"""Wards of Vietnam today (3,321 names in 34 provinces) and the 10,040 names they had before 1 July 2025.

One line for each ward of today: its name, then "|old district, old province: old wards". A * marks an old
ward that was split between several new ones. Includes the 10 wards of Đồng Nai (30 April 2026) and the 12
of Bắc Ninh (20 September 2026).
Made from the vietnamadminunits 2.1.0 package, whose license follows.

MIT License

Copyright (c) 2025 Tran Ngoc Minh Hieu

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""
PLACES = {
    'An Giang': '''
Xã An Biên|Huyện An Biên, Kiên Giang: Thị trấn Thứ Ba; Xã Hưng Yên; Xã Đông Yên
Xã An Châu|Huyện Châu Thành, An Giang: Thị trấn An Châu; Xã Hòa Bình Thạnh; Xã Vĩnh Thành
Xã An Cư|Thị xã Tịnh Biên, An Giang: Xã Văn Giáo; Xã An Cư; Xã Vĩnh Trung
Xã An Minh|Huyện An Minh, Kiên Giang: Thị trấn Thứ Mười Một; Xã Đông Hưng; Xã Đông Hưng B
Xã An Phú|Huyện An Phú, An Giang: Thị trấn An Phú; Xã Phú Hội*; Xã Phước Hưng*; Xã Vĩnh Hội Đông
Xã Ba Chúc|Huyện Tri Tôn, An Giang: Thị trấn Ba Chúc; Xã Lạc Quới; Xã Lê Trì
Xã Bình An|Huyện Châu Thành, Kiên Giang: Xã Vĩnh Hòa Hiệp; Xã Vĩnh Hòa Phú; Xã Bình An
Xã Bình Giang|Huyện Hòn Đất, Kiên Giang: Xã Bình Giang
Xã Bình Hòa|Huyện Châu Thành, An Giang: Xã An Hòa; Xã Bình Thạnh; Xã Bình Hòa
Xã Bình Mỹ|Huyện Châu Phú, An Giang: Xã Bình Mỹ; Xã Bình Thủy; Xã Bình Chánh
Xã Bình Sơn|Huyện Hòn Đất, Kiên Giang: Xã Bình Sơn
Xã Bình Thạnh Đông|Huyện Phú Tân, An Giang: Xã Hiệp Xương; Xã Phú Bình; Xã Bình Thạnh Đông
Phường Bình Đức|Thành phố Long Xuyên, An Giang: Phường Bình Đức; Phường Bình Khánh; Xã Mỹ Khánh
Phường Chi Lăng|Thị xã Tịnh Biên, An Giang: Phường Chi Lăng; Phường Núi Voi; Xã Tân Lợi
Xã Châu Phong|Thị xã Tân Châu, An Giang: Xã Châu Phong; Xã Phú Vĩnh; Xã Lê Chánh
Xã Châu Phú|Huyện Châu Phú, An Giang: Thị trấn Cái Dầu; Xã Bình Long; Xã Bình Phú
Xã Châu Thành|Huyện Châu Thành, Kiên Giang: Thị trấn Minh Lương; Xã Giục Tượng; Xã Minh Hòa
Phường Châu Đốc|Thành phố Châu Đốc, An Giang: Phường Châu Phú B; Phường Châu Phú A; Phường Vĩnh Mỹ; Phường Vĩnh Nguơn; Xã Vĩnh Châu*
Xã Chợ Mới|Huyện Chợ Mới, An Giang: Thị trấn Chợ Mới; Xã Kiến An; Xã Kiến Thành
Xã Chợ Vàm|Huyện Phú Tân, An Giang: Thị trấn Chợ Vàm; Xã Phú Thạnh; Xã Phú Thành
Xã Cô Tô|Huyện Tri Tôn, An Giang: Xã Tà Đảnh; Thị trấn Cô Tô; Xã Tân Tuyến
Xã Cù Lao Giêng|Huyện Chợ Mới, An Giang: Xã Tấn Mỹ; Xã Mỹ Hiệp; Xã Bình Phước Xuân
Xã Cần Đăng|Huyện Châu Thành, An Giang: Xã Cần Đăng; Xã Vĩnh Lợi
Xã Giang Thành|Huyện Giang Thành, Kiên Giang: Xã Tân Khánh Hòa; Xã Phú Lợi; Xã Phú Mỹ
Xã Giồng Riềng|Huyện Giồng Riềng, Kiên Giang: Thị trấn Giồng Riềng; Xã Thạnh Hòa; Xã Thạnh Bình; Xã Bàn Thạch; Xã Bàn Tân Định
Xã Gò Quao|Huyện Gò Quao, Kiên Giang: Thị trấn Gò Quao; Xã Định An; Xã Vĩnh Phước B
Phường Hà Tiên|Thành phố Hà Tiên, Kiên Giang: Phường Đông Hồ; Phường Bình San; Phường Pháo Đài; Phường Mỹ Đức
Xã Hòa Hưng|Huyện Giồng Riềng, Kiên Giang: Xã Hòa Hưng; Xã Hòa Lợi; Xã Hòa An
Xã Hòa Lạc|Huyện Phú Tân, An Giang: Xã Phú Hiệp; Xã Hòa Lạc
Xã Hòa Thuận|Huyện Giồng Riềng, Kiên Giang: Xã Hòa Thuận; Xã Ngọc Hòa
Xã Hòa Điền|Huyện Kiên Lương, Kiên Giang: Xã Kiên Bình; Xã Hòa Điền
Xã Hòn Nghệ|Huyện Kiên Lương, Kiên Giang: Xã Hòn Nghệ
Xã Hòn Đất|Huyện Hòn Đất, Kiên Giang: Thị trấn Hòn Đất; Xã Nam Thái Sơn; Xã Lình Huỳnh; Xã Thổ Sơn
Xã Hội An|Huyện Chợ Mới, An Giang: Thị trấn Hội An; Xã Hòa Bình; Xã Hòa An
Xã Khánh Bình|Huyện An Phú, An Giang: Xã Khánh An; Thị trấn Long Bình; Xã Khánh Bình
Đặc khu Kiên Hải|Huyện Kiên Hải, Kiên Giang: Xã Hòn Tre; Xã Lại Sơn; Xã An Sơn; Xã Nam Du
Xã Kiên Lương|Huyện Kiên Lương, Kiên Giang: Thị trấn Kiên Lương; Xã Bình An; Xã Bình Trị
Xã Long Kiến|Huyện Chợ Mới, An Giang: Xã Mỹ An; Xã Long Kiến; Xã An Thạnh Trung
Phường Long Phú|Thị xã Tân Châu, An Giang: Phường Long Hưng; Phường Long Châu; Phường Long Phú
Xã Long Thạnh|Huyện Giồng Riềng, Kiên Giang: Xã Long Thạnh; Xã Vĩnh Thạnh; Xã Vĩnh Phú
Phường Long Xuyên|Thành phố Long Xuyên, An Giang: Phường Mỹ Bình; Phường Mỹ Long; Phường Mỹ Xuyên; Phường Mỹ Phước; Phường Mỹ Quý; Phường Mỹ Hòa
Xã Long Điền|Huyện Chợ Mới, An Giang: Thị trấn Mỹ Luông; Xã Long Điền A; Xã Long Điền B
Xã Mỹ Hòa Hưng|Thành phố Long Xuyên, An Giang: Xã Mỹ Hòa Hưng
Xã Mỹ Thuận|Huyện Hòn Đất, Kiên Giang: Thị trấn Sóc Sơn; Xã Mỹ Hiệp Sơn; Xã Mỹ Thuận; Xã Mỹ Phước
Phường Mỹ Thới|Thành phố Long Xuyên, An Giang: Phường Mỹ Thới; Phường Mỹ Thạnh
Xã Mỹ Đức|Huyện Châu Phú, An Giang: Xã Khánh Hòa; Xã Mỹ Đức
Xã Ngọc Chúc|Huyện Giồng Riềng, Kiên Giang: Xã Ngọc Thành; Xã Ngọc Chúc; Xã Ngọc Thuận
Xã Nhơn Hội|Huyện An Phú, An Giang: Xã Quốc Thái; Xã Nhơn Hội; Xã Phú Hội*; Xã Phước Hưng*
Xã Nhơn Mỹ|Huyện Chợ Mới, An Giang: Xã Mỹ Hội Đông; Xã Nhơn Mỹ; Xã Long Giang
Xã Núi Cấm|Thị xã Tịnh Biên, An Giang: Xã An Hảo; Xã Tân Lập
Xã Phú An|Huyện Phú Tân, An Giang: Xã Phú An; Xã Phú Xuân; Xã Phú Thọ
Xã Phú Hòa|Huyện Thoại Sơn, An Giang: Thị trấn Phú Hòa; Xã Phú Thuận; Xã Vĩnh Chánh
Xã Phú Hữu|Huyện An Phú, An Giang: Xã Phú Hữu; Xã Phước Hưng*; Xã Vĩnh Lộc
Xã Phú Lâm|Huyện Phú Tân, An Giang: Xã Long Hòa; Xã Phú Long; Xã Phú Lâm
Đặc khu Phú Quốc|Thành phố Phú Quốc, Kiên Giang: Phường Dương Đông; Phường An Thới; Xã Cửa Cạn; Xã Gành Dầu; Xã Cửa Dương; Xã Hàm Ninh; Xã Dương Tơ; Xã Bãi Thơm
Xã Phú Tân|Huyện Phú Tân, An Giang: Thị trấn Phú Mỹ; Xã Phú Hưng; Xã Tân Hòa; Xã Tân Trung
Phường Rạch Giá|Thành phố Rạch Giá, Kiên Giang: Phường Vĩnh Thanh; Phường Vĩnh Quang; Phường Vĩnh Hiệp; Phường Vĩnh Thanh Vân; Phường Vĩnh Lạc; Phường An Hòa; Phường An Bình; Phường Rạch Sỏi; Phường Vĩnh Lợi
Xã Sơn Hải|Huyện Kiên Lương, Kiên Giang: Xã Sơn Hải
Xã Sơn Kiên|Huyện Hòn Đất, Kiên Giang: Xã Mỹ Thái; Xã Sơn Kiên; Xã Sơn Bình
Xã Thoại Sơn|Huyện Thoại Sơn, An Giang: Thị trấn Núi Sập; Xã Thoại Giang; Xã Bình Thành
Xã Thạnh Hưng|Huyện Giồng Riềng, Kiên Giang: Xã Thạnh Hưng; Xã Thạnh Phước; Xã Thạnh Lộc
Xã Thạnh Lộc|Huyện Châu Thành, Kiên Giang: Xã Mong Thọ A; Xã Mong Thọ B; Xã Mong Thọ; Xã Thạnh Lộc
Xã Thạnh Mỹ Tây|Huyện Châu Phú, An Giang: Xã Ô Long Vĩ; Xã Thạnh Mỹ Tây; Xã Đào Hữu Cảnh
Xã Thạnh Đông|Huyện Tân Hiệp, Kiên Giang: Xã Tân Hiệp A; Xã Thạnh Đông A; Xã Thạnh Trị
Đặc khu Thổ Châu|Thành phố Phú Quốc, Kiên Giang: Xã Thổ Châu
Phường Thới Sơn|Thị xã Tịnh Biên, An Giang: Phường Nhà Bàng; Phường Nhơn Hưng; Phường Thới Sơn
Xã Tiên Hải|Thành phố Hà Tiên, Kiên Giang: Xã Tiên Hải
Xã Tri Tôn|Huyện Tri Tôn, An Giang: Thị trấn Tri Tôn; Xã Châu Lăng; Xã Núi Tô
Xã Tân An|Thị xã Tân Châu, An Giang: Xã Tân Thạnh; Xã Tân An; Xã Long An
Phường Tân Châu|Thị xã Tân Châu, An Giang: Phường Long Thạnh; Phường Long Sơn
Xã Tân Hiệp|Huyện Tân Hiệp, Kiên Giang: Thị trấn Tân Hiệp; Xã Tân Hiệp B; Xã Thạnh Đông B; Xã Thạnh Đông
Xã Tân Hội|Huyện Tân Hiệp, Kiên Giang: Xã Tân Hội; Xã Tân Thành; Xã Tân Hòa; Xã Tân An
Xã Tân Thạnh|Huyện An Minh, Kiên Giang: Xã Thuận Hòa; Xã Tân Thạnh
Xã Tây Phú|Huyện Thoại Sơn, An Giang: Xã Tây Phú; Xã An Bình; Xã Mỹ Phú Đông
Xã Tây Yên|Huyện An Biên, Kiên Giang: Xã Tây Yên; Xã Tây Yên A; Xã Nam Yên
Phường Tô Châu|Thành phố Hà Tiên, Kiên Giang: Phường Tô Châu; Xã Thuận Yên|Huyện Kiên Lương, Kiên Giang: Xã Dương Hòa
Phường Tịnh Biên|Thị xã Tịnh Biên, An Giang: Phường An Phú; Phường Tịnh Biên; Xã An Nông
Xã U Minh Thượng|Huyện U Minh Thượng, Kiên Giang: Xã An Minh Bắc; Xã Minh Thuận
Xã Vân Khánh|Huyện An Minh, Kiên Giang: Xã Vân Khánh; Xã Vân Khánh Tây
Xã Vĩnh An|Huyện Châu Thành, An Giang: Thị trấn Vĩnh Bình; Xã Vĩnh An; Xã Tân Phú
Xã Vĩnh Bình|Huyện Vĩnh Thuận, Kiên Giang: Xã Vĩnh Bình Bắc; Xã Vĩnh Bình Nam; Xã Bình Minh
Xã Vĩnh Gia|Huyện Tri Tôn, An Giang: Xã Vĩnh Gia; Xã Vĩnh Phước; Xã Lương An Trà
Xã Vĩnh Hanh|Huyện Châu Thành, An Giang: Xã Vĩnh Hanh; Xã Vĩnh Nhuận
Xã Vĩnh Hòa|Huyện U Minh Thượng, Kiên Giang: Xã Thạnh Yên; Xã Thạnh Yên A; Xã Vĩnh Hòa; Xã Hòa Chánh
Xã Vĩnh Hòa Hưng|Huyện Gò Quao, Kiên Giang: Xã Vĩnh Hòa Hưng Bắc; Xã Vĩnh Hòa Hưng Nam
Xã Vĩnh Hậu|Huyện An Phú, An Giang: Xã Vĩnh Hậu; Xã Vĩnh Trường; Thị trấn Đa Phước
Xã Vĩnh Phong|Huyện Vĩnh Thuận, Kiên Giang: Thị trấn Vĩnh Thuận; Xã Phong Đông; Xã Vĩnh Phong
Xã Vĩnh Thuận|Huyện Vĩnh Thuận, Kiên Giang: Xã Vĩnh Thuận; Xã Tân Thuận
Phường Vĩnh Thông|Thành phố Rạch Giá, Kiên Giang: Phường Vĩnh Thông; Xã Phi Thông|Huyện Hòn Đất, Kiên Giang: Xã Mỹ Lâm
Xã Vĩnh Thạnh Trung|Huyện Châu Phú, An Giang: Xã Mỹ Phú; Thị trấn Vĩnh Thạnh Trung
Xã Vĩnh Trạch|Huyện Thoại Sơn, An Giang: Xã Vĩnh Trạch; Xã Vĩnh Khánh
Xã Vĩnh Tuy|Huyện Gò Quao, Kiên Giang: Xã Vĩnh Phước A; Xã Vĩnh Tuy; Xã Vĩnh Thắng
Phường Vĩnh Tế|Thành phố Châu Đốc, An Giang: Phường Núi Sam; Xã Vĩnh Tế; Xã Vĩnh Châu*
Xã Vĩnh Xương|Thị xã Tân Châu, An Giang: Xã Phú Lộc; Xã Vĩnh Xương; Xã Vĩnh Hòa
Xã Vĩnh Điều|Huyện Giang Thành, Kiên Giang: Xã Vĩnh Phú; Xã Vĩnh Điều
Xã Óc Eo|Huyện Thoại Sơn, An Giang: Thị Trấn Óc Eo; Xã Vọng Đông; Xã Vọng Thê
Xã Ô Lâm|Huyện Tri Tôn, An Giang: Xã Lương Phi; Xã An Tức; Xã Ô Lâm
Xã Đông Hòa|Huyện An Minh, Kiên Giang: Xã Đông Hòa; Xã Đông Thạnh
Xã Đông Hưng|Huyện An Minh, Kiên Giang: Xã Đông Hưng A; Xã Vân Khánh Đông
Xã Đông Thái|Huyện An Biên, Kiên Giang: Xã Nam Thái; Xã Nam Thái A; Xã Đông Thái
Xã Định Hòa|Huyện Gò Quao, Kiên Giang: Xã Định Hòa; Xã Thới Quản; Xã Thủy Liễu
Xã Định Mỹ|Huyện Thoại Sơn, An Giang: Xã Vĩnh Phú; Xã Định Mỹ; Xã Định Thành
''',
    'Bắc Ninh': '''
Xã An Lạc|Huyện Sơn Động, Bắc Giang: Xã An Lạc; Xã Lệ Viễn
Xã Biên Sơn|Huyện Lục Ngạn, Bắc Giang: Xã Phong Vân; Xã Biên Sơn
Xã Biển Động|Huyện Lục Ngạn, Bắc Giang: Xã Kim Sơn; Thị trấn Biển Động; Xã Phú Nhuận
Xã Bảo Đài|Huyện Lục Nam, Bắc Giang: Xã Tam Dị; Xã Bảo Sơn; Xã Bảo Đài; Xã Thanh Lâm
Phường Bắc Giang|Thành phố Bắc Giang, Bắc Giang: Phường Thọ Xương; Phường Ngô Quyền; Phường Hoàng Văn Thụ; Phường Trần Phú; Phường Xương Giang; Phường Dĩnh Kế; Phường Dĩnh Trì
Xã Bắc Lũng|Huyện Lục Nam, Bắc Giang: Xã Lan Mẫu; Xã Yên Sơn; Xã Khám Lạng; Xã Bắc Lũng
Phường Bố Hạ|Huyện Yên Thế, Bắc Giang: Xã Đông Sơn; Xã Hương Vĩ; Thị trấn Bố Hạ
Phường Bồng Lai|Thị xã Quế Võ, Bắc Ninh: Phường Bồng Lai; Phường Cách Bi; Xã Mộ Đạo
Xã Cao Đức|Huyện Gia Bình, Bắc Ninh: Xã Vạn Ninh; Xã Cao Đức
Phường Chi Lăng|Thị xã Quế Võ, Bắc Ninh: Xã Yên Giả; Xã Chi Lăng
Phường Chũ|Thị xã Chũ, Bắc Giang: Phường Chũ; Phường Thanh Hải; Phường Hồng Giang; Phường Trù Hựu
Phường Cảnh Thụy|Thành phố Bắc Giang, Bắc Giang: Xã Tiến Dũng; Phường Cảnh Thụy; Xã Tư Mại
Xã Cẩm Lý|Huyện Lục Nam, Bắc Giang: Xã Cẩm Lý; Xã Đan Hội
Xã Dương Hưu|Huyện Sơn Động, Bắc Giang: Xã Dương Hưu; Xã Long Sơn
Phường Gia Bình|Huyện Gia Bình, Bắc Ninh: Thị trấn Gia Bình; Xã Xuân Lai; Xã Đại Bái; Xã Quỳnh Phú
Phường Hiệp Hòa|Huyện Hiệp Hòa, Bắc Giang: Thị trấn Thắng; Xã Lương Phong; Xã Danh Thắng; Xã Đoan Bái; Xã Đông Lỗ
Xã Hoàng Vân|Huyện Hiệp Hòa, Bắc Giang: Xã Đồng Tiến; Xã Hoàng Vân; Xã Toàn Thắng; Xã Ngọc Sơn
Phường Hạp Lĩnh|Thành phố Bắc Ninh, Bắc Ninh: Phường Khắc Niệm; Phường Hạp Lĩnh
Xã Hợp Thịnh|Huyện Hiệp Hòa, Bắc Giang: Xã Sơn Thịnh; Xã Hùng Thái; Xã Thường Thắng; Xã Hợp Thịnh; Xã Mai Trung
Phường Kinh Bắc|Thành phố Bắc Ninh, Bắc Ninh: Phường Kinh Bắc; Phường Tiền Ninh Vệ; Phường Suối Hoa; Phường Hòa Long; Phường Vạn An; Phường Khúc Xuyên
Xã Kiên Lao|Thị xã Chũ, Bắc Giang: Xã Kiên Lao; Xã Kiên Thành
Phường Kép|Huyện Lạng Giang, Bắc Giang: Xã Quang Thịnh; Xã Hương Sơn; Thị trấn Kép
Xã Liên Bão|Huyện Tiên Du, Bắc Ninh: Xã Liên Bão; Xã Hiên Vân; Xã Việt Đoàn
Xã Lâm Thao|Huyện Lương Tài, Bắc Ninh: Xã Quảng Phú; Xã Bình Định; Xã Lâm Thao
Phường Lương Tài|Huyện Lương Tài, Bắc Ninh: Thị trấn Thứa; Xã Phú Hòa; Xã Tân Lãng
Phường Lạng Giang|Huyện Lạng Giang, Bắc Giang: Thị trấn Vôi; Xã Hương Lạc; Xã Tân Hưng; Xã Xương Lâm
Phường Lục Nam|Huyện Lục Nam, Bắc Giang: Thị trấn Đồi Ngô; Xã Tiên Nha; Thị trấn Phương Sơn; Xã Chu Điện; Xã Cương Sơn
Xã Lục Ngạn|Huyện Lục Ngạn, Bắc Giang: Xã Tân Hoa; Xã Giáp Sơn; Thị trấn Phì Điền; Xã Tân Quang; Xã Đồng Cốc
Xã Lục Sơn|Huyện Lục Nam, Bắc Giang: Xã Bình Sơn; Xã Lục Sơn
Phường Mão Điền|Thị xã Thuận Thành, Bắc Ninh: Xã Hoài Thượng; Xã Mão Điền; Phường An Bình
Xã Mỹ Thái|Huyện Lạng Giang, Bắc Giang: Xã Dương Đức; Xã Tân Thanh; Xã Mỹ Thái; Xã Xuân Hương
Xã Nam Dương|Huyện Lục Ngạn, Bắc Giang: Xã Tân Mộc|Thị xã Chũ, Bắc Giang: Xã Nam Dương
Phường Nam Sơn|Thành phố Bắc Ninh, Bắc Ninh: Phường Vân Dương; Phường Nam Sơn
Xã Nghĩa Phương|Huyện Lục Nam, Bắc Giang: Xã Trường Giang; Xã Nghĩa Phương; Xã Huyền Sơn
Xã Ngọc Thiện|Huyện Tân Yên, Bắc Giang: Xã Việt Ngọc; Xã Song Vân; Xã Ngọc Châu; Xã Ngọc Vân; Xã Ngọc Thiện
Phường Nhân Hòa|Thị xã Quế Võ, Bắc Ninh: Xã Việt Thống; Phường Đại Xuân; Phường Nhân Hòa
Phường Nhân Thắng|Huyện Gia Bình, Bắc Ninh: Xã Thái Bảo; Xã Bình Dương; Thị trấn Nhân Thắng
Xã Nhã Nam|Huyện Tân Yên, Bắc Giang: Thị trấn Nhã Nam; Xã Tân Trung; Xã An Dương; Xã Liên Sơn
Phường Ninh Xá|Thị xã Thuận Thành, Bắc Ninh: Xã Nguyệt Đức; Phường Ninh Xá
Phường Nếnh|Thị Xã Việt Yên, Bắc Giang: Phường Tăng Tiến; Phường Nếnh; Phường Vân Trung; Phường Quang Châu
Phường Phù Khê|Thành phố Từ Sơn, Bắc Ninh: Phường Hương Mạc; Phường Phù Khê; Phường Châu Khê
Phường Phù Lãng|Thị xã Quế Võ, Bắc Ninh: Xã Phù Lãng; Xã Châu Phong; Xã Đức Long
Xã Phúc Hòa|Huyện Tân Yên, Bắc Giang: Xã Phúc Hòa; Xã Hợp Đức; Xã Liên Chung
Phường Phương Liễu|Thị xã Quế Võ, Bắc Ninh: Phường Phương Liễu; Phường Phượng Mao
Phường Phượng Sơn|Thị xã Chũ, Bắc Giang: Xã Quý Sơn; Xã Mỹ An; Phường Phượng Sơn
Xã Phật Tích|Huyện Tiên Du, Bắc Ninh: Xã Phật Tích; Xã Minh Đạo; Xã Cảnh Hưng
Xã Quang Trung|Huyện Tân Yên, Bắc Giang: Xã Quang Trung; Xã Lam Sơn
Phường Quế Võ|Thị xã Quế Võ, Bắc Ninh: Phường Phố Mới; Phường Bằng An; Phường Quế Tân; Phường Việt Hùng
Xã Sa Lý|Huyện Lục Ngạn, Bắc Giang: Xã Phong Minh; Xã Sa Lý
Phường Song Liễu|Thị xã Thuận Thành, Bắc Ninh: Phường Xuân Lâm; Phường Hà Mãn; Xã Ngũ Thái; Xã Song Liễu
Xã Sơn Hải|Huyện Lục Ngạn, Bắc Giang: Xã Hộ Đáp; Xã Sơn Hải
Xã Sơn Động|Huyện Sơn Động, Bắc Giang: Thị trấn An Châu; Xã Vĩnh An; Xã An Bá
Xã Tam Giang|Huyện Yên Phong, Bắc Ninh: Xã Tam Giang; Xã Hòa Tiến
Phường Tam Sơn|Thành phố Từ Sơn, Bắc Ninh: Phường Tam Sơn; Phường Tương Giang
Xã Tam Tiến|Huyện Yên Thế, Bắc Giang: Xã Tam Tiến; Xã Tiến Thắng; Xã An Thượng
Xã Tam Đa|Huyện Yên Phong, Bắc Ninh: Xã Tam Đa; Xã Thụy Hòa; Xã Đông Phong
Phường Thuận Thành|Thị xã Thuận Thành, Bắc Ninh: Phường Hồ; Xã Đại Đồng Thành; Phường Song Hồ; Phường Gia Đông
Phường Tiên Du|Huyện Tiên Du, Bắc Ninh: Thị trấn Lim; Xã Phú Lâm; Xã Nội Duệ
Xã Tiên Lục|Huyện Lạng Giang, Bắc Giang: Xã Nghĩa Hòa; Xã Nghĩa Hưng; Xã Đào Mỹ; Xã Tiên Lục; Xã An Hà
Phường Tiền Phong|Thành phố Bắc Giang, Bắc Giang: Phường Đồng Sơn; Phường Song Khê; Phường Nội Hoàng; Phường Tiền Phong
Xã Trung Chính|Huyện Lương Tài, Bắc Ninh: Xã Quang Minh; Xã Trung Chính; Xã Phú Lương
Xã Trung Kênh|Huyện Lương Tài, Bắc Ninh: Xã An Thịnh; Xã Trung Kênh; Xã An Tập
Phường Trí Quả|Thị xã Thuận Thành, Bắc Ninh: Xã Đình Tổ; Phường Trí Quả; Phường Thanh Khương
Xã Trường Sơn|Huyện Lục Nam, Bắc Giang: Xã Vô Tranh; Xã Trường Sơn
Phường Trạm Lộ|Thị xã Thuận Thành, Bắc Ninh: Phường Trạm Lộ; Xã Nghĩa Đạo
Xã Tuấn Đạo|Huyện Sơn Động, Bắc Giang: Xã Tuấn Đạo
Phường Tân An|Thành phố Bắc Giang, Bắc Giang: Phường Tân An; Xã Quỳnh Sơn; Xã Trí Yên; Xã Lãng Sơn
Xã Tân Chi|Huyện Tiên Du, Bắc Ninh: Xã Lạc Vệ; Xã Tân Chi
Xã Tân Dĩnh|Huyện Lạng Giang, Bắc Giang: Xã Tân Dĩnh; Xã Đại Lâm; Xã Thái Đào
Xã Tân Sơn|Huyện Lục Ngạn, Bắc Giang: Xã Cấm Sơn; Xã Tân Sơn
Phường Tân Tiến|Thành phố Bắc Giang, Bắc Giang: Phường Hương Gián; Phường Tân Tiến; Xã Xuân Phú
Xã Tân Yên|Huyện Tân Yên, Bắc Giang: Xã Cao Xá; Thị trấn Cao Thượng; Xã Việt Lập; Xã Ngọc Lý
Xã Tây Yên Tử|Huyện Sơn Động, Bắc Giang: Thị trấn Tây Yên Tử; Xã Thanh Luận
Phường Từ Sơn|Thành phố Từ Sơn, Bắc Ninh: Phường Đông Ngàn; Phường Tân Hồng; Phường Đình Bảng; Phường Phù Chẩn
Phường Tự Lạn|Thị Xã Việt Yên, Bắc Giang: Xã Thượng Lan; Xã Việt Tiến; Xã Hương Mai; Phường Tự Lạn
Phường Việt Yên|Thị Xã Việt Yên, Bắc Giang: Xã Nghĩa Trung; Xã Minh Đức; Phường Bích Động; Phường Hồng Thái
Phường Vân Hà|Thị Xã Việt Yên, Bắc Giang: Xã Trung Sơn; Xã Tiên Sơn; Phường Quảng Minh; Phường Ninh Sơn; Xã Vân Hà
Xã Vân Sơn|Huyện Sơn Động, Bắc Giang: Xã Vân Sơn; Xã Hữu Sản
Phường Võ Cường|Thành phố Bắc Ninh, Bắc Ninh: Phường Đại Phúc; Phường Võ Cường; Phường Phong Khê
Xã Văn Môn|Huyện Yên Phong, Bắc Ninh: Xã Yên Phụ; Xã Văn Môn; Xã Đông Thọ
Phường Vũ Ninh|Thành phố Bắc Ninh, Bắc Ninh: Phường Vũ Ninh; Phường Đáp Cầu; Phường Thị Cầu; Phường Kim Chân
Xã Xuân Cẩm|Huyện Hiệp Hòa, Bắc Giang: Thị trấn Bắc Lý; Xã Xuân Cẩm; Xã Hương Lâm; Xã Châu Minh; Xã Mai Đình
Xã Xuân Lương|Huyện Yên Thế, Bắc Giang: Xã Đồng Tiến; Xã Canh Nậu; Xã Xuân Lương
Phường Yên Dũng|Thành phố Bắc Giang, Bắc Giang: Phường Nham Biền; Phường Tân Liễu; Xã Yên Lư
Phường Yên Phong|Huyện Yên Phong, Bắc Ninh: Thị trấn Chờ; Xã Đông Tiến; Xã Trung Nghĩa; Xã Long Châu
Xã Yên Thế|Huyện Yên Thế, Bắc Giang: Xã Đồng Tâm; Xã Tân Hiệp; Xã Đồng Lạc; Thị trấn Phồn Xương; Xã Tân Sỏi
Xã Yên Trung|Huyện Yên Phong, Bắc Ninh: Xã Dũng Liệt; Xã Yên Trung
Xã Yên Định|Huyện Sơn Động, Bắc Giang: Xã Cẩm Đàn; Xã Yên Định
Phường Đa Mai|Thành phố Bắc Giang, Bắc Giang: Phường Mỹ Độ; Phường Song Mai; Phường Đa Mai; Phường Tân Mỹ|Huyện Tân Yên, Bắc Giang: Xã Quế Nham
Phường Đào Viên|Thị xã Quế Võ, Bắc Ninh: Phường Phù Lương; Xã Ngọc Xá; Xã Đào Viên
Xã Đèo Gia|Huyện Lục Ngạn, Bắc Giang: Xã Tân Lập; Xã Đèo Gia
Xã Đông Cứu|Huyện Gia Bình, Bắc Ninh: Xã Giang Sơn; Xã Lãng Ngâm; Xã Đông Cứu
Xã Đông Phú|Huyện Lục Nam, Bắc Giang: Xã Đông Hưng; Xã Đông Phú
Xã Đại Lai|Huyện Gia Bình, Bắc Ninh: Xã Đại Lai; Xã Song Giang
Xã Đại Sơn|Huyện Sơn Động, Bắc Giang: Xã Đại Sơn; Xã Phúc Sơn; Xã Giáo Liêm
Xã Đại Đồng|Huyện Tiên Du, Bắc Ninh: Xã Hoàn Sơn; Xã Đại Đồng; Xã Tri Phương
Xã Đồng Kỳ|Huyện Yên Thế, Bắc Giang: Xã Đồng Vương; Xã Đồng Hưu; Xã Đồng Kỳ
Phường Đồng Nguyên|Thành phố Từ Sơn, Bắc Ninh: Phường Đồng Kỵ; Phường Trang Hạ; Phường Đồng Nguyên
Xã Đồng Việt|Thành phố Bắc Giang, Bắc Giang: Xã Đức Giang; Xã Đồng Việt; Xã Đồng Phúc
''',
    'Cao Bằng': '''
Xã Bạch Đằng|Huyện Hòa An, Cao Bằng: Xã Bạch Đằng; Xã Bình Dương|Huyện Nguyên Bình, Cao Bằng: Xã Thịnh Vượng
Xã Bảo Lâm|Huyện Bảo Lâm, Cao Bằng: Thị trấn Pác Miầu; Xã Vĩnh Phong; Xã Mông Ân
Xã Bảo Lạc|Huyện Bảo Lạc, Cao Bằng: Thị trấn Bảo Lạc; Xã Bảo Toàn; Xã Hồng Trị
Xã Bế Văn Đàn|Huyện Quảng Hòa, Cao Bằng: Xã Hồng Quang; Xã Bế Văn Đàn; Xã Cách Linh
Xã Ca Thành|Huyện Nguyên Bình, Cao Bằng: Xã Yên Lạc; Xã Ca Thành
Xã Canh Tân|Huyện Thạch An, Cao Bằng: Xã Canh Tân; Xã Đức Thông
Xã Cô Ba|Huyện Bảo Lạc, Cao Bằng: Xã Thượng Hà; Xã Cô Ba
Xã Cần Yên|Huyện Hà Quảng, Cao Bằng: Xã Cần Yên; Xã Cần Nông; Xã Lương Thông
Xã Cốc Pàng|Huyện Bảo Lâm, Cao Bằng: Xã Đức Hạnh|Huyện Bảo Lạc, Cao Bằng: Xã Cốc Pàng
Xã Huy Giáp|Huyện Bảo Lạc, Cao Bằng: Xã Huy Giáp; Xã Đình Phùng
Xã Hà Quảng|Huyện Hà Quảng, Cao Bằng: Xã Hồng Sỹ; Xã Mã Ba; Xã Ngọc Đào
Xã Hòa An|Huyện Hòa An, Cao Bằng: Thị trấn Nước Hai; Xã Đại Tiến; Xã Hồng Việt
Xã Hưng Đạo|Huyện Bảo Lạc, Cao Bằng: Xã Kim Cúc; Xã Hưng Đạo; Xã Hưng Thịnh
Xã Hạ Lang|Huyện Hạ Lang, Cao Bằng: Thị trấn Thanh Nhật; Xã Thống Nhất; Xã Thị Hoa
Xã Hạnh Phúc|Huyện Quảng Hòa, Cao Bằng: Xã Tự Do; Xã Ngọc Động; Xã Hạnh Phúc
Xã Khánh Xuân|Huyện Bảo Lạc, Cao Bằng: Xã Khánh Xuân; Xã Phan Thanh
Xã Kim Đồng|Huyện Hòa An, Cao Bằng: Xã Hồng Nam|Huyện Thạch An, Cao Bằng: Xã Kim Đồng; Xã Thái Cường
Xã Lý Bôn|Huyện Bảo Lâm, Cao Bằng: Xã Lý Bôn; Xã Vĩnh Quang
Xã Lý Quốc|Huyện Hạ Lang, Cao Bằng: Xã Minh Long; Xã Lý Quốc; Xã Đồng Loan
Xã Lũng Nặm|Huyện Hà Quảng, Cao Bằng: Xã Lũng Nặm; Xã Thượng Thôn
Xã Minh Khai|Huyện Thạch An, Cao Bằng: Xã Minh Khai; Xã Quang Trọng
Xã Minh Tâm|Huyện Hòa An, Cao Bằng: Xã Trương Lương|Huyện Nguyên Bình, Cao Bằng: Xã Minh Tâm
Xã Nam Quang|Huyện Bảo Lâm, Cao Bằng: Xã Nam Cao; Xã Nam Quang
Xã Nam Tuấn|Huyện Hòa An, Cao Bằng: Xã Dân Chủ; Xã Nam Tuấn; Xã Đức Long
Xã Nguyên Bình|Huyện Nguyên Bình, Cao Bằng: Thị trấn Nguyên Bình; Xã Thể Dục; Xã Vũ Minh
Xã Nguyễn Huệ|Huyện Hòa An, Cao Bằng: Xã Ngũ Lão; Xã Nguyễn Huệ; Xã Quang Trung
Phường Nùng Trí Cao|Thành phố Cao Bằng, Cao Bằng: Phường Sông Bằng; Phường Ngọc Xuân; Xã Vĩnh Quang
Xã Phan Thanh|Huyện Nguyên Bình, Cao Bằng: Xã Mai Long; Xã Phan Thanh
Xã Phục Hòa|Huyện Quảng Hòa, Cao Bằng: Thị trấn Tà Lùng; Xã Đại Sơn; Thị trấn Hòa Thuận; Xã Mỹ Hưng
Xã Quang Hán|Huyện Trùng Khánh, Cao Bằng: Xã Quang Hán; Xã Quang Vinh
Xã Quang Long|Huyện Hạ Lang, Cao Bằng: Xã Thắng Lợi; Xã Đức Quang; Xã Quang Long
Xã Quang Trung|Huyện Trùng Khánh, Cao Bằng: Xã Tri Phương; Xã Xuân Nội; Xã Quang Trung
Xã Quảng Lâm|Huyện Bảo Lâm, Cao Bằng: Xã Quảng Lâm; Xã Thạch Lâm
Xã Quảng Uyên|Huyện Quảng Hòa, Cao Bằng: Thị trấn Quảng Uyên; Xã Phi Hải; Xã Phúc Sen; Xã Chí Thảo
Xã Sơn Lộ|Huyện Bảo Lạc, Cao Bằng: Xã Sơn Lập; Xã Sơn Lộ
Xã Tam Kim|Huyện Nguyên Bình, Cao Bằng: Xã Hoa Thám; Xã Tam Kim; Xã Hưng Đạo
Xã Thanh Long|Huyện Hà Quảng, Cao Bằng: Xã Ngọc Động; Xã Yên Sơn; Xã Thanh Long
Xã Thành Công|Huyện Nguyên Bình, Cao Bằng: Xã Quang Thành; Xã Thành Công
Xã Thông Nông|Huyện Hà Quảng, Cao Bằng: Thị trấn Thông Nông; Xã Đa Thông; Xã Lương Can
Xã Thạch An|Huyện Quảng Hòa, Cao Bằng: Xã Tiên Thành|Huyện Thạch An, Cao Bằng: Xã Vân Trình; Xã Lê Lai
Phường Thục Phán|Thành phố Cao Bằng, Cao Bằng: Phường Sông Hiến; Phường Hợp Giang; Phường Đề Thám; Xã Hưng Đạo|Huyện Hòa An, Cao Bằng: Xã Hoàng Tung
Xã Trà Lĩnh|Huyện Trùng Khánh, Cao Bằng: Thị trấn Trà Lĩnh; Xã Cao Chương|Huyện Quảng Hòa, Cao Bằng: Xã Quốc Toản
Xã Trùng Khánh|Huyện Trùng Khánh, Cao Bằng: Thị trấn Trùng Khánh; Xã Khâm Thành; Xã Lăng Hiếu; Xã Đức Hồng
Xã Trường Hà|Huyện Hà Quảng, Cao Bằng: Thị trấn Xuân Hòa; Xã Trường Hà; Xã Sóc Hà; Xã Quý Quân
Phường Tân Giang|Thành phố Cao Bằng, Cao Bằng: Phường Tân Giang; Phường Hòa Chung; Phường Duyệt Trung; Xã Chu Trinh|Huyện Hòa An, Cao Bằng: Xã Lê Chung
Xã Tĩnh Túc|Huyện Nguyên Bình, Cao Bằng: Thị trấn Tĩnh Túc; Xã Triệu Nguyên; Xã Vũ Nông
Xã Tổng Cọt|Huyện Hà Quảng, Cao Bằng: Xã Cải Viên; Xã Nội Thôn; Xã Tổng Cọt
Xã Vinh Quý|Huyện Hạ Lang, Cao Bằng: Xã Kim Loan; Xã An Lạc; Xã Vinh Quý; Xã Cô Ngân
Xã Xuân Trường|Huyện Bảo Lạc, Cao Bằng: Xã Xuân Trường; Xã Hồng An
Xã Yên Thổ|Huyện Bảo Lâm, Cao Bằng: Xã Thái Học; Xã Thái Sơn; Xã Yên Thổ
Xã Đoài Dương|Huyện Trùng Khánh, Cao Bằng: Xã Trung Phúc; Xã Cao Thăng; Xã Đoài Dương
Xã Đàm Thủy|Huyện Trùng Khánh, Cao Bằng: Xã Đàm Thủy; Xã Chí Viễn; Xã Phong Châu
Xã Đình Phong|Huyện Trùng Khánh, Cao Bằng: Xã Ngọc Khê; Xã Ngọc Côn; Xã Phong Nặm; Xã Đình Phong
Xã Đông Khê|Huyện Thạch An, Cao Bằng: Thị trấn Đông Khê; Xã Trọng Con; Xã Đức Xuân
Xã Độc Lập|Huyện Quảng Hòa, Cao Bằng: Xã Quảng Hưng; Xã Độc Lập; Xã Cai Bộ
Xã Đức Long|Huyện Thạch An, Cao Bằng: Xã Thụy Hùng; Xã Đức Long; Xã Lê Lợi
''',
    'Cà Mau': '''
Xã An Trạch|Huyện Đông Hải, Bạc Liêu: Xã An Trạch; Xã An Trạch A
Phường An Xuyên|Thành phố Cà Mau, Cà Mau: Phường 9; Phường 2; Phường 1; Phường Tân Xuyên; Xã An Xuyên
Xã Biển Bạch|Huyện Thới Bình, Cà Mau: Xã Biển Bạch; Xã Tân Bằng; Xã Biển Bạch Đông
Phường Bạc Liêu|Thành phố Bạc Liêu, Bạc Liêu: Phường 2; Phường 3; Phường 7; Phường 1; Phường 8
Xã Châu Thới|Huyện Vĩnh Lợi, Bạc Liêu: Xã Vĩnh Hưng; Xã Vĩnh Hưng A; Xã Châu Thới
Xã Cái Nước|Huyện Cái Nước, Cà Mau: Thị trấn Cái Nước; Xã Đông Hưng*; Xã Đông Thới*; Xã Tân Hưng Đông*; Xã Trần Thới
Xã Cái Đôi Vàm|Huyện Phú Tân, Cà Mau: Thị trấn Cái Đôi Vàm; Xã Nguyễn Việt Khái
Phường Giá Rai|Thị xã Giá Rai, Bạc Liêu: Phường 1; Phường Hộ Phòng; Xã Phong Thạnh; Xã Phong Thạnh A
Xã Gành Hào|Huyện Đông Hải, Bạc Liêu: Thị trấn Gành Hào; Xã Long Điền Tây
Phường Hiệp Thành|Thành phố Bạc Liêu, Bạc Liêu: Phường Nhà Mát; Xã Vĩnh Trạch Đông; Xã Hiệp Thành
Xã Hòa Bình|Huyện Vĩnh Lợi, Bạc Liêu: Xã Long Thạnh|Huyện Hòa Bình, Bạc Liêu: Thị trấn Hòa Bình; Xã Vĩnh Mỹ A
Phường Hòa Thành|Thành phố Cà Mau, Cà Mau: Phường 6*; Phường 7*; Xã Tắc Vân*; Xã Định Bình*; Xã Hòa Thành; Xã Hòa Tân
Xã Hưng Hội|Huyện Vĩnh Lợi, Bạc Liêu: Xã Hưng Thành; Xã Hưng Hội
Xã Hưng Mỹ|Huyện Cái Nước, Cà Mau: Xã Hưng Mỹ; Xã Hòa Mỹ*; Xã Tân Hưng Đông*
Xã Hồ Thị Kỷ|Huyện Thới Bình, Cà Mau: Xã Hồ Thị Kỷ
Xã Hồng Dân|Huyện Hồng Dân, Bạc Liêu: Thị trấn Ngan Dừa; Xã Ninh Hòa; Xã Lộc Ninh
Xã Khánh An|Huyện U Minh, Cà Mau: Xã Nguyễn Phích*; Xã Khánh An
Xã Khánh Bình|Huyện Trần Văn Thời, Cà Mau: Xã Khánh Bình; Xã Khánh Bình Đông
Xã Khánh Hưng|Huyện Trần Văn Thời, Cà Mau: Xã Khánh Hưng; Xã Khánh Hải
Xã Khánh Lâm|Huyện U Minh, Cà Mau: Xã Nguyễn Phích*; Xã Khánh Lâm*; Xã Khánh Hội
Xã Long Điền|Huyện Đông Hải, Bạc Liêu: Xã Long Điền; Xã Điền Hải
Phường Láng Tròn|Thị xã Giá Rai, Bạc Liêu: Xã Phong Thạnh Đông; Phường Láng Tròn; Xã Phong Tân
Phường Lý Văn Lâm|Thành phố Cà Mau, Cà Mau: Phường 8; Xã Lý Văn Lâm|Huyện Trần Văn Thời, Cà Mau: Xã Lợi An*
Xã Lương Thế Trân|Huyện Trần Văn Thời, Cà Mau: Xã Lợi An*|Huyện Cái Nước, Cà Mau: Xã Thạnh Phú; Xã Lương Thế Trân; Xã Phú Hưng
Xã Nguyễn Phích|Huyện U Minh, Cà Mau: Thị trấn U Minh; Xã Khánh Thuận*; Xã Nguyễn Phích*
Xã Nguyễn Việt Khái|Huyện Phú Tân, Cà Mau: Xã Việt Thắng; Xã Tân Hưng Tây; Xã Rạch Chèo
Xã Ninh Quới|Huyện Hồng Dân, Bạc Liêu: Xã Ninh Quới; Xã Ninh Quới A
Xã Ninh Thạnh Lợi|Huyện Hồng Dân, Bạc Liêu: Xã Ninh Thạnh Lợi A; Xã Ninh Thạnh Lợi
Xã Năm Căn|Huyện Năm Căn, Cà Mau: Thị Trấn Năm Căn*; Xã Hàm Rồng*; Xã Hàng Vịnh
Xã Phan Ngọc Hiển|Huyện Ngọc Hiển, Cà Mau: Xã Viên An Đông; Thị trấn Rạch Gốc; Xã Tân Ân*
Xã Phong Hiệp|Huyện Phước Long, Bạc Liêu: Xã Phong Thạnh Tây A; Xã Phong Thạnh Tây B
Xã Phong Thạnh|Thị xã Giá Rai, Bạc Liêu: Xã Tân Phong; Xã Phong Thạnh Tây; Xã Tân Thạnh
Xã Phú Mỹ|Huyện Cái Nước, Cà Mau: Xã Hòa Mỹ*|Huyện Phú Tân, Cà Mau: Xã Phú Thuận; Xã Phú Mỹ
Xã Phú Tân|Huyện Phú Tân, Cà Mau: Xã Phú Tân; Xã Tân Hải
Xã Phước Long|Huyện Phước Long, Bạc Liêu: Thị trấn Phước Long; Xã Vĩnh Phú Đông
Xã Quách Phẩm|Huyện Đầm Dơi, Cà Mau: Xã Quách Phẩm Bắc; Xã Quách Phẩm
Xã Sông Đốc|Huyện Trần Văn Thời, Cà Mau: Thị trấn Sông Đốc; Xã Phong Điền*
Xã Tam Giang|Huyện Năm Căn, Cà Mau: Xã Hiệp Tùng; Xã Tam Giang; Xã Tam Giang Đông
Xã Thanh Tùng|Huyện Đầm Dơi, Cà Mau: Xã Thanh Tùng; Xã Ngọc Chánh
Xã Thới Bình|Huyện Thới Bình, Cà Mau: Thị trấn Thới Bình; Xã Thới Bình
Xã Trí Phải|Huyện Thới Bình, Cà Mau: Xã Trí Phải; Xã Trí Lực; Xã Tân Phú
Xã Trần Phán|Huyện Đầm Dơi, Cà Mau: Xã Trần Phán; Xã Tân Trung
Xã Trần Văn Thời|Huyện Trần Văn Thời, Cà Mau: Thị trấn Trần Văn Thời; Xã Trần Hợi*; Xã Khánh Lộc; Xã Lợi An*; Xã Phong Điền*; Xã Phong Lạc
Xã Tân Hưng|Huyện Cái Nước, Cà Mau: Xã Tân Hưng; Xã Hòa Mỹ*; Xã Đông Hưng*; Xã Đông Thới*
Xã Tân Lộc|Huyện Thới Bình, Cà Mau: Xã Tân Lộc Bắc; Xã Tân Lộc; Xã Tân Lộc Đông
Xã Tân Thuận|Huyện Đầm Dơi, Cà Mau: Xã Tân Đức; Xã Tân Thuận
Phường Tân Thành|Thành phố Cà Mau, Cà Mau: Phường 5; Phường 6*; Phường 7*; Phường Tân Thành; Xã Tân Thành; Xã Tắc Vân*; Xã Định Bình*
Xã Tân Tiến|Huyện Đầm Dơi, Cà Mau: Xã Tân Tiến; Xã Nguyễn Huân
Xã Tân Ân|Huyện Ngọc Hiển, Cà Mau: Xã Tam Giang Tây; Xã Tân Ân Tây
Xã Tạ An Khương|Huyện Đầm Dơi, Cà Mau: Xã Tạ An Khương*; Xã Tạ An Khương Đông; Xã Tạ An Khương Nam
Xã U Minh|Huyện U Minh, Cà Mau: Xã Khánh Hòa; Xã Khánh Thuận*; Xã Khánh Tiến; Xã Khánh Lâm*
Xã Vĩnh Hậu|Huyện Hòa Bình, Bạc Liêu: Xã Vĩnh Hậu; Xã Vĩnh Hậu A; Xã Vĩnh Thịnh
Xã Vĩnh Lộc|Huyện Hồng Dân, Bạc Liêu: Xã Vĩnh Lộc; Xã Vĩnh Lộc A
Xã Vĩnh Lợi|Huyện Vĩnh Lợi, Bạc Liêu: Thị trấn Châu Hưng; Xã Châu Hưng A
Xã Vĩnh Mỹ|Huyện Hòa Bình, Bạc Liêu: Xã Minh Diệu; Xã Vĩnh Bình; Xã Vĩnh Mỹ B
Xã Vĩnh Phước|Huyện Phước Long, Bạc Liêu: Xã Vĩnh Phú Tây; Xã Phước Long
Xã Vĩnh Thanh|Huyện Phước Long, Bạc Liêu: Xã Hưng Phú; Xã Vĩnh Thanh
Phường Vĩnh Trạch|Thành phố Bạc Liêu, Bạc Liêu: Phường 5; Xã Vĩnh Trạch
Xã Đá Bạc|Huyện Trần Văn Thời, Cà Mau: Xã Khánh Bình Tây Bắc; Xã Khánh Bình Tây; Xã Trần Hợi*
Xã Đông Hải|Huyện Đông Hải, Bạc Liêu: Xã Long Điền Đông; Xã Long Điền Đông A
Xã Đất Mũi|Huyện Ngọc Hiển, Cà Mau: Xã Viên An*; Xã Tân Ân*; Xã Đất Mũi
Xã Đất Mới|Huyện Năm Căn, Cà Mau: Thị Trấn Năm Căn*; Xã Hàm Rồng*; Xã Đất Mới; Xã Lâm Hải|Huyện Ngọc Hiển, Cà Mau: Xã Viên An*
Xã Đầm Dơi|Huyện Đầm Dơi, Cà Mau: Thị trấn Đầm Dơi; Xã Tạ An Khương*; Xã Tân Duyệt; Xã Tân Dân
Xã Định Thành|Huyện Đông Hải, Bạc Liêu: Xã An Phúc; Xã Định Thành; Xã Định Thành A
''',
    'Cần Thơ': '''
Phường An Bình|Quận Ninh Kiều, Cần Thơ: Phường An Bình|Quận Bình Thủy, Cần Thơ: Phường Long Tuyền*|Huyện Phong Điền, Cần Thơ: Xã Mỹ Khánh
Xã An Lạc Thôn|Huyện Kế Sách, Sóc Trăng: Thị trấn An Lạc Thôn; Xã Xuân Hòa; Xã Trinh Phú
Xã An Ninh|Huyện Châu Thành, Sóc Trăng: Xã An Hiệp; Xã An Ninh
Xã An Thạnh|Huyện Cù Lao Dung, Sóc Trăng: Thị trấn Cù Lao Dung; Xã An Thạnh 1; Xã An Thạnh Tây; Xã An Thạnh Đông
Phường Bình Thủy|Quận Bình Thủy, Cần Thơ: Phường Bình Thủy; Phường An Thới; Phường Bùi Hữu Nghĩa*
Xã Châu Thành|Huyện Châu Thành, Hậu Giang: Thị trấn Ngã Sáu; Xã Đông Phú; Thị trấn Mái Dầm
Phường Cái Khế|Quận Ninh Kiều, Cần Thơ: Phường Cái Khế; Phường An Hòa|Quận Bình Thủy, Cần Thơ: Phường Bùi Hữu Nghĩa*
Phường Cái Răng|Quận Cái Răng, Cần Thơ: Phường Lê Bình; Phường Hưng Thạnh; Phường Ba Láng; Phường Thường Thạnh
Xã Cù Lao Dung|Huyện Cù Lao Dung, Sóc Trăng: Xã Đại Ân 1; Xã An Thạnh 2; Xã An Thạnh 3; Xã An Thạnh Nam
Xã Cờ Đỏ|Huyện Cờ Đỏ, Cần Thơ: Thị trấn Cờ Đỏ; Xã Thới Đông; Xã Thới Xuân
Xã Gia Hòa|Huyện Mỹ Xuyên, Sóc Trăng: Xã Thạnh Quới; Xã Gia Hòa 2
Xã Hiệp Hưng|Huyện Phụng Hiệp, Hậu Giang: Thị trấn Cây Dương; Xã Hiệp Hưng
Xã Hòa An|Huyện Phụng Hiệp, Hậu Giang: Thị trấn Kinh Cùng; Xã Hòa An
Xã Hòa Tú|Huyện Mỹ Xuyên, Sóc Trăng: Xã Hòa Tú 1; Xã Hòa Tú 2
Phường Hưng Phú|Quận Cái Răng, Cần Thơ: Phường Hưng Phú; Phường Phú Thứ; Phường Tân Phú
Xã Hỏa Lựu|Thành phố Vị Thanh, Hậu Giang: Xã Hỏa Lựu; Xã Tân Tiến; Xã Hỏa Tiến
Xã Hồ Đắc Kiện|Huyện Châu Thành, Sóc Trăng: Xã Hồ Đắc Kiện; Xã Thiện Mỹ
Phường Khánh Hòa|Thị xã Vĩnh Châu, Sóc Trăng: Xã Hòa Đông; Phường Khánh Hòa; Xã Vĩnh Hiệp
Xã Kế Sách|Huyện Kế Sách, Sóc Trăng: Thị trấn Kế Sách; Xã Kế Thành; Xã Kế An
Xã Lai Hòa|Thị xã Vĩnh Châu, Sóc Trăng: Xã Lai Hòa
Xã Liêu Tú|Huyện Trần Đề, Sóc Trăng: Xã Liêu Tú; Xã Viên Bình
Phường Long Bình|Thị xã Long Mỹ, Hậu Giang: Phường Bình Thạnh; Xã Long Bình; Phường Vĩnh Tường
Xã Long Hưng|Huyện Mỹ Tú, Sóc Trăng: Xã Long Hưng; Xã Hưng Phú
Phường Long Mỹ|Thị xã Long Mỹ, Hậu Giang: Phường Thuận An; Xã Long Trị; Xã Long Trị A
Xã Long Phú|Huyện Long Phú, Sóc Trăng: Thị trấn Long Phú; Xã Long Phú
Phường Long Phú 1|Thị xã Long Mỹ, Hậu Giang: Phường Trà Lồng; Xã Long Phú; Xã Tân Phú
Phường Long Tuyền|Quận Bình Thủy, Cần Thơ: Phường Long Hòa; Phường Long Tuyền*
Xã Lâm Tân|Huyện Thạnh Trị, Sóc Trăng: Xã Lâm Tân; Xã Lâm Kiết; Xã Tuân Tức
Xã Lương Tâm|Huyện Long Mỹ, Hậu Giang: Xã Lương Tâm; Xã Lương Nghĩa
Xã Lịch Hội Thượng|Huyện Trần Đề, Sóc Trăng: Xã Lịch Hội Thượng; Thị trấn Lịch Hội Thượng
Xã Mỹ Hương|Huyện Mỹ Tú, Sóc Trăng: Xã Mỹ Hương; Xã Thuận Hưng; Xã Phú Mỹ
Xã Mỹ Phước|Huyện Mỹ Tú, Sóc Trăng: Xã Mỹ Phước
Phường Mỹ Quới|Thị xã Ngã Năm, Sóc Trăng: Phường 3; Xã Mỹ Bình; Xã Mỹ Quới
Xã Mỹ Tú|Huyện Mỹ Tú, Sóc Trăng: Thị trấn Huỳnh Hữu Nghĩa; Xã Mỹ Tú; Xã Mỹ Thuận
Phường Mỹ Xuyên|Thành phố Sóc Trăng, Sóc Trăng: Phường 10|Huyện Mỹ Xuyên, Sóc Trăng: Thị trấn Mỹ Xuyên; Xã Đại Tâm
Phường Ngã Bảy|Thành phố Ngã Bảy, Hậu Giang: Phường Ngã Bảy; Phường Lái Hiếu; Phường Hiệp Thành
Phường Ngã Năm|Thị xã Ngã Năm, Sóc Trăng: Phường 1; Phường 2; Xã Vĩnh Quới
Xã Ngọc Tố|Huyện Mỹ Xuyên, Sóc Trăng: Xã Tham Đôn; Xã Ngọc Đông; Xã Ngọc Tố
Xã Nhu Gia|Huyện Mỹ Xuyên, Sóc Trăng: Xã Thạnh Phú; Xã Gia Hòa 1
Xã Nhơn Mỹ|Huyện Kế Sách, Sóc Trăng: Xã Nhơn Mỹ; Xã An Mỹ|Huyện Long Phú, Sóc Trăng: Xã Song Phụng
Xã Nhơn Ái|Huyện Phong Điền, Cần Thơ: Xã Nhơn Ái; Xã Nhơn Nghĩa
Phường Ninh Kiều|Quận Ninh Kiều, Cần Thơ: Phường Thới Bình; Phường Tân An; Phường Xuân Khánh
Xã Phong Nẫm|Huyện Kế Sách, Sóc Trăng: Xã Phong Nẫm
Xã Phong Điền|Huyện Phong Điền, Cần Thơ: Thị trấn Phong Điền; Xã Giai Xuân; Xã Tân Thới
Xã Phú Hữu|Huyện Châu Thành, Hậu Giang: Xã Phú Hữu; Xã Phú Tân; Xã Đông Phước
Xã Phú Lộc|Huyện Thạnh Trị, Sóc Trăng: Thị trấn Phú Lộc; Thị trấn Hưng Lợi; Xã Thạnh Trị
Phường Phú Lợi|Thành phố Sóc Trăng, Sóc Trăng: Phường 2; Phường 4; Phường 3; Phường 1
Xã Phú Tâm|Huyện Châu Thành, Sóc Trăng: Thị trấn Châu Thành; Xã Phú Tâm
Xã Phương Bình|Huyện Phụng Hiệp, Hậu Giang: Xã Phương Bình; Xã Phương Phú
Phường Phước Thới|Quận Ô Môn, Cần Thơ: Phường Phước Thới; Phường Trường Lạc
Xã Phụng Hiệp|Huyện Phụng Hiệp, Hậu Giang: Xã Phụng Hiệp; Xã Hòa Mỹ
Phường Sóc Trăng|Thành phố Sóc Trăng, Sóc Trăng: Phường 5; Phường 7; Phường 8; Phường 6
Xã Thuận Hòa|Huyện Châu Thành, Sóc Trăng: Xã Thuận Hòa; Xã Phú Tân
Phường Thuận Hưng|Quận Thốt Nốt, Cần Thơ: Phường Thốt Nốt*; Phường Trung Kiên; Phường Thuận Hưng
Xã Thạnh An|Huyện Vĩnh Thạnh, Cần Thơ: Thị trấn Thạnh An; Xã Thạnh Thắng; Xã Thạnh Lợi
Xã Thạnh Hòa|Huyện Phụng Hiệp, Hậu Giang: Xã Thạnh Hòa; Xã Long Thạnh; Xã Tân Long
Xã Thạnh Phú|Huyện Cờ Đỏ, Cần Thơ: Xã Thạnh Phú
Xã Thạnh Quới|Huyện Vĩnh Thạnh, Cần Thơ: Xã Thạnh An; Xã Thạnh Tiến; Xã Thạnh Quới
Xã Thạnh Thới An|Huyện Trần Đề, Sóc Trăng: Xã Thạnh Thới An; Xã Thạnh Thới Thuận
Xã Thạnh Xuân|Huyện Châu Thành A, Hậu Giang: Thị trấn Rạch Gòi; Xã Thạnh Xuân; Xã Tân Phú Thạnh
Phường Thốt Nốt|Quận Thốt Nốt, Cần Thơ: Phường Thốt Nốt*; Phường Thới Thuận; Phường Thuận An
Xã Thới An Hội|Huyện Kế Sách, Sóc Trăng: Xã An Lạc Tây; Xã Thới An Hội
Phường Thới An Đông|Quận Bình Thủy, Cần Thơ: Phường Trà An; Phường Trà Nóc; Phường Thới An Đông
Xã Thới Hưng|Huyện Cờ Đỏ, Cần Thơ: Xã Thới Hưng
Xã Thới Lai|Huyện Thới Lai, Cần Thơ: Thị trấn Thới Lai; Xã Thới Tân; Xã Trường Thắng
Phường Thới Long|Quận Ô Môn, Cần Thơ: Phường Thới Long; Phường Long Hưng|Quận Thốt Nốt, Cần Thơ: Phường Tân Hưng
Xã Trung Hưng|Huyện Cờ Đỏ, Cần Thơ: Xã Trung Thạnh; Xã Trung Hưng
Phường Trung Nhứt|Quận Thốt Nốt, Cần Thơ: Phường Trung Nhứt; Phường Thạnh Hòa|Huyện Cờ Đỏ, Cần Thơ: Xã Trung An
Xã Trường Khánh|Huyện Long Phú, Sóc Trăng: Xã Hậu Thạnh; Xã Trường Khánh; Xã Phú Hữu
Xã Trường Long|Huyện Phong Điền, Cần Thơ: Xã Trường Long
Xã Trường Long Tây|Huyện Châu Thành A, Hậu Giang: Xã Trường Long Tây; Xã Trường Long A
Xã Trường Thành|Huyện Thới Lai, Cần Thơ: Xã Tân Thạnh; Xã Định Môn; Xã Trường Thành
Xã Trường Xuân|Huyện Thới Lai, Cần Thơ: Xã Trường Xuân; Xã Trường Xuân A; Xã Trường Xuân B
Xã Trần Đề|Huyện Trần Đề, Sóc Trăng: Xã Đại Ân 2; Thị trấn Trần Đề; Xã Trung Bình
Xã Tài Văn|Huyện Trần Đề, Sóc Trăng: Xã Tài Văn; Xã Viên An
Phường Tân An|Quận Ninh Kiều, Cần Thơ: Phường Hưng Lợi; Phường An Khánh
Xã Tân Bình|Huyện Phụng Hiệp, Hậu Giang: Xã Tân Bình; Xã Bình Thành
Xã Tân Hòa|Huyện Châu Thành A, Hậu Giang: Thị trấn Một Ngàn; Xã Tân Hòa; Thị trấn Bảy Ngàn; Xã Nhơn Nghĩa A
Xã Tân Long|Thị xã Ngã Năm, Sóc Trăng: Xã Tân Long; Xã Long Bình|Huyện Thạnh Trị, Sóc Trăng: Xã Thạnh Tân
Phường Tân Lộc|Quận Thốt Nốt, Cần Thơ: Phường Tân Lộc
Xã Tân Phước Hưng|Huyện Phụng Hiệp, Hậu Giang: Xã Tân Phước Hưng; Thị trấn Búng Tàu
Xã Tân Thạnh|Huyện Long Phú, Sóc Trăng: Xã Tân Hưng; Xã Châu Khánh; Xã Tân Thạnh
Phường Vĩnh Châu|Thị xã Vĩnh Châu, Sóc Trăng: Phường 1; Xã Lạc Hòa; Phường 2
Xã Vĩnh Hải|Thị xã Vĩnh Châu, Sóc Trăng: Xã Vĩnh Hải
Xã Vĩnh Lợi|Huyện Thạnh Trị, Sóc Trăng: Xã Vĩnh Thành; Xã Vĩnh Lợi; Xã Châu Hưng
Phường Vĩnh Phước|Thị xã Vĩnh Châu, Sóc Trăng: Phường Vĩnh Phước; Xã Vĩnh Tân
Xã Vĩnh Thuận Đông|Huyện Vị Thủy, Hậu Giang: Xã Vị Thủy; Xã Vĩnh Thuận Tây|Huyện Long Mỹ, Hậu Giang: Xã Vĩnh Thuận Đông
Xã Vĩnh Thạnh|Huyện Vĩnh Thạnh, Cần Thơ: Thị trấn Vĩnh Thạnh; Xã Thạnh Mỹ; Xã Thạnh Lộc
Xã Vĩnh Trinh|Huyện Vĩnh Thạnh, Cần Thơ: Xã Vĩnh Bình; Xã Vĩnh Trinh
Xã Vĩnh Tường|Huyện Vị Thủy, Hậu Giang: Xã Vĩnh Trung; Xã Vĩnh Tường
Xã Vĩnh Viễn|Huyện Long Mỹ, Hậu Giang: Thị trấn Vĩnh Viễn; Xã Vĩnh Viễn A
Phường Vị Thanh|Thành phố Vị Thanh, Hậu Giang: Phường I; Phường III; Phường VII
Xã Vị Thanh 1|Huyện Vị Thủy, Hậu Giang: Xã Vị Đông; Xã Vị Thanh; Xã Vị Bình
Xã Vị Thủy|Huyện Vị Thủy, Hậu Giang: Thị trấn Nàng Mau; Xã Vị Trung; Xã Vị Thắng
Phường Vị Tân|Thành phố Vị Thanh, Hậu Giang: Phường IV; Phường V; Xã Vị Tân
Xã Xà Phiên|Huyện Long Mỹ, Hậu Giang: Xã Thuận Hưng; Xã Thuận Hòa; Xã Xà Phiên
Phường Ô Môn|Quận Ô Môn, Cần Thơ: Phường Châu Văn Liêm; Phường Thới Hòa; Phường Thới An|Huyện Thới Lai, Cần Thơ: Xã Thới Thạnh
Xã Đông Hiệp|Huyện Cờ Đỏ, Cần Thơ: Xã Đông Hiệp; Xã Đông Thắng|Huyện Thới Lai, Cần Thơ: Xã Xuân Thắng
Xã Đông Phước|Huyện Châu Thành A, Hậu Giang: Thị trấn Cái Tắc|Huyện Châu Thành, Hậu Giang: Xã Đông Thạnh; Xã Đông Phước A
Xã Đông Thuận|Huyện Thới Lai, Cần Thơ: Xã Đông Bình; Xã Đông Thuận
Xã Đại Hải|Huyện Kế Sách, Sóc Trăng: Xã Ba Trinh; Xã Đại Hải
Xã Đại Ngãi|Huyện Long Phú, Sóc Trăng: Thị trấn Đại Ngãi; Xã Long Đức
Phường Đại Thành|Thành phố Ngã Bảy, Hậu Giang: Phường Hiệp Lợi; Xã Đại Thành; Xã Tân Thành
''',
    'Gia Lai': '''
Xã Al Bá|Huyện Chư Sê, Gia Lai: Xã AL Bá; Xã Kông HTok; Xã AYun
Phường An Bình|Thị xã An Khê, Gia Lai: Phường An Bình|Huyện Đăk Pơ, Gia Lai: Xã Cư An; Xã Tân An
Xã An Hòa|Huyện An Lão, Bình Định: Xã An Hòa; Xã An Quang; Xã An Nghĩa*
Phường An Khê|Thị xã An Khê, Gia Lai: Phường Tây Sơn; Phường An Phú; Phường An Tân; Phường An Phước; Phường Ngô Mây; Xã Thành An
Xã An Lão|Huyện An Lão, Bình Định: Thị trấn An Lão; Xã An Hưng; Xã An Tân
Xã An Lương|Huyện Phù Mỹ, Bình Định: Xã Mỹ Thành; Xã Mỹ Chánh; Xã Mỹ Cát
Phường An Nhơn|Thị xã An Nhơn, Bình Định: Phường Đập Đá; Xã Nhơn Mỹ; Xã Nhơn Hậu
Phường An Nhơn Bắc|Thị xã An Nhơn, Bình Định: Phường Nhơn Thành; Xã Nhơn Hạnh; Xã Nhơn Phong
Phường An Nhơn Nam|Thị xã An Nhơn, Bình Định: Phường Nhơn Hòa; Xã Nhơn Thọ
Xã An Nhơn Tây|Thị xã An Nhơn, Bình Định: Xã Nhơn Lộc; Xã Nhơn Tân
Phường An Nhơn Đông|Thị xã An Nhơn, Bình Định: Xã Nhơn An; Phường Nhơn Hưng
Phường An Phú|Thành phố Pleiku, Gia Lai: Phường Thắng Lợi; Xã Chư Á; Xã An Phú
Xã An Toàn|Huyện An Lão, Bình Định: Xã An Toàn; Xã An Nghĩa*
Xã An Vinh|Huyện An Lão, Bình Định: Xã An Trung; Xã An Dũng; Xã An Vinh
Xã Ayun|Huyện Mang Yang, Gia Lai: Xã Ayun; Xã Đak Jơ Ta
Phường Ayun Pa|Thị xã Ayun Pa, Gia Lai: Phường Cheo Reo; Phường Hòa Bình; Phường Đoàn Kết; Phường Sông Bờ
Xã Biển Hồ|Thành phố Pleiku, Gia Lai: Xã Biển Hồ|Huyện Đak Đoa, Gia Lai: Xã Hà Bầu|Huyện Chư Păh, Gia Lai: Xã Chư Đang Ya; Xã Nghĩa Hưng
Xã Bàu Cạn|Huyện Chư Prông, Gia Lai: Xã Bình Giáo; Xã Thăng Hưng; Xã Bàu Cạn
Xã Bình An|Huyện Tây Sơn, Bình Định: Xã Bình Thành; Xã Bình Hòa; Xã Tây Bình; Xã Tây Vinh
Xã Bình Dương|Huyện Phù Mỹ, Bình Định: Thị trấn Bình Dương; Xã Mỹ Lợi; Xã Mỹ Phong
Xã Bình Hiệp|Huyện Tây Sơn, Bình Định: Xã Bình Tân; Xã Bình Thuận; Xã Tây An
Xã Bình Khê|Huyện Tây Sơn, Bình Định: Xã Tây Thuận; Xã Tây Giang
Xã Bình Phú|Huyện Tây Sơn, Bình Định: Xã Bình Tường; Xã Vĩnh An; Xã Tây Phú
Phường Bình Định|Thị xã An Nhơn, Bình Định: Phường Bình Định; Xã Nhơn Phúc; Xã Nhơn Khánh
Phường Bồng Sơn|Thị xã Hoài Nhơn, Bình Định: Phường Bồng Sơn; Phường Hoài Đức
Xã Bờ Ngoong|Huyện Chư Sê, Gia Lai: Xã Ia Tiêm; Xã Chư Pơng; Xã Bar Măih; Xã Bờ Ngoong
Xã Canh Liên|Huyện Vân Canh, Bình Định: Xã Canh Liên*
Xã Canh Vinh|Huyện Vân Canh, Bình Định: Xã Canh Liên*; Xã Canh Hiệp*; Xã Canh Vinh; Xã Canh Hiển
Xã Chơ Long|Huyện Kông Chro, Gia Lai: Xã Đăk Pơ Pho; Xã Chơ Long
Xã Chư A Thai|Huyện Phú Thiện, Gia Lai: Xã Chư A Thai; Xã Ayun Hạ; Xã Ia Ake
Xã Chư Krey|Huyện Kông Chro, Gia Lai: Xã Chư Krey; Xã An Trung
Xã Chư Prông|Huyện Chư Prông, Gia Lai: Thị trấn Chư Prông; Xã Ia Kly; Xã Ia Drăng; Xã Ia Phìn
Xã Chư Păh|Huyện Chư Păh, Gia Lai: Thị trấn Phú Hòa; Xã Hòa Phú; Xã Nghĩa Hòa
Xã Chư Pưh|Huyện Chư Pưh, Gia Lai: Thị trấn Nhơn Hòa; Xã Chư Don; Xã Ia Phang
Xã Chư Sê|Huyện Chư Sê, Gia Lai: Thị trấn Chư Sê; Xã Ia Glai; Xã Ia Blang; Xã Dun; Xã Ia Pal
Xã Cát Tiến|Huyện Phù Cát, Bình Định: Xã Cát Thành; Xã Cát Hải; Thị trấn Cát Tiến
Xã Cửu An|Thị xã An Khê, Gia Lai: Xã Tú An; Xã Xuân An; Xã Cửu An; Xã Song An
Phường Diên Hồng|Thành phố Pleiku, Gia Lai: Phường Yên Đỗ; Phường Diên Hồng; Phường Ia Kring; Xã Diên Phú
Xã Gào|Thành phố Pleiku, Gia Lai: Xã Ia Kênh; Xã Gào|Huyện Ia Grai, Gia Lai: Xã Ia Pếch
Phường Hoài Nhơn|Thị xã Hoài Nhơn, Bình Định: Phường Tam Quan Nam; Phường Hoài Thanh Tây; Phường Hoài Thanh
Phường Hoài Nhơn Bắc|Thị xã Hoài Nhơn, Bình Định: Xã Hoài Sơn; Xã Hoài Châu Bắc; Phường Tam Quan Bắc
Phường Hoài Nhơn Nam|Thị xã Hoài Nhơn, Bình Định: Phường Hoài Tân; Phường Hoài Xuân
Phường Hoài Nhơn Tây|Thị xã Hoài Nhơn, Bình Định: Xã Hoài Phú; Phường Hoài Hảo
Phường Hoài Nhơn Đông|Thị xã Hoài Nhơn, Bình Định: Phường Hoài Hương; Xã Hoài Hải; Xã Hoài Mỹ
Xã Hoài Ân|Huyện Hoài Ân, Bình Định: Thị trấn Tăng Bạt Hổ; Xã Ân Phong; Xã Ân Đức; Xã Ân Tường Đông
Xã Hra|Huyện Mang Yang, Gia Lai: Xã Đak Ta Ley; Xã Hra
Xã Hòa Hội|Huyện Phù Cát, Bình Định: Xã Cát Hanh; Xã Cát Hiệp
Phường Hội Phú|Thành phố Pleiku, Gia Lai: Phường Hội Phú; Phường Trà Bá; Phường Chi Lăng
Xã Hội Sơn|Huyện Phù Cát, Bình Định: Xã Cát Sơn; Xã Cát Lâm
Xã Ia Boòng|Huyện Chư Prông, Gia Lai: Xã Ia Boòng; Xã Ia O; Xã Ia Me
Xã Ia Băng|Huyện Đak Đoa, Gia Lai: Xã A Dơk; Xã Ia Pết; Xã Ia Băng
Xã Ia Chia|Huyện Ia Grai, Gia Lai: Xã Ia Chia
Xã Ia Dom|Huyện Đức Cơ, Gia Lai: Xã Ia Dom
Xã Ia Dreh|Huyện Krông Pa, Gia Lai: Xã Ia HDreh; Xã Ia RMok; Xã Krông Năng
Xã Ia Dơk|Huyện Đức Cơ, Gia Lai: Xã Ia Dơk; Xã Ia Kla
Xã Ia Grai|Huyện Ia Grai, Gia Lai: Thị trấn Ia Kha; Xã Ia Bă; Xã Ia Grăng
Xã Ia Hiao|Huyện Phú Thiện, Gia Lai: Xã Ia Peng; Xã Chrôh Pơnan; Xã Ia Hiao
Xã Ia Hrung|Huyện Ia Grai, Gia Lai: Xã Ia Sao; Xã Ia Yok; Xã Ia Hrung; Xã Ia Dêr
Xã Ia Hrú|Huyện Chư Sê, Gia Lai: Xã HBông|Huyện Chư Pưh, Gia Lai: Xã Ia Hrú; Xã Ia Rong; Xã Ia Dreng
Xã Ia Khươl|Huyện Chư Păh, Gia Lai: Xã Hà Tây; Xã Ia Khươl; Xã Đăk Tơ Ver
Xã Ia Ko|Huyện Chư Sê, Gia Lai: Xã Ia HLốp; Xã Ia Ko|Huyện Chư Pưh, Gia Lai: Xã Ia Hla
Xã Ia Krái|Huyện Ia Grai, Gia Lai: Xã Ia Khai; Xã Ia Krăi; Xã Ia Tô
Xã Ia Krêl|Huyện Đức Cơ, Gia Lai: Xã Ia Krêl; Xã Ia Din; Xã Ia Lang
Xã Ia Le|Huyện Chư Pưh, Gia Lai: Xã Ia Le; Xã Ia BLứ
Xã Ia Ly|Huyện Chư Păh, Gia Lai: Thị trấn Ia Ly; Xã Ia Mơ Nông; Xã Ia Kreng
Xã Ia Lâu|Huyện Chư Prông, Gia Lai: Xã Ia Lâu; Xã Ia Piơr
Xã Ia Mơ|Huyện Chư Prông, Gia Lai: Xã Ia Mơ
Xã Ia Nan|Huyện Đức Cơ, Gia Lai: Xã Ia Nan
Xã Ia O|Huyện Ia Grai, Gia Lai: Xã Ia O
Xã Ia Pa|Huyện Ia Pa, Gia Lai: Xã Kim Tân; Xã Ia Mrơn; Xã Ia Trok
Xã Ia Phí|Huyện Chư Păh, Gia Lai: Xã Ia Phí; Xã Ia Ka; Xã Ia Nhin
Xã Ia Pia|Huyện Chư Prông, Gia Lai: Xã Ia Vê; Xã Ia Pia; Xã Ia Ga
Xã Ia Pnôn|Huyện Đức Cơ, Gia Lai: Xã Ia Pnôn
Xã Ia Púch|Huyện Chư Prông, Gia Lai: Xã Ia Púch
Xã Ia Rbol|Thị xã Ayun Pa, Gia Lai: Xã Ia RBol; Xã Chư Băh
Xã Ia Rsai|Huyện Krông Pa, Gia Lai: Xã Ia RSai; Xã Chư Gu; Xã Chư Rcăm
Xã Ia Sao|Thị xã Ayun Pa, Gia Lai: Xã Ia RTô; Xã Ia Sao
Xã Ia Tul|Huyện Ia Pa, Gia Lai: Xã Ia KDăm; Xã Chư Mố; Xã Ia Tul; Xã Ia Broăi
Xã Ia Tôr|Huyện Chư Prông, Gia Lai: Xã Ia Băng; Xã Ia Tôr; Xã Ia Bang
Xã KDang|Huyện Đak Đoa, Gia Lai: Xã KDang; Xã Trang; Xã HNol
Xã Kbang|Huyện KBang, Gia Lai: Thị trấn KBang; Xã Lơ Ku; Xã Đak SMar
Xã Kim Sơn|Huyện Hoài Ân, Bình Định: Xã Bok Tới; Xã Ân Nghĩa
Xã Kon Chiêng|Huyện Mang Yang, Gia Lai: Xã Kon Chiêng; Xã Đăk Trôi
Xã Kon Gang|Huyện Đak Đoa, Gia Lai: Xã Đak Krong; Xã Kon Gang; Xã Nam Yang; Xã Hneng
Xã Krong|Huyện KBang, Gia Lai: Xã KRong
Xã Kông Bơ La|Huyện KBang, Gia Lai: Xã Đông; Xã Nghĩa An; Xã Kông Bơ La
Xã Kông Chro|Huyện Kông Chro, Gia Lai: Thị trấn Kông Chro; Xã Yang Trung; Xã Yang Nam
Xã Lơ Pang|Huyện Mang Yang, Gia Lai: Xã Lơ Pang; Xã Kon Thụp; Xã Đê Ar
Xã Mang Yang|Huyện Đak Đoa, Gia Lai: Xã Hải Yang|Huyện Mang Yang, Gia Lai: Thị trấn Kon Dơng; Xã Đăk Yă; Xã Đak Djrăng
Xã Ngô Mây|Huyện Phù Cát, Bình Định: Xã Cát Hưng; Xã Cát Thắng; Xã Cát Chánh
Xã Nhơn Châu|Thành phố Quy Nhơn, Bình Định: Xã Nhơn Châu
Xã Phù Cát|Huyện Phù Cát, Bình Định: Thị trấn Ngô Mây; Xã Cát Trinh; Xã Cát Tân
Xã Phù Mỹ|Huyện Phù Mỹ, Bình Định: Thị trấn Phù Mỹ; Xã Mỹ Quang; Xã Mỹ Chánh Tây
Xã Phù Mỹ Bắc|Huyện Phù Mỹ, Bình Định: Xã Mỹ Đức; Xã Mỹ Châu; Xã Mỹ Lộc
Xã Phù Mỹ Nam|Huyện Phù Mỹ, Bình Định: Xã Mỹ Hiệp; Xã Mỹ Tài
Xã Phù Mỹ Tây|Huyện Phù Mỹ, Bình Định: Xã Mỹ Trinh; Xã Mỹ Hòa
Xã Phù Mỹ Đông|Huyện Phù Mỹ, Bình Định: Xã Mỹ Thắng; Xã Mỹ An; Xã Mỹ Thọ
Xã Phú Thiện|Huyện Phú Thiện, Gia Lai: Thị trấn Phú Thiện; Xã Ia Sol; Xã Ia Piar; Xã Ia Yeng
Xã Phú Túc|Huyện Krông Pa, Gia Lai: Thị trấn Phú Túc; Xã Đất Bằng; Xã Ia Mlăh; Xã Phú Cần; Xã Chư Ngọc
Phường Pleiku|Thành phố Pleiku, Gia Lai: Phường Hội Thương; Phường Phù Đổng; Phường Hoa Lư; Phường Tây Sơn; Xã Trà Đa
Xã Pờ Tó|Huyện Ia Pa, Gia Lai: Xã Pờ Tó; Xã Chư Răng
Phường Quy Nhơn|Thành phố Quy Nhơn, Bình Định: Phường Đống Đa; Phường Hải Cảng; Phường Trần Phú; Phường Thị Nại
Phường Quy Nhơn Bắc|Thành phố Quy Nhơn, Bình Định: Phường Nhơn Phú; Phường Trần Quang Diệu
Phường Quy Nhơn Nam|Thành phố Quy Nhơn, Bình Định: Phường Quang Trung; Phường Ngô Mây; Phường Nguyễn Văn Cừ; Phường Ghềnh Ráng
Phường Quy Nhơn Tây|Thành phố Quy Nhơn, Bình Định: Phường Bùi Thị Xuân; Xã Phước Mỹ
Phường Quy Nhơn Đông|Thành phố Quy Nhơn, Bình Định: Phường Nhơn Bình; Xã Nhơn Lý; Xã Nhơn Hội; Xã Nhơn Hải
Xã SRó|Huyện Kông Chro, Gia Lai: Xã SRó; Xã Đăk Kơ Ning
Xã Sơn Lang|Huyện KBang, Gia Lai: Xã Sơn Lang; Xã Sơ Pai
Phường Tam Quan|Thị xã Hoài Nhơn, Bình Định: Phường Tam Quan; Xã Hoài Châu
Phường Thống Nhất|Thành phố Pleiku, Gia Lai: Phường Thống Nhất; Phường Đống Đa; Phường Yên Thế
Xã Tuy Phước|Huyện Tuy Phước, Bình Định: Thị trấn Tuy Phước; Thị trấn Diêu Trì; Xã Phước Lộc; Xã Phước Nghĩa; Xã Phước Thuận
Xã Tuy Phước Bắc|Huyện Tuy Phước, Bình Định: Xã Phước Hưng; Xã Phước Quang; Xã Phước Hiệp
Xã Tuy Phước Tây|Huyện Tuy Phước, Bình Định: Xã Phước An; Xã Phước Thành
Xã Tuy Phước Đông|Huyện Tuy Phước, Bình Định: Xã Phước Thắng; Xã Phước Hòa; Xã Phước Sơn
Xã Tây Sơn|Huyện Tây Sơn, Bình Định: Thị trấn Phú Phong; Xã Tây Xuân; Xã Bình Nghi
Xã Tơ Tung|Huyện KBang, Gia Lai: Xã Tơ Tung; Xã Kông Lơng Khơng
Xã Uar|Huyện Krông Pa, Gia Lai: Xã Ia RSươm; Xã Chư Drăng; Xã Uar
Xã Vân Canh|Huyện Vân Canh, Bình Định: Thị trấn Vân Canh; Xã Canh Hiệp*; Xã Canh Thuận; Xã Canh Hòa
Xã Vĩnh Quang|Huyện Vĩnh Thạnh, Bình Định: Xã Vĩnh Hòa; Xã Vĩnh Thuận; Xã Vĩnh Quang
Xã Vĩnh Sơn|Huyện Vĩnh Thạnh, Bình Định: Xã Vĩnh Sơn; Xã Vĩnh Kim
Xã Vĩnh Thạnh|Huyện Vĩnh Thạnh, Bình Định: Thị trấn Vĩnh Thạnh; Xã Vĩnh Hảo
Xã Vĩnh Thịnh|Huyện Vĩnh Thạnh, Bình Định: Xã Vĩnh Hiệp; Xã Vĩnh Thịnh
Xã Vạn Đức|Huyện Hoài Ân, Bình Định: Xã Ân Sơn; Xã Ân Tín; Xã Ân Thạnh
Xã Xuân An|Huyện Phù Cát, Bình Định: Xã Cát Nhơn; Xã Cát Tường
Xã Ya Hội|Huyện Đăk Pơ, Gia Lai: Xã Phú An; Xã Ya Hội
Xã Ya Ma|Huyện Kông Chro, Gia Lai: Xã Kông Yang; Xã Đăk Tơ Pang; Xã Ya Ma
Xã Ân Hảo|Huyện Hoài Ân, Bình Định: Xã Ân Hảo Tây; Xã Ân Hảo Đông; Xã Ân Mỹ
Xã Ân Tường|Huyện Hoài Ân, Bình Định: Xã Đak Mang; Xã Ân Hữu; Xã Ân Tường Tây
Xã Đak Pơ|Huyện Đăk Pơ, Gia Lai: Xã Hà Tam; Xã An Thành; Thị trấn Đak Pơ; Xã Yang Bắc
Xã Đak Rong|Huyện KBang, Gia Lai: Xã Kon Pne; Xã Đăk Rong
Xã Đak Sơmei|Huyện Đak Đoa, Gia Lai: Xã Hà Đông; Xã Đak Sơmei
Xã Đak Đoa|Huyện Đak Đoa, Gia Lai: Thị trấn Đak Đoa; Xã Tân Bình; Xã Glar
Xã Đăk Song|Huyện Kông Chro, Gia Lai: Xã Đăk Song; Xã Đăk Pling
Xã Đề Gi|Huyện Phù Cát, Bình Định: Xã Cát Minh; Thị trấn Cát Khánh; Xã Cát Tài
Xã Đức Cơ|Huyện Đức Cơ, Gia Lai: Thị trấn Chư Ty; Xã Ia Kriêng
''',
    'Huế': '''
Xã A Lưới 1|Huyện A Lưới, Huế: Xã Hồng Vân; Xã Hồng Kim; Xã Trung Sơn; Xã Hồng Thủy
Xã A Lưới 2|Huyện A Lưới, Huế: Thị trấn A Lưới; Xã Hồng Bắc; Xã A Ngo; Xã Quảng Nhâm
Xã A Lưới 3|Huyện A Lưới, Huế: Xã Sơn Thủy; Xã Phú Vinh; Xã Hồng Thượng; Xã Hồng Thái
Xã A Lưới 4|Huyện A Lưới, Huế: Xã Hương Phong; Xã A Roàng; Xã Đông Sơn; Xã Lâm Đớt
Xã A Lưới 5|Huyện A Lưới, Huế: Xã Hồng Hạ; Xã Hương Nguyên
Phường An Cựu|Quận Thuận Hóa, Huế: Phường An Cựu; Phường An Đông; Phường An Tây
Xã Bình Điền|Thị xã Hương Trà, Huế: Xã Hương Bình; Xã Bình Tiến; Xã Bình Thành
Xã Chân Mây - Lăng Cô|Huyện Phú Lộc, Huế: Thị trấn Lăng Cô; Xã Lộc Vĩnh; Xã Lộc Thủy; Xã Lộc Tiến
Phường Dương Nỗ|Quận Thuận Hóa, Huế: Phường Dương Nỗ
Phường Hóa Châu|Quận Thuận Hóa, Huế: Phường Hương Phong|Quận Phú Xuân, Huế: Phường Hương Vinh|Huyện Quảng Điền, Huế: Xã Quảng Thành
Xã Hưng Lộc|Huyện Phú Lộc, Huế: Xã Lộc Bổn; Thị trấn Lộc Sơn; Xã Xuân Lộc
Phường Hương An|Quận Phú Xuân, Huế: Phường An Hòa; Phường Hương Sơ; Phường Hương An
Phường Hương Thủy|Thị xã Hương Thủy, Huế: Phường Thủy Châu; Phường Thủy Lương; Xã Thủy Tân
Phường Hương Trà|Thị xã Hương Trà, Huế: Phường Tứ Hạ; Phường Hương Vân; Phường Hương Văn
Xã Khe Tre|Huyện Phú Lộc, Huế: Thị trấn Khe Tre; Xã Hương Phú; Xã Hương Lộc; Xã Thượng Lộ
Phường Kim Long|Quận Phú Xuân, Huế: Phường Kim Long; Phường Hương Long; Phường Long Hồ
Phường Kim Trà|Thị xã Hương Trà, Huế: Xã Hương Toàn; Phường Hương Xuân; Phường Hương Chữ
Xã Long Quảng|Huyện Phú Lộc, Huế: Xã Thượng Quảng; Xã Hương Hữu; Xã Thượng Long
Xã Lộc An|Huyện Phú Lộc, Huế: Xã Lộc An; Xã Lộc Điền; Xã Lộc Hòa
Phường Mỹ Thượng|Quận Thuận Hóa, Huế: Phường Phú Thượng|Huyện Phú Vang, Huế: Xã Phú An; Xã Phú Mỹ
Xã Nam Đông|Huyện Phú Lộc, Huế: Xã Hương Sơn; Xã Hương Xuân; Xã Thượng Nhật
Phường Phong Dinh|Thị xã Phong Điền, Huế: Xã Phong Bình; Xã Phong Chương; Phường Phong Hòa
Phường Phong Phú|Thị xã Phong Điền, Huế: Xã Phong Thạnh; Phường Phong Phú
Phường Phong Quảng|Thị xã Phong Điền, Huế: Phường Phong Hải|Huyện Quảng Điền, Huế: Xã Quảng Ngạn; Xã Quảng Công
Phường Phong Thái|Thị xã Phong Điền, Huế: Phường Phong Hiền; Phường Phong An; Xã Phong Sơn
Phường Phong Điền|Thị xã Phong Điền, Huế: Phường Phong Thu; Xã Phong Mỹ; Xã Phong Xuân
Phường Phú Bài|Thị xã Hương Thủy, Huế: Phường Phú Bài; Xã Thủy Phù; Xã Phú Sơn; Xã Dương Hòa
Xã Phú Hồ|Huyện Phú Vang, Huế: Xã Phú Xuân; Xã Phú Hồ; Xã Phú Lương
Xã Phú Lộc|Huyện Phú Lộc, Huế: Thị trấn Phú Lộc; Xã Lộc Bình; Xã Lộc Trì
Xã Phú Vang|Huyện Phú Vang, Huế: Thị trấn Phú Đa; Xã Phú Gia; Xã Vinh Hà
Xã Phú Vinh|Huyện Phú Vang, Huế: Xã Phú Diên; Xã Vinh Xuân; Xã Vinh Thanh; Xã Vinh An
Phường Phú Xuân|Quận Phú Xuân, Huế: Phường Tây Lộc; Phường Thuận Lộc; Phường Gia Hội; Phường Phú Hậu; Phường Thuận Hòa; Phường Đông Ba
Xã Quảng Điền|Huyện Quảng Điền, Huế: Thị trấn Sịa; Xã Quảng Phước; Xã Quảng An; Xã Quảng Thọ
Phường Thanh Thủy|Thị xã Hương Thủy, Huế: Xã Thủy Thanh; Phường Thủy Dương; Phường Thủy Phương
Phường Thuận An|Quận Thuận Hóa, Huế: Phường Thuận An|Huyện Phú Vang, Huế: Xã Phú Thuận; Xã Phú Hải
Phường Thuận Hóa|Quận Thuận Hóa, Huế: Phường Phường Đúc; Phường Vĩnh Ninh; Phường Phú Hội; Phường Phú Nhuận; Phường Trường An; Phường Phước Vĩnh
Phường Thủy Xuân|Quận Thuận Hóa, Huế: Phường Thủy Biều; Phường Thủy Xuân; Phường Thủy Bằng
Xã Vinh Lộc|Huyện Phú Lộc, Huế: Xã Vinh Mỹ; Xã Vinh Hưng; Xã Giang Hải; Xã Vinh Hiền
Phường Vỹ Dạ|Quận Thuận Hóa, Huế: Phường Vỹ Dạ; Phường Xuân Phú; Phường Thủy Vân
Xã Đan Điền|Huyện Quảng Điền, Huế: Xã Quảng Thái; Xã Quảng Lợi; Xã Quảng Vinh; Xã Quảng Phú
''',
    'Hà Nội': '''
Xã An Khánh|Quận Hà Đông, Hà Nội: Phường Dương Nội*|Huyện Hoài Đức, Hà Nội: Xã Song Phương*; Xã An Khánh*; Xã An Thượng*; Xã Vân Côn*; Xã La Phù*; Xã Đông La
Xã Ba Vì|Huyện Ba Vì, Hà Nội: Xã Minh Quang*; Xã Ba Vì; Xã Khánh Thượng
Phường Ba Đình|Quận Ba Đình, Hà Nội: Phường Trúc Bạch; Phường Quán Thánh; Phường Ngọc Hà*; Phường Điện Biên*; Phường Đội Cấn*; Phường Kim Mã*|Quận Hoàn Kiếm, Hà Nội: Phường Đồng Xuân*; Phường Cửa Đông*; Phường Cửa Nam*|Quận Tây Hồ, Hà Nội: Phường Thụy Khuê*
Xã Bát Tràng|Quận Long Biên, Hà Nội: Phường Thạch Bàn*; Phường Cự Khối*|Huyện Gia Lâm, Hà Nội: Thị trấn Trâu Quỳ*; Xã Đa Tốn*; Xã Bát Tràng*; Xã Kim Đức
Xã Bình Minh|Quận Hà Đông, Hà Nội: Phường Phú Lương*|Huyện Chương Mỹ, Hà Nội: Xã Lam Điền*|Huyện Thanh Oai, Hà Nội: Xã Cự Khê*; Xã Bích Hòa; Xã Cao Viên; Xã Bình Minh; Xã Thanh Cao
Phường Bạch Mai|Quận Đống Đa, Hà Nội: Phường Phương Mai*|Quận Hai Bà Trưng, Hà Nội: Phường Lê Đại Hành*; Phường Thanh Nhàn*; Phường Bách Khoa; Phường Đồng Tâm*; Phường Quỳnh Mai; Phường Bạch Mai; Phường Minh Khai*; Phường Trương Định*
Xã Bất Bạt|Huyện Ba Vì, Hà Nội: Xã Tòng Bạt; Xã Cẩm Lĩnh*; Xã Sơn Đà; Xã Thuần Mỹ; Xã Minh Quang*
Phường Bồ Đề|Quận Long Biên, Hà Nội: Phường Thượng Thanh*; Phường Ngọc Thụy*; Phường Đức Giang*; Phường Gia Thụy*; Phường Ngọc Lâm; Phường Bồ Đề*; Phường Long Biên*; Phường Phúc Đồng*
Xã Chuyên Mỹ|Huyện Phú Xuyên, Hà Nội: Xã Tân Dân; Xã Chuyên Mỹ; Xã Vân Từ; Xã Phú Yên; Xã Châu Can
Xã Chương Dương|Huyện Thường Tín, Hà Nội: Xã Tự Nhiên; Xã Chương Dương; Xã Lê Lợi; Xã Thắng Lợi; Xã Tô Hiệu*; Xã Vạn Nhất*
Phường Chương Mỹ|Quận Hà Đông, Hà Nội: Phường Đồng Mai*; Phường Biên Giang|Huyện Chương Mỹ, Hà Nội: Thị trấn Chúc Sơn; Xã Phụng Châu; Xã Tiên Phương; Xã Ngọc Hòa; Xã Đại Yên; Xã Thụy Hương
Phường Cầu Giấy|Quận Cầu Giấy, Hà Nội: Phường Dịch Vọng*; Phường Dịch Vọng Hậu*; Phường Quan Hoa*; Phường Yên Hòa*|Quận Nam Từ Liêm, Hà Nội: Phường Mỹ Đình 1*; Phường Mỹ Đình 2*
Xã Cổ Đô|Huyện Ba Vì, Hà Nội: Xã Phú Cường; Xã Cổ Đô; Xã Vạn Thắng; Xã Phong Vân; Xã Phú Đông; Xã Phú Hồng
Phường Cửa Nam|Quận Hoàn Kiếm, Hà Nội: Phường Hàng Trống*; Phường Cửa Nam*; Phường Hàng Bông*; Phường Tràng Tiền*; Phường Trần Hưng Đạo; Phường Phan Chu Trinh; Phường Hàng Bài|Quận Hai Bà Trưng, Hà Nội: Phường Nguyễn Du*; Phường Phạm Đình Hổ*
Xã Dân Hòa|Huyện Thanh Oai, Hà Nội: Xã Tân Ước; Xã Dân Hòa; Xã Liên Châu; Xã Cao Xuân Dương; Xã Hồng Dương
Xã Dương Hòa|Huyện Hoài Đức, Hà Nội: Xã Minh Khai; Xã Dương Liễu; Xã Cát Quế; Xã Yên Sở; Xã Đắc Sở
Phường Dương Nội|Quận Nam Từ Liêm, Hà Nội: Phường Đại Mỗ*|Quận Hà Đông, Hà Nội: Phường La Khê*; Phường Phú La*; Phường Yên Nghĩa*; Phường Dương Nội*|Huyện Hoài Đức, Hà Nội: Xã La Phù*
Xã Gia Lâm|Quận Long Biên, Hà Nội: Phường Thạch Bàn*|Huyện Gia Lâm, Hà Nội: Xã Cổ Bi*; Xã Phú Sơn*; Thị trấn Trâu Quỳ*; Xã Dương Xá; Xã Đa Tốn*; Xã Kiêu Kỵ; Xã Bát Tràng*
Phường Giảng Võ|Quận Ba Đình, Hà Nội: Phường Cống Vị*; Phường Ngọc Khánh*; Phường Kim Mã*; Phường Giảng Võ; Phường Thành Công*|Quận Đống Đa, Hà Nội: Phường Cát Linh*; Phường Láng Hạ*
Phường Hai Bà Trưng|Quận Hai Bà Trưng, Hà Nội: Phường Nguyễn Du*; Phường Bạch Đằng*; Phường Phạm Đình Hổ*; Phường Lê Đại Hành*; Phường Đồng Nhân; Phường Phố Huế; Phường Thanh Nhàn*
Xã Hoài Đức|Quận Bắc Từ Liêm, Hà Nội: Phường Tây Tựu*|Huyện Đan Phượng, Hà Nội: Xã Tân Lập*|Huyện Hoài Đức, Hà Nội: Thị trấn Trạm Trôi; Xã Đức Thượng; Xã Di Trạch; Xã Đức Giang; Xã Kim Chung*
Phường Hoàn Kiếm|Quận Ba Đình, Hà Nội: Phường Điện Biên*|Quận Hoàn Kiếm, Hà Nội: Phường Đồng Xuân*; Phường Hàng Mã; Phường Hàng Buồm; Phường Hàng Đào; Phường Hàng Bồ; Phường Cửa Đông*; Phường Lý Thái Tổ; Phường Hàng Bạc; Phường Hàng Gai; Phường Hàng Trống*; Phường Cửa Nam*; Phường Hàng Bông*; Phường Tràng Tiền*
Phường Hoàng Liệt|Quận Hoàng Mai, Hà Nội: Phường Đại Kim*; Phường Hoàng Liệt*|Huyện Thanh Trì, Hà Nội: Thị trấn Văn Điển*; Xã Thanh Liệt*; Xã Tam Hiệp*
Phường Hoàng Mai|Quận Hoàng Mai, Hà Nội: Phường Vĩnh Hưng*; Phường Tương Mai*; Phường Tân Mai*; Phường Hoàng Văn Thụ*; Phường Giáp Bát*; Phường Lĩnh Nam*; Phường Thịnh Liệt*; Phường Trần Phú*; Phường Hoàng Liệt*; Phường Yên Sở*
Phường Hà Đông|Quận Nam Từ Liêm, Hà Nội: Phường Đại Mỗ*|Huyện Thanh Trì, Hà Nội: Xã Tân Triều*|Quận Hà Đông, Hà Nội: Phường Quang Trung*; Phường Mộ Lao*; Phường Văn Quán*; Phường Vạn Phúc; Phường La Khê*; Phường Phúc La; Phường Hà Cầu*
Xã Hát Môn|Huyện Phúc Thọ, Hà Nội: Xã Hát Môn; Xã Thanh Đa; Xã Ngọc Tảo; Xã Tam Thuấn; Xã Tam Hiệp; Xã Hiệp Thuận; Xã Liên Hiệp
Xã Hòa Lạc|Thị xã Sơn Tây, Hà Nội: Xã Cổ Đông*|Huyện Thạch Thất, Hà Nội: Xã Tiến Xuân*; Xã Bình Yên*; Xã Thạch Hòa*; Xã Tân Xã*; Xã Hạ Bằng*
Xã Hòa Phú|Huyện Chương Mỹ, Hà Nội: Xã Thượng Vực; Xã Hồng Phú; Xã Văn Võ; Xã Đồng Lạc; Xã Hòa Phú|Huyện Thanh Oai, Hà Nội: Xã Kim Thư*
Xã Hòa Xá|Huyện Ứng Hòa, Hà Nội: Xã Thái Hòa; Xã Hòa Phú; Xã Phù Lưu; Xã Bình Lưu Quang
Xã Hưng Đạo|Huyện Quốc Oai, Hà Nội: Xã Đồng Quang; Xã Cộng Hòa; Xã Hưng Đạo
Xã Hương Sơn|Huyện Mỹ Đức, Hà Nội: Xã Vạn Tín; Xã Hương Sơn; Xã Hùng Tiến; Xã An Tiến
Xã Hạ Bằng|Huyện Quốc Oai, Hà Nội: Xã Phú Cát*|Huyện Thạch Thất, Hà Nội: Xã Bình Yên*; Xã Cần Kiệm; Xã Tân Xã*; Xã Hạ Bằng*; Xã Đồng Trúc
Phường Hồng Hà|Quận Ba Đình, Hà Nội: Phường Phúc Xá|Quận Hoàn Kiếm, Hà Nội: Phường Phúc Tân; Phường Chương Dương|Quận Tây Hồ, Hà Nội: Phường Phú Thượng*; Phường Nhật Tân*; Phường Tứ Liên*; Phường Quảng An*; Phường Yên Phụ*|Quận Long Biên, Hà Nội: Phường Ngọc Thụy*; Phường Bồ Đề*|Quận Hai Bà Trưng, Hà Nội: Phường Bạch Đằng*; Phường Thanh Lương*
Xã Hồng Sơn|Huyện Mỹ Đức, Hà Nội: Xã An Mỹ; Xã Hồng Sơn; Xã Lê Thanh; Xã Xuy Xá; Xã Phùng Xá; Xã Hợp Tiến
Xã Hồng Vân|Huyện Thanh Trì, Hà Nội: Xã Đông Mỹ*|Huyện Thường Tín, Hà Nội: Xã Ninh Sở*; Xã Duyên Thái*; Xã Hồng Vân; Xã Vân Tảo; Xã Liên Phương; Xã Hà Hồi
Phường Khương Đình|Quận Hoàng Mai, Hà Nội: Phường Đại Kim*|Quận Thanh Xuân, Hà Nội: Phường Thượng Đình*; Phường Khương Trung*; Phường Thanh Xuân Trung*; Phường Khương Đình*; Phường Hạ Đình*|Huyện Thanh Trì, Hà Nội: Xã Tân Triều*
Xã Kim Anh|Huyện Sóc Sơn, Hà Nội: Xã Minh Trí; Xã Minh Phú; Xã Tân Dân
Phường Kim Liên|Quận Đống Đa, Hà Nội: Phường Nam Đồng*; Phường Quang Trung*; Phường Trung Liệt*; Phường Phương Liên Trung Tự*; Phường Kim Liên; Phường Phương Mai*; Phường Khương Thượng
Phường Kiến Hưng|Quận Hà Đông, Hà Nội: Phường Quang Trung*; Phường Phú La*; Phường Hà Cầu*; Phường Kiến Hưng*; Phường Phú Lương*
Xã Kiều Phú|Huyện Quốc Oai, Hà Nội: Xã Ngọc Liệp*; Xã Ngọc Mỹ*; Xã Tuyết Nghĩa; Xã Liệp Nghĩa; Xã Cấn Hữu|Huyện Thạch Thất, Hà Nội: Xã Quang Trung*
Xã Liên Minh|Huyện Mê Linh, Hà Nội: Xã Tiến Thịnh*|Huyện Đan Phượng, Hà Nội: Xã Trung Châu*; Xã Thọ An*; Xã Thọ Xuân*; Xã Hồng Hà*; Xã Phương Đình
Phường Long Biên|Quận Long Biên, Hà Nội: Phường Gia Thụy*; Phường Bồ Đề*; Phường Long Biên*; Phường Thạch Bàn*; Phường Phúc Đồng*; Phường Cự Khối*|Huyện Gia Lâm, Hà Nội: Xã Bát Tràng*
Phường Láng|Quận Ba Đình, Hà Nội: Phường Ngọc Khánh*|Quận Đống Đa, Hà Nội: Phường Láng Thượng; Phường Láng Hạ*
Phường Lĩnh Nam|Quận Hai Bà Trưng, Hà Nội: Phường Thanh Lương*|Quận Hoàng Mai, Hà Nội: Phường Thanh Trì*; Phường Lĩnh Nam*; Phường Trần Phú*; Phường Yên Sở*
Xã Minh Châu|Huyện Ba Vì, Hà Nội: Thị trấn Tây Đằng*; Xã Minh Châu; Xã Chu Minh*
Xã Mê Linh|Huyện Đông Anh, Hà Nội: Xã Đại Mạch*|Huyện Mê Linh, Hà Nội: Xã Đại Thịnh*; Xã Mê Linh*; Xã Văn Khê*; Xã Tiền Phong*; Xã Tráng Việt|Huyện Đan Phượng, Hà Nội: Xã Hồng Hà*; Xã Liên Hồng*; Xã Liên Hà*; Xã Liên Trung*
Xã Mỹ Đức|Huyện Mỹ Đức, Hà Nội: Thị trấn Đại Nghĩa; Xã Phù Lưu Tế; Xã Đại Hưng; Xã Hợp Thanh; Xã An Phú
Xã Nam Phù|Huyện Thanh Trì, Hà Nội: Xã Yên Mỹ*; Xã Ngũ Hiệp*; Xã Duyên Hà*; Xã Vạn Phúc; Xã Liên Ninh*; Xã Đông Mỹ*|Huyện Thường Tín, Hà Nội: Xã Ninh Sở*; Xã Duyên Thái*
Phường Nghĩa Đô|Quận Tây Hồ, Hà Nội: Phường Xuân La*|Quận Cầu Giấy, Hà Nội: Phường Nghĩa Đô*; Phường Nghĩa Tân; Phường Mai Dịch*; Phường Dịch Vọng*; Phường Dịch Vọng Hậu*; Phường Quan Hoa*|Quận Bắc Từ Liêm, Hà Nội: Phường Xuân Tảo*; Phường Cổ Nhuế 1*
Phường Ngọc Hà|Quận Ba Đình, Hà Nội: Phường Vĩnh Phúc; Phường Cống Vị*; Phường Liễu Giai; Phường Ngọc Hà*; Phường Đội Cấn*; Phường Ngọc Khánh*; Phường Kim Mã*|Quận Cầu Giấy, Hà Nội: Phường Nghĩa Đô*
Xã Ngọc Hồi|Huyện Thanh Trì, Hà Nội: Xã Ngọc Hồi; Xã Đại áng*; Xã Liên Ninh*|Huyện Thường Tín, Hà Nội: Xã Duyên Thái*; Xã Khánh Hà*
Xã Nội Bài|Huyện Sóc Sơn, Hà Nội: Xã Quang Tiến*; Xã Hiền Ninh; Xã Mai Đình*; Xã Thanh Xuân; Xã Phú Cường; Xã Phú Minh*
Xã Phù Đổng|Huyện Gia Lâm, Hà Nội: Thị trấn Yên Viên; Xã Yên Thường; Xã Yên Viên; Xã Ninh Hiệp; Xã Thiên Đức; Xã Phù Đổng; Xã Cổ Bi*; Xã Đặng Xá*
Xã Phú Cát|Huyện Quốc Oai, Hà Nội: Xã Phú Cát*; Xã Phú Mãn; Xã Hòa Thạch; Xã Đông Yên
Phường Phú Diễn|Quận Cầu Giấy, Hà Nội: Phường Mai Dịch*|Quận Bắc Từ Liêm, Hà Nội: Phường Cổ Nhuế 1*; Phường Phú Diễn; Phường Phúc Diễn*
Phường Phú Lương|Huyện Thanh Trì, Hà Nội: Xã Hữu Hòa*|Quận Hà Đông, Hà Nội: Phường Kiến Hưng*; Phường Phú Lãm; Phường Phú Lương*|Huyện Thanh Oai, Hà Nội: Xã Cự Khê*
Xã Phú Nghĩa|Huyện Chương Mỹ, Hà Nội: Xã Đông Sơn; Xã Đông Phương Yên; Xã Phú Nghĩa; Xã Trường Yên; Xã Thanh Bình; Xã Trung Hòa
Phường Phú Thượng|Quận Tây Hồ, Hà Nội: Phường Phú Thượng*; Phường Xuân La*|Quận Bắc Từ Liêm, Hà Nội: Phường Đông Ngạc*; Phường Xuân Đỉnh*; Phường Xuân Tảo*
Xã Phú Xuyên|Huyện Thường Tín, Hà Nội: Xã Tô Hiệu*; Xã Văn Tự; Xã Vạn Nhất*; Xã Minh Cường|Huyện Phú Xuyên, Hà Nội: Thị trấn Phú Minh; Thị trấn Phú Xuyên; Xã Nam Tiến; Xã Hồng Thái; Xã Nam Phong; Xã Quang Hà
Xã Phúc Lộc|Huyện Phúc Thọ, Hà Nội: Xã Vân Phúc; Xã Nam Hà; Xã Xuân Đình; Xã Sen Phương; Xã Võng Xuyên
Phường Phúc Lợi|Quận Long Biên, Hà Nội: Phường Giang Biên*; Phường Việt Hưng*; Phường Phúc Lợi*; Phường Thạch Bàn*; Phường Phúc Đồng*|Huyện Gia Lâm, Hà Nội: Xã Cổ Bi*
Xã Phúc Sơn|Huyện Mỹ Đức, Hà Nội: Xã Đồng Tâm*; Xã Thượng Lâm; Xã Tuy Lai; Xã Phúc Lâm; Xã Mỹ Xuyên
Xã Phúc Thịnh|Huyện Đông Anh, Hà Nội: Thị trấn Đông Anh*; Xã Xuân Nộn*; Xã Bắc Hồng; Xã Nguyên Khê*; Xã Nam Hồng; Xã Tiên Dương*; Xã Vân Nội; Xã Vĩnh Ngọc*
Xã Phúc Thọ|Huyện Phúc Thọ, Hà Nội: Thị trấn Phúc Thọ; Xã Tích Lộc; Xã Long Thượng; Xã Trạch Mỹ Lộc; Xã Phúc Hòa; Xã Phụng Thượng
Phường Phương Liệt|Quận Hoàng Mai, Hà Nội: Phường Định Công*; Phường Thịnh Liệt*|Quận Thanh Xuân, Hà Nội: Phường Khương Trung*; Phường Khương Mai; Phường Phương Liệt*; Phường Khương Đình*
Xã Phượng Dực|Huyện Phú Xuyên, Hà Nội: Xã Hồng Minh; Xã Phượng Dực; Xã Văn Hoàng; Xã Phú Túc; Xã Hoàng Long
Xã Quang Minh|Huyện Mê Linh, Hà Nội: Thị trấn Chi Đông; Xã Đại Thịnh*; Xã Kim Hoa*; Thị trấn Quang Minh; Xã Thanh Lâm*; Xã Mê Linh*; Xã Tiền Phong*
Xã Quảng Bị|Huyện Chương Mỹ, Hà Nội: Xã Tốt Động; Xã Lam Điền*; Xã Hợp Đồng; Xã Hoàng Diệu; Xã Quảng Bị
Xã Quảng Oai|Huyện Ba Vì, Hà Nội: Thị trấn Tây Đằng*; Xã Chu Minh*; Xã Đông Quang; Xã Tiên Phong; Xã Thụy An*; Xã Cam Thượng
Xã Quốc Oai|Huyện Quốc Oai, Hà Nội: Thị trấn Quốc Oai*; Xã Sài Sơn; Xã Phượng Sơn*; Xã Ngọc Mỹ*; Xã Thạch Thán
Xã Suối Hai|Huyện Ba Vì, Hà Nội: Xã Cẩm Lĩnh*; Xã Thụy An*; Xã Tản Lĩnh; Xã Ba Trại
Xã Sóc Sơn|Huyện Sóc Sơn, Hà Nội: Thị trấn Sóc Sơn; Xã Phù Linh; Xã Tân Minh; Xã Quang Tiến*; Xã Tiên Dược; Xã Mai Đình*; Xã Đông Xuân; Xã Phú Minh*; Xã Phù Lỗ
Phường Sơn Tây|Thị xã Sơn Tây, Hà Nội: Phường Ngô Quyền; Phường Phú Thịnh; Phường Sơn Lộc*; Xã Đường Lâm; Phường Viên Sơn; Phường Trung Hưng*; Xã Thanh Mỹ*
Xã Sơn Đồng|Huyện Hoài Đức, Hà Nội: Xã Sơn Đồng; Xã Vân Canh*; Xã Lại Yên; Xã Tiền Yên; Xã Song Phương*; Xã An Khánh*; Xã An Thượng*; Xã Vân Côn*
Xã Tam Hưng|Huyện Thanh Oai, Hà Nội: Xã Mỹ Hưng; Xã Tam Hưng; Xã Thanh Thùy; Xã Thanh Văn
Phường Thanh Liệt|Quận Hoàng Mai, Hà Nội: Phường Đại Kim*|Quận Thanh Xuân, Hà Nội: Phường Thanh Xuân Bắc*; Phường Hạ Đình*|Huyện Thanh Trì, Hà Nội: Xã Tân Triều*; Xã Thanh Liệt*; Xã Tả Thanh Oai*|Quận Hà Đông, Hà Nội: Phường Văn Quán*
Xã Thanh Oai|Huyện Thanh Oai, Hà Nội: Thị trấn Kim Bài; Xã Thanh Mai; Xã Đỗ Động; Xã Kim An; Xã Kim Thư*; Xã Phương Trung
Xã Thanh Trì|Quận Hoàng Mai, Hà Nội: Phường Yên Sở*|Huyện Thanh Trì, Hà Nội: Thị trấn Văn Điển*; Xã Tứ Hiệp*; Xã Yên Mỹ*; Xã Vĩnh Quỳnh*; Xã Ngũ Hiệp*; Xã Duyên Hà*
Phường Thanh Xuân|Quận Cầu Giấy, Hà Nội: Phường Trung Hòa*|Quận Thanh Xuân, Hà Nội: Phường Nhân Chính*; Phường Thượng Đình*; Phường Thanh Xuân Trung*; Phường Thanh Xuân Bắc*|Quận Nam Từ Liêm, Hà Nội: Phường Trung Văn*
Xã Thiên Lộc|Huyện Đông Anh, Hà Nội: Xã Kim Nỗ*; Xã Kim Chung*; Xã Đại Mạch*; Xã Hải Bối*; Xã Võng La|Huyện Mê Linh, Hà Nội: Xã Tiền Phong*
Xã Thuận An|Huyện Gia Lâm, Hà Nội: Xã Lệ Chi; Xã Đặng Xá*; Xã Phú Sơn*; Xã Dương Quang
Xã Thư Lâm|Huyện Đông Anh, Hà Nội: Thị trấn Đông Anh*; Xã Xuân Nộn*; Xã Thụy Lâm; Xã Nguyên Khê*; Xã Vân Hà; Xã Uy Nỗ*; Xã Liên Hà*; Xã Việt Hùng*; Xã Dục Tú*
Xã Thường Tín|Huyện Thanh Trì, Hà Nội: Xã Đại áng*|Huyện Thường Tín, Hà Nội: Thị trấn Thường Tín; Xã Nhị Khê; Xã Khánh Hà*; Xã Hòa Bình; Xã Văn Bình; Xã Hiền Giang; Xã Văn Phú; Xã Tiền Phong
Phường Thượng Cát|Quận Bắc Từ Liêm, Hà Nội: Phường Thượng Cát; Phường Liên Mạc; Phường Thụy Phương*; Phường Tây Tựu*; Phường Minh Khai*; Phường Cổ Nhuế 2*
Xã Thượng Phúc|Huyện Thường Tín, Hà Nội: Xã Nguyễn Trãi; Xã Quất Động; Xã Tân Minh; Xã Dũng Tiến; Xã Nghiêm Xuyên
Xã Thạch Thất|Huyện Thạch Thất, Hà Nội: Thị trấn Liên Quan; Xã Đại Đồng; Xã Cẩm Yên; Xã Lại Thượng; Xã Phú Kim; Xã Kim Quan
Xã Tiến Thắng|Huyện Mê Linh, Hà Nội: Xã Đại Thịnh*; Xã Kim Hoa*; Xã Thạch Đà*; Xã Tiến Thắng; Xã Tự Lập; Xã Thanh Lâm*; Xã Tam Đồng; Xã Văn Khê*
Xã Trung Giã|Huyện Sóc Sơn, Hà Nội: Xã Bắc Sơn; Xã Hồng Kỳ; Xã Nam Sơn; Xã Trung Giã
Xã Trần Phú|Huyện Chương Mỹ, Hà Nội: Xã Tân Tiến*; Xã Hoàng Văn Thụ; Xã Hữu Văn; Xã Mỹ Lương; Xã Trần Phú|Huyện Mỹ Đức, Hà Nội: Xã Đồng Tâm*
Phường Tây Hồ|Quận Tây Hồ, Hà Nội: Phường Phú Thượng*; Phường Nhật Tân*; Phường Tứ Liên*; Phường Quảng An*; Phường Xuân La*; Phường Yên Phụ*; Phường Bưởi; Phường Thụy Khuê*|Quận Cầu Giấy, Hà Nội: Phường Nghĩa Đô*
Phường Tây Mỗ|Quận Nam Từ Liêm, Hà Nội: Phường Tây Mỗ*; Phường Đại Mỗ*|Quận Hà Đông, Hà Nội: Phường Dương Nội*|Huyện Hoài Đức, Hà Nội: Xã An Khánh*
Xã Tây Phương|Huyện Quốc Oai, Hà Nội: Thị trấn Quốc Oai*; Xã Phượng Sơn*; Xã Ngọc Liệp*|Huyện Thạch Thất, Hà Nội: Xã Hương Ngải; Xã Lam Sơn; Xã Phùng Xá; Xã Thạch Xá; Xã Quang Trung*
Phường Tây Tựu|Quận Bắc Từ Liêm, Hà Nội: Phường Tây Tựu*; Phường Minh Khai*|Huyện Hoài Đức, Hà Nội: Xã Kim Chung*
Phường Tùng Thiện|Thị xã Sơn Tây, Hà Nội: Phường Sơn Lộc*; Phường Xuân Khanh; Xã Xuân Sơn; Phường Trung Hưng*; Xã Thanh Mỹ*; Phường Trung Sơn Trầm
Phường Tương Mai|Quận Hai Bà Trưng, Hà Nội: Phường Đồng Tâm*; Phường Minh Khai*; Phường Trương Định*|Quận Hoàng Mai, Hà Nội: Phường Vĩnh Hưng*; Phường Mai Động*; Phường Tương Mai*; Phường Tân Mai*; Phường Hoàng Văn Thụ*; Phường Giáp Bát*|Quận Thanh Xuân, Hà Nội: Phường Phương Liệt*
Phường Từ Liêm|Quận Cầu Giấy, Hà Nội: Phường Mai Dịch*|Quận Nam Từ Liêm, Hà Nội: Phường Cầu Diễn; Phường Mỹ Đình 1*; Phường Mỹ Đình 2*; Phường Mễ Trì*; Phường Phú Đô*
Phường Việt Hưng|Quận Long Biên, Hà Nội: Phường Thượng Thanh*; Phường Giang Biên*; Phường Đức Giang*; Phường Việt Hưng*; Phường Gia Thụy*; Phường Phúc Lợi*; Phường Phúc Đồng*
Xã Vân Đình|Huyện Ứng Hòa, Hà Nội: Thị trấn Vân Đình; Xã Cao Sơn Tiến; Xã Phương Tú; Xã Tảo Dương Văn
Phường Văn Miếu - Quốc Tử Giám|Quận Ba Đình, Hà Nội: Phường Điện Biên*|Quận Hoàn Kiếm, Hà Nội: Phường Cửa Nam*|Quận Đống Đa, Hà Nội: Phường Văn Miếu Quốc Tử Giám*; Phường Văn Chương; Phường Hàng Bột*; Phường Khâm Thiên; Phường Thổ Quan; Phường Nam Đồng*; Phường Phương Liên Trung Tự*|Quận Hai Bà Trưng, Hà Nội: Phường Nguyễn Du*; Phường Lê Đại Hành*
Phường Vĩnh Hưng|Quận Hai Bà Trưng, Hà Nội: Phường Vĩnh Tuy*|Quận Hoàng Mai, Hà Nội: Phường Thanh Trì*; Phường Vĩnh Hưng*; Phường Lĩnh Nam*
Xã Vĩnh Thanh|Huyện Đông Anh, Hà Nội: Xã Kim Nỗ*; Xã Kim Chung*; Xã Vĩnh Ngọc*; Xã Hải Bối*; Xã Xuân Canh*; Xã Tàm Xá*
Phường Vĩnh Tuy|Quận Hai Bà Trưng, Hà Nội: Phường Thanh Lương*; Phường Vĩnh Tuy*|Quận Hoàng Mai, Hà Nội: Phường Vĩnh Hưng*; Phường Mai Động*
Xã Vật Lại|Huyện Ba Vì, Hà Nội: Xã Phú Châu; Xã Thái Hòa; Xã Đồng Thái; Xã Phú Sơn; Xã Vật Lại
Xã Xuân Mai|Huyện Chương Mỹ, Hà Nội: Thị trấn Xuân Mai; Xã Thủy Xuân Tiên; Xã Tân Tiến*; Xã Nam Phương Tiến
Phường Xuân Phương|Quận Nam Từ Liêm, Hà Nội: Phường Xuân Phương; Phường Phương Canh; Phường Tây Mỗ*; Phường Đại Mỗ*|Quận Bắc Từ Liêm, Hà Nội: Phường Minh Khai*; Phường Phúc Diễn*|Huyện Hoài Đức, Hà Nội: Xã Vân Canh*
Phường Xuân Đỉnh|Quận Tây Hồ, Hà Nội: Phường Xuân La*|Quận Bắc Từ Liêm, Hà Nội: Phường Xuân Đỉnh*; Phường Xuân Tảo*; Phường Cổ Nhuế 1*
Xã Yên Bài|Huyện Ba Vì, Hà Nội: Xã Vân Hòa; Xã Yên Bài|Huyện Thạch Thất, Hà Nội: Xã Thạch Hòa*
Phường Yên Hòa|Quận Cầu Giấy, Hà Nội: Phường Yên Hòa*; Phường Trung Hòa*|Quận Thanh Xuân, Hà Nội: Phường Nhân Chính*|Quận Nam Từ Liêm, Hà Nội: Phường Mễ Trì*
Xã Yên Lãng|Huyện Mê Linh, Hà Nội: Xã Thạch Đà*; Xã Liên Mạc; Xã Chu Phan; Xã Tiến Thịnh*; Xã Văn Khê*; Xã Hoàng Kim|Huyện Đan Phượng, Hà Nội: Xã Trung Châu*; Xã Thọ An*; Xã Thọ Xuân*; Xã Hồng Hà*
Phường Yên Nghĩa|Quận Hà Đông, Hà Nội: Phường Yên Nghĩa*; Phường Đồng Mai*
Phường Yên Sở|Quận Hoàng Mai, Hà Nội: Phường Thịnh Liệt*; Phường Trần Phú*; Phường Hoàng Liệt*; Phường Yên Sở*|Huyện Thanh Trì, Hà Nội: Xã Tứ Hiệp*
Xã Yên Xuân|Huyện Quốc Oai, Hà Nội: Xã Đông Xuân|Huyện Thạch Thất, Hà Nội: Xã Yên Trung; Xã Yên Bình; Xã Tiến Xuân*; Xã Thạch Hòa*
Phường Ô Chợ Dừa|Quận Ba Đình, Hà Nội: Phường Điện Biên*; Phường Thành Công*|Quận Đống Đa, Hà Nội: Phường Cát Linh*; Phường Văn Miếu Quốc Tử Giám*; Phường Ô Chợ Dừa*; Phường Hàng Bột*; Phường Trung Liệt*
Xã Ô Diên|Quận Bắc Từ Liêm, Hà Nội: Phường Tây Tựu*|Huyện Đan Phượng, Hà Nội: Xã Hồng Hà*; Xã Liên Hồng*; Xã Liên Hà*; Xã Hạ Mỗ; Xã Liên Trung*; Xã Tân Hội; Xã Tân Lập*
Xã Đa Phúc|Huyện Sóc Sơn, Hà Nội: Xã Tân Hưng; Xã Bắc Phú; Xã Việt Long; Xã Xuân Giang; Xã Đức Hòa; Xã Kim Lũ; Xã Xuân Thu
Xã Đan Phượng|Huyện Đan Phượng, Hà Nội: Thị trấn Phùng; Xã Thượng Mỗ; Xã Đan Phượng; Xã Đồng Tháp; Xã Song Phượng
Xã Đoài Phương|Thị xã Sơn Tây, Hà Nội: Xã Kim Sơn; Xã Sơn Đông; Xã Cổ Đông*
Xã Đông Anh|Huyện Đông Anh, Hà Nội: Thị trấn Đông Anh*; Xã Tiên Dương*; Xã Uy Nỗ*; Xã Liên Hà*; Xã Việt Hùng*; Xã Dục Tú*; Xã Vĩnh Ngọc*; Xã Cổ Loa; Xã Xuân Canh*; Xã Tàm Xá*; Xã Mai Lâm; Xã Đông Hội
Phường Đông Ngạc|Quận Bắc Từ Liêm, Hà Nội: Phường Đông Ngạc*; Phường Đức Thắng; Phường Thụy Phương*; Phường Xuân Đỉnh*; Phường Minh Khai*; Phường Cổ Nhuế 2*
Phường Đại Mỗ|Quận Cầu Giấy, Hà Nội: Phường Trung Hòa*|Quận Thanh Xuân, Hà Nội: Phường Nhân Chính*|Quận Nam Từ Liêm, Hà Nội: Phường Mễ Trì*; Phường Phú Đô*; Phường Đại Mỗ*; Phường Trung Văn*|Quận Hà Đông, Hà Nội: Phường Mộ Lao*; Phường Dương Nội*
Xã Đại Thanh|Huyện Thanh Trì, Hà Nội: Thị trấn Văn Điển*; Xã Tả Thanh Oai*; Xã Hữu Hòa*; Xã Tam Hiệp*; Xã Vĩnh Quỳnh*|Quận Hà Đông, Hà Nội: Phường Kiến Hưng*
Xã Đại Xuyên|Huyện Phú Xuyên, Hà Nội: Xã Khai Thái; Xã Phúc Tiến; Xã Tri Thủy; Xã Đại Xuyên; Xã Bạch Hạ; Xã Quang Lãng; Xã Minh Tân
Phường Định Công|Quận Hoàng Mai, Hà Nội: Phường Định Công*; Phường Đại Kim*; Phường Giáp Bát*; Phường Thịnh Liệt*; Phường Hoàng Liệt*|Huyện Thanh Trì, Hà Nội: Xã Tân Triều*; Xã Thanh Liệt*
Phường Đống Đa|Quận Đống Đa, Hà Nội: Phường Ô Chợ Dừa*; Phường Láng Hạ*; Phường Nam Đồng*; Phường Quang Trung*; Phường Trung Liệt*; Phường Thịnh Quang
Xã Ứng Hòa|Huyện Ứng Hòa, Hà Nội: Xã Trung Tú; Xã Đồng Tân; Xã Minh Đức; Xã Trầm Lộng; Xã Kim Đường; Xã Đại Hùng; Xã Đông Lỗ; Xã Đại Cường
Xã Ứng Thiên|Huyện Ứng Hòa, Hà Nội: Xã Hoa Viên; Xã Quảng Phú Cầu; Xã Trường Thịnh; Xã Liên Bạt
''',
    'Hà Tĩnh': '''
Phường Bắc Hồng Lĩnh|Thị xã Hồng Lĩnh, Hà Tĩnh: Phường Bắc Hồng; Phường Trung Lương; Phường Đức Thuận|Huyện Nghi Xuân, Hà Tĩnh: Xã Xuân Lam
Xã Can Lộc|Huyện Can Lộc, Hà Tĩnh: Thị trấn Nghèn; Xã Thiên Lộc; Xã Vượng Lộc
Xã Cẩm Bình|Thành phố Hà Tĩnh, Hà Tĩnh: Xã Thạch Bình; Xã Cẩm Bình; Xã Cẩm Vịnh|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Cẩm Thành
Xã Cẩm Duệ|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Cẩm Thạch; Xã Cẩm Duệ; Xã Cẩm Mỹ
Xã Cẩm Hưng|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Cẩm Hà; Xã Cẩm Hưng; Xã Cẩm Thịnh
Xã Cẩm Lạc|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Cẩm Sơn; Xã Cẩm Lạc; Xã Cẩm Minh
Xã Cẩm Trung|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Cẩm Lĩnh; Xã Cẩm Lộc; Xã Cẩm Trung
Xã Cẩm Xuyên|Huyện Cẩm Xuyên, Hà Tĩnh: Thị trấn Cẩm Xuyên; Xã Cẩm Quang; Xã Cẩm Quan
Xã Cổ Đạm|Huyện Nghi Xuân, Hà Tĩnh: Xã Cổ Đạm; Xã Xuân Liên; Xã Cương Gián
Xã Gia Hanh|Huyện Can Lộc, Hà Tĩnh: Xã Thanh Lộc; Xã Gia Hanh; Xã Khánh Vĩnh Yên
Phường Hoành Sơn|Thị xã Kỳ Anh, Hà Tĩnh: Xã Kỳ Lợi*; Phường Kỳ Phương; Phường Kỳ Liên; Phường Kỳ Nam
Phường Hà Huy Tập|Thành phố Hà Tĩnh, Hà Tĩnh: Phường Đại Nài*; Xã Thạch Đài; Xã Tân Lâm Hương
Xã Hà Linh|Huyện Hương Khê, Hà Tĩnh: Xã Điền Mỹ; Xã Hà Linh
Xã Hương Bình|Huyện Hương Khê, Hà Tĩnh: Xã Hòa Hải; Xã Phúc Đồng; Xã Hương Bình
Xã Hương Khê|Huyện Hương Khê, Hà Tĩnh: Thị trấn Hương Khê; Xã Hương Long; Xã Phú Gia
Xã Hương Phố|Huyện Hương Khê, Hà Tĩnh: Xã Hương Thủy; Xã Hương Giang; Xã Gia Phố
Xã Hương Sơn|Huyện Hương Sơn, Hà Tĩnh: Thị trấn Phố Châu; Xã Sơn Ninh; Xã Sơn Trung; Xã Sơn Bằng; Xã Sơn Phú
Xã Hương Xuân|Huyện Hương Khê, Hà Tĩnh: Xã Hương Vĩnh; Xã Hương Xuân; Xã Hương Lâm
Xã Hương Đô|Huyện Hương Khê, Hà Tĩnh: Xã Lộc Yên; Xã Hương Đô; Xã Hương Trà
Phường Hải Ninh|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Hải|Thị xã Kỳ Anh, Hà Tĩnh: Phường Kỳ Ninh; Xã Kỳ Hà
Xã Hồng Lộc|Huyện Thạch Hà, Hà Tĩnh: Xã Tân Lộc; Xã Hồng Lộc
Xã Kim Hoa|Huyện Hương Sơn, Hà Tĩnh: Xã Kim Hoa; Xã Hàm Trường
Xã Kỳ Anh|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Phú; Xã Kỳ Tiến; Xã Kỳ Giang; Thị trấn Kỳ Đồng
Xã Kỳ Hoa|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Tân|Thị xã Kỳ Anh, Hà Tĩnh: Xã Kỳ Hoa
Xã Kỳ Khang|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Khang; Xã Kỳ Thọ; Xã Kỳ Thư
Xã Kỳ Lạc|Huyện Kỳ Anh, Hà Tĩnh: Xã Lâm Hợp; Xã Kỳ Lạc
Xã Kỳ Thượng|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Thượng; Xã Kỳ Sơn
Xã Kỳ Văn|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Văn; Xã Kỳ Trung; Xã Kỳ Tây
Xã Kỳ Xuân|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Xuân; Xã Kỳ Bắc; Xã Kỳ Phong
Xã Lộc Hà|Huyện Thạch Hà, Hà Tĩnh: Xã Thịnh Lộc; Xã Bình An; Thị trấn Lộc Hà; Xã Thạch Kim
Xã Mai Hoa|Huyện Vũ Quang, Hà Tĩnh: Xã Ân Phú; Xã Đức Giang; Xã Đức Lĩnh
Xã Mai Phụ|Huyện Thạch Hà, Hà Tĩnh: Xã Phù Lưu; Xã Thạch Mỹ; Xã Thạch Châu; Xã Mai Phụ
Phường Nam Hồng Lĩnh|Thị xã Hồng Lĩnh, Hà Tĩnh: Phường Nam Hồng; Phường Đậu Liêu; Xã Thuận Lộc
Xã Nghi Xuân|Huyện Nghi Xuân, Hà Tĩnh: Thị trấn Xuân An; Xã Xuân Giang; Xã Xuân Viên; Xã Xuân Hồng; Xã Xuân Lĩnh
Xã Phúc Trạch|Huyện Hương Khê, Hà Tĩnh: Xã Phúc Trạch; Xã Hương Trạch; Xã Hương Liên
Phường Sông Trí|Huyện Kỳ Anh, Hà Tĩnh: Xã Kỳ Châu|Thị xã Kỳ Anh, Hà Tĩnh: Phường Hưng Trí; Xã Kỳ Lợi*; Phường Kỳ Trinh
Xã Sơn Giang|Huyện Hương Sơn, Hà Tĩnh: Xã Sơn Lâm; Xã Sơn Giang; Xã Quang Diệm
Xã Sơn Hồng|Huyện Hương Sơn, Hà Tĩnh: Xã Sơn Hồng; Xã Sơn Lĩnh
Xã Sơn Kim 1|Huyện Hương Sơn, Hà Tĩnh: Xã Sơn Kim 1
Xã Sơn Kim 2|Huyện Hương Sơn, Hà Tĩnh: Xã Sơn Kim 2
Xã Sơn Tiến|Huyện Hương Sơn, Hà Tĩnh: Xã Sơn Tiến; Xã Sơn Lễ; Xã An Hòa Thịnh
Xã Sơn Tây|Huyện Hương Sơn, Hà Tĩnh: Thị trấn Tây Sơn; Xã Sơn Tây
Xã Thiên Cầm|Huyện Cẩm Xuyên, Hà Tĩnh: Thị trấn Thiên Cầm; Xã Cẩm Nhượng; Xã Nam Phúc Thăng
Phường Thành Sen|Thành phố Hà Tĩnh, Hà Tĩnh: Phường Nam Hà; Phường Bắc Hà; Phường Tân Giang; Phường Đại Nài*; Phường Hà Huy Tập; Phường Thạch Quý; Phường Trần Phú; Phường Văn Yên; Phường Thạch Hưng
Xã Thượng Đức|Huyện Vũ Quang, Hà Tĩnh: Xã Đức Hương; Xã Đức Bồng; Xã Đức Liên
Xã Thạch Hà|Huyện Thạch Hà, Hà Tĩnh: Thị trấn Thạch Hà; Xã Thạch Sơn; Xã Thạch Long
Xã Thạch Khê|Thành phố Hà Tĩnh, Hà Tĩnh: Xã Thạch Hải; Xã Đỉnh Bàn; Xã Thạch Khê
Xã Thạch Lạc|Thành phố Hà Tĩnh, Hà Tĩnh: Xã Thạch Lạc; Xã Tượng Sơn; Xã Thạch Thắng
Xã Thạch Xuân|Huyện Thạch Hà, Hà Tĩnh: Xã Thạch Xuân; Xã Nam Điền
Xã Tiên Điền|Huyện Nghi Xuân, Hà Tĩnh: Thị trấn Tiên Điền; Xã Xuân Yên; Xã Xuân Mỹ; Xã Xuân Thành
Xã Toàn Lưu|Huyện Thạch Hà, Hà Tĩnh: Xã Ngọc Sơn; Xã Lưu Vĩnh Sơn
Xã Trường Lưu|Huyện Can Lộc, Hà Tĩnh: Xã Kim Song Trường; Xã Thường Nga; Xã Phú Lộc
Phường Trần Phú|Thành phố Hà Tĩnh, Hà Tĩnh: Phường Thạch Trung; Phường Thạch Hạ; Phường Đồng Môn; Xã Hộ Độ
Xã Tùng Lộc|Huyện Can Lộc, Hà Tĩnh: Xã Thuần Thiện; Xã Tùng Lộc
Xã Tứ Mỹ|Huyện Hương Sơn, Hà Tĩnh: Xã Châu Bình; Xã Tân Mỹ Hà; Xã Mỹ Long
Xã Việt Xuyên|Huyện Thạch Hà, Hà Tĩnh: Xã Việt Tiến; Xã Thạch Ngọc
Xã Vũ Quang|Huyện Vũ Quang, Hà Tĩnh: Thị trấn Vũ Quang; Xã Thọ Điền; Xã Hương Minh; Xã Quang Thọ
Phường Vũng Áng|Thị xã Kỳ Anh, Hà Tĩnh: Xã Kỳ Lợi*; Phường Kỳ Thịnh; Phường Kỳ Long
Xã Xuân Lộc|Huyện Can Lộc, Hà Tĩnh: Xã Xuân Lộc; Xã Quang Lộc; Xã Sơn Lộc
Xã Yên Hòa|Huyện Cẩm Xuyên, Hà Tĩnh: Xã Yên Hòa; Xã Cẩm Dương
Xã Đan Hải|Huyện Nghi Xuân, Hà Tĩnh: Xã Xuân Hội; Xã Đan Trường; Xã Xuân Phổ; Xã Xuân Hải
Xã Đông Kinh|Huyện Thạch Hà, Hà Tĩnh: Xã Ích Hậu; Xã Thạch Kênh; Xã Thạch Liên
Xã Đồng Lộc|Huyện Can Lộc, Hà Tĩnh: Xã Thượng Lộc; Thị trấn Đồng Lộc; Xã Mỹ Lộc
Xã Đồng Tiến|Thành phố Hà Tĩnh, Hà Tĩnh: Xã Thạch Trị; Xã Thạch Văn; Xã Thạch Hội
Xã Đức Minh|Huyện Đức Thọ, Hà Tĩnh: Xã Tùng Châu; Xã Trường Sơn; Xã Liên Minh
Xã Đức Quang|Huyện Đức Thọ, Hà Tĩnh: Xã Quang Vĩnh; Xã Yên Hồ; Xã Bùi La Nhân
Xã Đức Thịnh|Huyện Đức Thọ, Hà Tĩnh: Xã Thanh Bình Thịnh; Xã Lâm Trung Thủy; Xã An Dũng
Xã Đức Thọ|Huyện Đức Thọ, Hà Tĩnh: Thị trấn Đức Thọ; Xã Tùng Ảnh; Xã Hòa Lạc; Xã Tân Dân
Xã Đức Đồng|Huyện Đức Thọ, Hà Tĩnh: Xã Đức Đồng; Xã Đức Lạng; Xã Tân Hương
''',
    'Hưng Yên': '''
Xã A Sào|Huyện Quỳnh Phụ, Thái Bình: Xã An Khê; Xã An Đồng; Xã An Hiệp; Xã An Thái
Xã Bình Nguyên|Huyện Kiến Xương, Thái Bình: Xã An Bình; Xã Bình Nguyên; Xã Thanh Tân
Xã Bình Thanh|Huyện Kiến Xương, Thái Bình: Xã Minh Quang; Xã Minh Tân; Xã Bình Thanh
Xã Bình Định|Huyện Kiến Xương, Thái Bình: Xã Nam Bình; Xã Bình Định; Xã Hồng Tiến
Xã Bắc Thái Ninh|Huyện Thái Thụy, Thái Bình: Xã Dương Hồng Thủy; Xã Thái Phúc
Xã Bắc Thụy Anh|Huyện Thái Thụy, Thái Bình: Xã Thụy Quỳnh; Xã Thụy Việt; Xã Thụy Văn
Xã Bắc Tiên Hưng|Huyện Đông Hưng, Thái Bình: Xã Liên An Đô; Xã Phú Lương; Xã Mê Linh; Xã Lô Giang
Xã Bắc Đông Hưng|Huyện Đông Hưng, Thái Bình: Xã Đông Phương; Xã Đông Cường; Xã Đông Xá
Xã Bắc Đông Quan|Huyện Đông Hưng, Thái Bình: Xã Hà Giang; Xã Đông Kinh; Xã Đông Vinh
Xã Châu Ninh|Huyện Khoái Châu, Hưng Yên: Xã Tứ Dân; Xã Tân Châu; Xã Đông Ninh; Xã Đại Tập
Xã Chí Minh|Huyện Khoái Châu, Hưng Yên: Xã Chí Minh; Xã Thuần Hưng; Xã Nguyễn Huệ
Xã Diên Hà|Huyện Hưng Hà, Thái Bình: Xã Quang Trung; Xã Duyên Hải; Xã Văn Cẩm
Xã Hiệp Cường|Huyện Kim Động, Hưng Yên: Xã Song Mai; Xã Hùng An; Xã Ngọc Thanh*; Xã Hiệp Cường
Xã Hoàn Long|Huyện Yên Mỹ, Hưng Yên: Xã Đồng Than; Xã Hoàn Long|Huyện Khoái Châu, Hưng Yên: Xã Đông Tảo
Xã Hoàng Hoa Thám|Huyện Tiên Lữ, Hưng Yên: Thị trấn Vương; Xã Hưng Đạo; Xã Nhật Tân; Xã An Viên
Xã Hưng Hà|Huyện Hưng Hà, Thái Bình: Thị trấn Hưng Hà; Xã Thống Nhất; Xã Hòa Bình; Xã Minh Khai; Xã Kim Trung; Xã Hồng Lĩnh; Xã Văn Lang
Xã Hưng Phú|Huyện Tiền Hải, Thái Bình: Xã Nam Trung; Xã Nam Hưng; Xã Nam Phú
Phường Hồng Châu|Thành phố Hưng Yên, Hưng Yên: Phường Hồng Châu; Xã Quảng Châu; Xã Hoàng Hanh
Xã Hồng Minh|Huyện Hưng Hà, Thái Bình: Xã Chí Hòa; Xã Minh Hòa; Xã Hồng Minh
Xã Hồng Quang|Huyện Ân Thi, Hưng Yên: Xã Hồ Tùng Mậu; Xã Tiền Phong; Xã Hồng Quang; Xã Hạ Lễ
Xã Hồng Vũ|Huyện Kiến Xương, Thái Bình: Xã Vũ Công; Xã Hồng Vũ
Xã Khoái Châu|Huyện Khoái Châu, Hưng Yên: Thị trấn Khoái Châu; Xã Đông Kết; Xã Liên Khê; Xã Phùng Hưng
Xã Kiến Xương|Huyện Kiến Xương, Thái Bình: Thị trấn Kiến Xương; Xã Bình Minh; Xã Quang Bình; Xã Quang Minh; Xã Quang Trung
Xã Long Hưng|Huyện Hưng Hà, Thái Bình: Xã Tân Lễ; Thị trấn Hưng Nhân; Xã Liên Hiệp; Xã Tiến Đức; Xã Thái Hưng
Xã Lê Lợi|Huyện Kiến Xương, Thái Bình: Xã Lê Lợi; Xã Thống Nhất
Xã Lê Quý Đôn|Huyện Hưng Hà, Thái Bình: Xã Hồng An; Xã Minh Tân; Xã Độc Lập
Xã Lương Bằng|Huyện Kim Động, Hưng Yên: Thị trấn Lương Bằng; Xã Phạm Ngũ Lão; Xã Chính Nghĩa; Xã Diên Hồng
Xã Lạc Đạo|Huyện Văn Lâm, Hưng Yên: Xã Lạc Đạo*; Xã Chỉ Đạo; Xã Minh Hải
Xã Minh Thọ|Huyện Quỳnh Phụ, Thái Bình: Xã Quỳnh Hoa; Xã Quỳnh Thọ; Xã Quỳnh Giao; Xã Quỳnh Minh
Xã Mễ Sở|Huyện Văn Giang, Hưng Yên: Xã Thắng Lợi; Xã Mễ Sở|Huyện Khoái Châu, Hưng Yên: Xã Bình Minh
Phường Mỹ Hào|Thị xã Mỹ Hào, Hưng Yên: Phường Bần Yên Nhân; Phường Phan Đình Phùng; Xã Cẩm Xá; Phường Nhân Hòa
Xã Nam Cường|Huyện Tiền Hải, Thái Bình: Xã Nam Cường; Xã Nam Chính; Xã Nam Thịnh; Xã Nam Tiến
Xã Nam Thái Ninh|Huyện Thái Thụy, Thái Bình: Xã Thái Thịnh; Xã Thuần Thành; Xã Thái Thọ
Xã Nam Thụy Anh|Huyện Thái Thụy, Thái Bình: Xã Thụy Duyên; Xã Thụy Thanh; Xã Thụy Phong
Xã Nam Tiên Hưng|Huyện Đông Hưng, Thái Bình: Xã Liên Hoa; Xã Trọng Quan; Xã Hồng Giang; Xã Minh Phú
Xã Nam Tiền Hải|Huyện Tiền Hải, Thái Bình: Xã Nam Hà; Xã Nam Hồng; Xã Nam Hải
Xã Nam Đông Hưng|Huyện Đông Hưng, Thái Bình: Xã Xuân Quang Động; Xã Đông Hoàng
Xã Nghĩa Dân|Huyện Kim Động, Hưng Yên: Xã Nghĩa Dân; Xã Toàn Thắng; Xã Vĩnh Xá; Xã Đồng Thanh
Xã Nghĩa Trụ|Huyện Văn Giang, Hưng Yên: Xã Nghĩa Trụ; Xã Long Hưng; Xã Vĩnh Khúc
Xã Nguyễn Du|Huyện Quỳnh Phụ, Thái Bình: Xã Quỳnh Khê; Xã Châu Sơn; Xã Quỳnh Nguyên
Xã Nguyễn Trãi|Huyện Ân Thi, Hưng Yên: Xã Đa Lộc; Xã Đặng Lễ; Xã Cẩm Ninh; Xã Nguyễn Trãi
Xã Nguyễn Văn Linh|Huyện Yên Mỹ, Hưng Yên: Xã Nguyễn Văn Linh; Xã Ngọc Long; Xã Liêu Xá
Xã Ngọc Lâm|Huyện Quỳnh Phụ, Thái Bình: Xã Quỳnh Lâm; Xã Quỳnh Hoàng; Xã Quỳnh Ngọc
Xã Ngự Thiên|Huyện Hưng Hà, Thái Bình: Xã Cộng Hòa; Xã Canh Tân; Xã Hòa Tiến; Xã Tân Hòa
Xã Như Quỳnh|Huyện Văn Lâm, Hưng Yên: Thị trấn Như Quỳnh; Xã Tân Quang; Xã Đình Dù*; Xã Trưng Trắc; Xã Lạc Hồng
Xã Phạm Ngũ Lão|Huyện Ân Thi, Hưng Yên: Xã Phù Ủng; Xã Bắc Sơn; Xã Bãi Sậy; Xã Đào Dương
Phường Phố Hiến|Thành phố Hưng Yên, Hưng Yên: Phường Hiến Nam; Phường An Tảo; Phường Lê Lợi; Phường Minh Khai; Xã Trung Nghĩa; Xã Liên Phương
Xã Phụ Dực|Huyện Quỳnh Phụ, Thái Bình: Xã An Ninh; Thị trấn An Bài; Xã An Thanh; Xã An Vũ; Xã An Mỹ
Xã Phụng Công|Huyện Văn Giang, Hưng Yên: Xã Xuân Quan; Xã Cửu Cao; Xã Phụng Công
Xã Quang Hưng|Huyện Phù Cừ, Hưng Yên: Thị trấn Trần Cao; Xã Minh Tân; Xã Quang Hưng; Xã Tống Phan
Xã Quang Lịch|Huyện Kiến Xương, Thái Bình: Xã Vũ Lễ; Xã Quang Lịch; Xã Hòa Bình
Xã Quỳnh An|Huyện Quỳnh Phụ, Thái Bình: Xã An Vinh; Xã Đông Hải; Xã Trang Bảo Xá
Xã Quỳnh Phụ|Huyện Quỳnh Phụ, Thái Bình: Thị trấn Quỳnh Côi; Xã Quỳnh Hồng; Xã Quỳnh Hải; Xã Quỳnh Hội; Xã Quỳnh Mỹ; Xã Quỳnh Hưng
Phường Sơn Nam|Thành phố Hưng Yên, Hưng Yên: Phường Lam Sơn; Xã Bảo Khê; Xã Phú Cường; Xã Hùng Cường|Huyện Kim Động, Hưng Yên: Xã Ngọc Thanh*
Phường Thái Bình|Thành phố Thái Bình, Thái Bình: Phường Lê Hồng Phong; Phường Bồ Xuyên; Phường Tiền Phong; Xã Tân Bình|Huyện Vũ Thư, Thái Bình: Xã Phúc Thành; Xã Tân Phong; Xã Tân Hòa
Xã Thái Ninh|Huyện Thái Thụy, Thái Bình: Xã Thái Thượng; Xã Thái Nguyên; Xã Hòa An; Xã Thái Hưng
Xã Thái Thụy|Huyện Thái Thụy, Thái Bình: Thị trấn Diêm Điền; Xã Thụy Trình; Xã Thụy Bình; Xã Thụy Hải; Xã Thụy Liên
Xã Thư Trì|Huyện Vũ Thư, Thái Bình: Xã Hiệp Hòa; Xã Song Lãng; Xã Minh Lãng
Xã Thư Vũ|Huyện Vũ Thư, Thái Bình: Xã Vũ Hội; Xã Việt Thuận; Xã Vũ Vinh; Xã Vũ Vân
Phường Thượng Hồng|Thị xã Mỹ Hào, Hưng Yên: Xã Dương Quang; Xã Hòa Phong; Phường Bạch Sam; Phường Minh Đức
Xã Thần Khê|Huyện Hưng Hà, Thái Bình: Xã Bắc Sơn; Xã Đông Đô; Xã Tây Đô; Xã Chi Lăng
Xã Thụy Anh|Huyện Thái Thụy, Thái Bình: Xã Thụy Hưng; Xã Dương Phúc; Xã Thụy Sơn
Xã Tiên Hoa|Huyện Tiên Lữ, Hưng Yên: Xã Lệ Xá; Xã Trung Dũng; Xã Cương Chính
Xã Tiên Hưng|Huyện Đông Hưng, Thái Bình: Xã Minh Tân; Xã Hồng Việt; Xã Thăng Long; Xã Hồng Bạch
Xã Tiên La|Huyện Hưng Hà, Thái Bình: Xã Tân Tiến; Xã Đoan Hùng; Xã Phúc Khánh; Xã Thái Phương
Xã Tiên Lữ|Huyện Tiên Lữ, Hưng Yên: Xã Hải Thắng; Xã Thiện Phiến; Xã Thụy Lôi
Xã Tiên Tiến|Huyện Phù Cừ, Hưng Yên: Xã Đình Cao; Xã Nhật Quang; Xã Tiên Tiến
Xã Tiền Hải|Huyện Tiền Hải, Thái Bình: Thị trấn Tiền Hải; Xã Vũ Lăng; Xã Tây Lương; Xã Tây Ninh; Xã An Ninh
Xã Triệu Việt Vương|Huyện Khoái Châu, Hưng Yên: Xã Phạm Hồng Thái; Xã Ông Đình; Xã Tân Dân; Xã An Vĩ
Xã Trà Giang|Huyện Kiến Xương, Thái Bình: Xã Trà Giang; Xã Quốc Tuấn; Xã Hồng Thái
Phường Trà Lý|Thành phố Thái Bình, Thái Bình: Xã Đông Hòa; Phường Hoàng Diệu; Xã Đông Mỹ; Xã Đông Thọ|Huyện Đông Hưng, Thái Bình: Xã Đông Dương
Phường Trần Hưng Đạo|Thành phố Thái Bình, Thái Bình: Phường Đề Thám; Phường Quang Trung; Phường Trần Hưng Đạo; Xã Phú Xuân
Phường Trần Lãm|Thành phố Thái Bình, Thái Bình: Phường Kỳ Bá; Phường Trần Lãm; Xã Vũ Chính; Xã Vũ Đông; Xã Vũ Lạc|Huyện Kiến Xương, Thái Bình: Xã Tây Sơn
Xã Tân Hưng|Thành phố Hưng Yên, Hưng Yên: Xã Phương Nam; Xã Tân Hưng|Huyện Tiên Lữ, Hưng Yên: Xã Thủ Sỹ
Xã Tân Thuận|Huyện Vũ Thư, Thái Bình: Xã Tân Lập; Xã Bách Thuận; Xã Tự Tân
Xã Tân Tiến|Huyện Quỳnh Phụ, Thái Bình: Xã An Dục; Xã An Tràng; Xã Đồng Tiến
Xã Tây Thái Ninh|Huyện Thái Thụy, Thái Bình: Xã Thái Giang; Xã Sơn Hà
Xã Tây Thụy Anh|Huyện Thái Thụy, Thái Bình: Xã Thụy Ninh; Xã Thụy Chính; Xã Thụy Dân
Xã Tây Tiền Hải|Huyện Tiền Hải, Thái Bình: Xã Phương Công; Xã Vân Trường; Xã Bắc Hải
Xã Tống Trân|Huyện Phù Cừ, Hưng Yên: Xã Tam Đa; Xã Nguyên Hòa; Xã Tống Trân
Xã Việt Tiến|Huyện Khoái Châu, Hưng Yên: Xã Dân Tiến; Xã Đồng Tiến; Xã Việt Hòa
Xã Việt Yên|Huyện Yên Mỹ, Hưng Yên: Xã Thanh Long; Xã Yên Phú; Xã Việt Yên
Xã Văn Giang|Huyện Văn Giang, Hưng Yên: Thị trấn Văn Giang; Xã Liên Nghĩa; Xã Tân Tiến
Phường Vũ Phúc|Thành phố Thái Bình, Thái Bình: Phường Phú Khánh; Xã Vũ Phúc|Huyện Vũ Thư, Thái Bình: Xã Song An; Xã Trung An; Xã Nguyên Xá
Xã Vũ Quý|Huyện Kiến Xương, Thái Bình: Xã Vũ Ninh; Xã Vũ An; Xã Vũ Quý; Xã Vũ Trung
Xã Vũ Thư|Huyện Vũ Thư, Thái Bình: Thị trấn Vũ Thư; Xã Minh Khai; Xã Dũng Nghĩa; Xã Minh Quang; Xã Tam Quang; Xã Hòa Bình
Xã Vũ Tiên|Huyện Vũ Thư, Thái Bình: Xã Vũ Đoài; Xã Vũ Tiến; Xã Duy Nhất; Xã Hồng Phong
Xã Vạn Xuân|Huyện Vũ Thư, Thái Bình: Xã Hồng Lý; Xã Đồng Thanh; Xã Xuân Hòa; Xã Việt Hùng
Xã Xuân Trúc|Huyện Ân Thi, Hưng Yên: Xã Vân Du; Xã Xuân Trúc; Xã Quảng Lãng
Xã Yên Mỹ|Huyện Yên Mỹ, Hưng Yên: Thị trấn Yên Mỹ; Xã Tân Lập; Xã Trung Hòa; Xã Tân Minh
Xã Ái Quốc|Huyện Tiền Hải, Thái Bình: Xã Tây Giang; Xã Ái Quốc
Xã Ân Thi|Huyện Ân Thi, Hưng Yên: Thị trấn Ân Thi; Xã Quang Vinh; Xã Hoàng Hoa Thám
Xã Đoàn Đào|Huyện Phù Cừ, Hưng Yên: Xã Phan Sào Nam; Xã Minh Hoàng; Xã Đoàn Đào
Xã Đông Hưng|Huyện Đông Hưng, Thái Bình: Thị trấn Đông Hưng; Xã Đông Sơn; Xã Đông La; Xã Nguyên Xá; Xã Đông Hợp; Xã Đông Các
Xã Đông Quan|Huyện Đông Hưng, Thái Bình: Xã Đông Tân; Xã Đông Quan; Xã Đông Á
Xã Đông Thái Ninh|Huyện Thái Thụy, Thái Bình: Xã Thái Đô; Xã Thái Xuyên; Xã Mỹ Lộc; Xã Tân Học
Xã Đông Thụy Anh|Huyện Thái Thụy, Thái Bình: Xã Thụy Trường; Xã Hồng Dũng; Xã An Tân; Xã Thụy Xuân
Xã Đông Tiên Hưng|Huyện Đông Hưng, Thái Bình: Xã Phong Dương Tiến; Xã Phú Châu
Xã Đông Tiền Hải|Huyện Tiền Hải, Thái Bình: Xã Đông Trà; Xã Đông Long; Xã Đông Xuyên; Xã Đông Quang
Phường Đường Hào|Thị xã Mỹ Hào, Hưng Yên: Phường Dị Sử; Phường Phùng Chí Kiên; Xã Xuân Dục; Xã Ngọc Lâm; Xã Hưng Long
Xã Đại Đồng|Huyện Văn Lâm, Hưng Yên: Xã Lạc Đạo*; Xã Đại Đồng; Xã Việt Hưng; Xã Đình Dù*; Xã Lương Tài
Xã Đồng Bằng|Huyện Quỳnh Phụ, Thái Bình: Xã An Cầu; Xã An Ấp; Xã An Quý; Xã An Lễ
Xã Đồng Châu|Huyện Tiền Hải, Thái Bình: Xã Đông Hoàng; Xã Đông Minh; Xã Đông Cơ; Xã Đông Lâm
Xã Đức Hợp|Huyện Kim Động, Hưng Yên: Xã Phú Thọ; Xã Mai Động; Xã Đức Hợp
''',
    'Hải Phòng': '''
Phường An Biên|Quận Lê Chân, Hải Phòng: Phường An Biên*; Phường Trần Nguyên Hãn*; Phường An Dương; Phường Vĩnh Niệm*
Phường An Dương|Quận Hồng Bàng, Hải Phòng: Phường An Hưng*|Quận An Dương, Hải Phòng: Phường Lê Lợi*; Phường Tân Tiến*; Phường Nam Sơn; Phường An Hải*; Phường Đồng Thái*
Xã An Hưng|Huyện An Lão, Hải Phòng: Xã Chiến Thắng; Xã An Thọ; Xã An Thái
Phường An Hải|Quận An Dương, Hải Phòng: Phường Lê Lợi*; Phường An Hải*; Phường Đồng Thái*; Phường An Đồng; Phường Hồng Thái
Xã An Khánh|Huyện An Lão, Hải Phòng: Xã Thái Sơn*; Xã Tân Viên; Xã Mỹ Đức
Xã An Lão|Huyện An Lão, Hải Phòng: Thị trấn An Lão; Xã An Tiến; Xã An Thắng; Thị trấn Trường Sơn*; Xã Tân Dân; Xã Thái Sơn*
Phường An Phong|Quận Hồng Bàng, Hải Phòng: Phường Đại Bản*|Quận An Dương, Hải Phòng: Phường Lê Lợi*; Phường Lê Thiện*; Phường An Hòa; Phường Hồng Phong; Phường Tân Tiến*
Xã An Phú|Huyện Nam Sách, Hải Dương: Xã An Bình; Xã Cộng Hòa*; Xã An Phú
Xã An Quang|Huyện An Lão, Hải Phòng: Xã Quang Hưng; Xã Quang Trung; Xã Quốc Tuấn
Xã An Thành|Huyện Kim Thành, Hải Dương: Xã Ngũ Phúc; Xã Kim Tân; Xã Kim Đính
Xã An Trường|Huyện An Lão, Hải Phòng: Xã Bát Trang; Xã Trường Thọ; Xã Trường Thành
Xã Bình Giang|Huyện Bình Giang, Hải Dương: Xã Vĩnh Hồng*; Xã Long Xuyên; Xã Tân Việt; Xã Hồng Khê; Xã Cổ Bì
Đặc khu Bạch Long Vĩ|Huyện Bạch Long Vĩ, Hải Phòng: Huyện Bạch Long Vĩ
Phường Bạch Đằng|Thành phố Thủy Nguyên, Hải Phòng: Phường Minh Đức; Xã Bạch Đằng; Phường Phạm Ngũ Lão
Phường Bắc An Phụ|Thành phố Chí Linh, Hải Dương: Phường Văn Đức*|Thị xã Kinh Môn, Hải Dương: Xã Bạch Đằng; Phường Thất Hùng; Xã Lê Ninh
Xã Bắc Thanh Miện|Huyện Thanh Miện, Hải Dương: Xã Hồng Quang; Xã Lam Sơn; Xã Lê Hồng
Phường Chu Văn An|Thành phố Chí Linh, Hải Dương: Phường Sao Đỏ; Phường Cộng Hòa*; Phường Văn An; Phường Chí Minh; Phường Văn Đức*; Phường Thái Học
Phường Chí Linh|Thành phố Chí Linh, Hải Dương: Phường Phả Lại; Phường Cổ Thành; Xã Nhân Huệ
Xã Chí Minh|Huyện Tứ Kỳ, Hải Dương: Xã Chí Minh; Xã An Thanh; Xã Văn Tố
Xã Chấn Hưng|Huyện Tiên Lãng, Hải Phòng: Xã Bắc Hưng; Xã Nam Hưng; Xã Tây Hưng; Xã Đông Hưng
Đặc khu Cát Hải|Huyện Cát Hải, Hải Phòng: Thị trấn Cát Bà; Thị trấn Cát Hải; Xã Nghĩa Lộ; Xã Đồng Bài; Xã Hoàng Châu; Xã Văn Phong; Xã Phù Long; Xã Gia Luận; Xã Hiền Hào; Xã Trân Châu; Xã Việt Hải; Xã Xuân Đám
Xã Cẩm Giang|Huyện Cẩm Giàng, Hải Dương: Thị trấn Cẩm Giang; Xã Cẩm Hoàng; Xã Định Sơn
Xã Cẩm Giàng|Huyện Cẩm Giàng, Hải Dương: Xã Cẩm Hưng; Xã Ngọc Liên; Xã Lương Điền; Xã Phúc Điền*
Phường Dương Kinh|Quận Dương Kinh, Hải Phòng: Phường Anh Dũng*; Phường Hải Thành*; Phường Hòa Nghĩa; Phường Tân Thành*
Xã Gia Lộc|Huyện Gia Lộc, Hải Dương: Thị trấn Gia Lộc*; Xã Yết Kiêu*; Xã Gia Phúc*; Xã Gia Tiến; Xã Lê Lợi*
Xã Gia Phúc|Huyện Gia Lộc, Hải Dương: Thị trấn Gia Lộc*; Xã Gia Phúc*; Xã Toàn Thắng; Xã Hoàng Diệu; Xã Hồng Hưng; Xã Đoàn Thượng*; Xã Thống Kênh*; Xã Quang Đức*
Phường Gia Viên|Quận Ngô Quyền, Hải Phòng: Phường Gia Viên*; Phường Cầu Đất*; Phường Đông Khê*; Phường Đằng Giang; Phường Lạch Tray*
Xã Hà Bắc|Huyện Thanh Hà, Hải Dương: Xã Hồng Lạc*; Xã Tân Việt; Xã Cẩm Việt*
Xã Hà Nam|Huyện Kim Thành, Hải Dương: Xã Hòa Bình*|Huyện Thanh Hà, Hải Dương: Xã Thanh An*; Xã Thanh Lang; Xã Liên Mạc; Xã Thanh Xuân
Xã Hà Tây|Huyện Thanh Hà, Hải Dương: Xã Tân An; Xã Thanh Hải*; Xã An Phượng
Xã Hà Đông|Huyện Thanh Hà, Hải Dương: Xã Thanh Quang; Xã Thanh Hồng; Xã Vĩnh Cường
Phường Hòa Bình|Thành phố Thủy Nguyên, Hải Phòng: Phường Hòa Bình; Phường Thủy Hà*; Phường An Lư*
Xã Hùng Thắng|Huyện Tiên Lãng, Hải Phòng: Xã Hùng Thắng; Xã Vinh Quang
Phường Hưng Đạo|Quận Dương Kinh, Hải Phòng: Phường Đa Phúc; Phường Hưng Đạo; Phường Anh Dũng*; Phường Hải Thành*
Phường Hải An|Quận Hải An, Hải Phòng: Phường Đông Hải 2*; Phường Đằng Lâm; Phường Thành Tô; Phường Đằng Hải; Phường Nam Hải*; Phường Cát Bi; Phường Tràng Cát
Phường Hải Dương|Thành phố Hải Dương, Hải Dương: Phường Ngọc Châu; Phường Nhị Châu; Phường Quang Trung; Phường Trần Hưng Đạo
Xã Hải Hưng|Huyện Thanh Miện, Hải Dương: Xã Ngô Quyền; Xã Tân Trào; Xã Đoàn Kết
Phường Hồng An|Quận Hồng Bàng, Hải Phòng: Phường Quán Toan; Phường Đại Bản*; Phường An Hưng*; Phường An Hồng|Quận An Dương, Hải Phòng: Phường Lê Thiện*; Phường Tân Tiến*
Phường Hồng Bàng|Quận Hồng Bàng, Hải Phòng: Phường Hùng Vương; Phường Sở Dầu; Phường Thượng Lý; Phường Minh Khai; Phường Hoàng Văn Thụ; Phường Phan Bội Châu|Quận Ngô Quyền, Hải Phòng: Phường Gia Viên*
Xã Hồng Châu|Huyện Ninh Giang, Hải Dương: Xã Tân Quang; Xã Văn Hội; Xã Hưng Long
Xã Hợp Tiến|Huyện Nam Sách, Hải Dương: Xã Nam Hưng; Xã Nam Tân; Xã Hợp Tiến
Xã Khúc Thừa Dụ|Huyện Ninh Giang, Hải Dương: Xã Bình Xuyên; Xã Hồng Phong; Xã Kiến Phúc
Xã Kim Thành|Huyện Kim Thành, Hải Dương: Xã Hòa Bình*; Xã Tam Kỳ; Xã Đồng Cẩm; Xã Đại Đức
Phường Kinh Môn|Thị xã Kinh Môn, Hải Dương: Phường An Lưu; Phường Hiệp An; Phường Long Xuyên
Phường Kiến An|Quận Kiến An, Hải Phòng: Phường Đồng Hòa*; Phường Bắc Sơn*; Phường Nam Sơn*; Phường Trần Thành Ngọ*; Phường Văn Đẩu*
Xã Kiến Hưng|Huyện Kiến Thụy, Hải Phòng: Xã Kiến Hưng*; Xã Tân Trào; Xã Đoàn Xá*
Xã Kiến Hải|Huyện Kiến Thụy, Hải Phòng: Xã Tân Phong; Xã Đoàn Xá*; Xã Tú Sơn; Xã Đại Hợp
Xã Kiến Minh|Huyện Kiến Thụy, Hải Phòng: Xã Đông Phương; Xã Đại Đồng; Xã Minh Tân
Xã Kiến Thụy|Huyện Kiến Thụy, Hải Phòng: Thị trấn Núi Đối; Xã Thuận Thiên; Xã Hữu Bằng; Xã Thanh Sơn; Xã Kiến Hưng*
Xã Kẻ Sặt|Huyện Bình Giang, Hải Dương: Thị trấn Kẻ Sặt; Xã Vĩnh Hưng; Xã Hùng Thắng; Xã Vĩnh Hồng*
Xã Lai Khê|Huyện Nam Sách, Hải Dương: Xã Cộng Hòa*|Huyện Kim Thành, Hải Dương: Xã Lai Khê; Xã Vũ Dũng*; Xã Tuấn Việt*|Huyện Thanh Hà, Hải Dương: Xã Cẩm Việt*; Xã Thanh An*
Phường Lê Chân|Quận Ngô Quyền, Hải Phòng: Phường Cầu Đất*; Phường Lạch Tray*|Quận Lê Chân, Hải Phòng: Phường An Biên*; Phường Trần Nguyên Hãn*; Phường Hàng Kênh; Phường Dư Hàng Kênh; Phường Kênh Dương; Phường Vĩnh Niệm*
Phường Lê Thanh Nghị|Thành phố Hải Dương, Hải Dương: Phường Trần Phú*; Phường Thanh Bình; Phường Tân Bình; Phường Lê Thanh Nghị
Phường Lê Ích Mộc|Thành phố Thủy Nguyên, Hải Phòng: Phường Quảng Thanh; Xã Quang Trung*; Phường Lê Hồng Phong*
Phường Lê Đại Hành|Thành phố Chí Linh, Hải Dương: Phường An Lạc; Phường Đồng Lạc; Phường Tân Dân
Phường Lưu Kiếm|Thành phố Thủy Nguyên, Hải Phòng: Xã Liên Xuân*; Phường Lưu Kiếm; Phường Trần Hưng Đạo; Xã Quang Trung*
Xã Lạc Phượng|Huyện Tứ Kỳ, Hải Dương: Xã Quang Trung; Xã Lạc Phượng; Xã Tiên Động*
Xã Mao Điền|Huyện Cẩm Giàng, Hải Dương: Xã Tân Trường; Xã Phúc Điền*; Xã Cẩm Đông
Xã Nam An Phụ|Huyện Nam Sách, Hải Dương: Xã Cộng Hòa*|Thị xã Kinh Môn, Hải Dương: Xã Quang Thành; Xã Thăng Long; Xã Lạc Long|Huyện Kim Thành, Hải Dương: Xã Vũ Dũng*; Xã Tuấn Việt*
Xã Nam Sách|Huyện Nam Sách, Hải Dương: Thị trấn Nam Sách; Xã Hồng Phong; Xã Đồng Lạc
Xã Nam Thanh Miện|Huyện Thanh Miện, Hải Dương: Xã Chi Lăng Bắc; Xã Chi Lăng Nam; Xã Thanh Giang; Xã Hồng Phong
Phường Nam Triệu|Thành phố Thủy Nguyên, Hải Phòng: Phường Nam Triệu Giang; Phường Tam Hưng; Phường Lập Lễ
Phường Nam Đồ Sơn|Quận Đồ Sơn, Hải Phòng: Phường Ngọc Xuyên*; Phường Vạn Hương*; Phường Minh Đức; Phường Bàng La; Phường Hợp Đức
Phường Nam Đồng|Thành phố Hải Dương, Hải Dương: Phường Nam Đồng; Xã Tiền Tiến
Xã Nghi Dương|Huyện Kiến Thụy, Hải Phòng: Xã Ngũ Phúc; Xã Kiến Quốc; Xã Du Lễ
Xã Nguyên Giáp|Huyện Tứ Kỳ, Hải Dương: Xã Tiên Động*; Xã Nguyên Giáp; Xã Hà Kỳ; Xã Hà Thanh
Xã Nguyễn Bỉnh Khiêm|Huyện Vĩnh Bảo, Hải Phòng: Xã Lý Học; Xã Hòa Bình; Xã Trấn Dương
Xã Nguyễn Lương Bằng|Huyện Bình Giang, Hải Dương: Xã Nhân Quyền|Huyện Thanh Miện, Hải Dương: Xã Thanh Tùng*; Xã Phạm Kha; Xã Đoàn Tùng*
Phường Nguyễn Trãi|Thành phố Chí Linh, Hải Dương: Phường Bến Tắm; Xã Hoàng Hoa Thám; Xã Bắc An
Phường Nguyễn Đại Năng|Thị xã Kinh Môn, Hải Dương: Phường Thái Thịnh; Phường Hiến Thành; Xã Minh Hòa
Phường Ngô Quyền|Quận Ngô Quyền, Hải Phòng: Phường Máy Chai; Phường Vạn Mỹ; Phường Cầu Tre; Phường Gia Viên*; Phường Đông Khê*
Phường Nhị Chiểu|Thị xã Kinh Môn, Hải Dương: Phường Duy Tân; Phường Tân Dân; Phường Minh Tân; Phường Phú Thứ
Xã Ninh Giang|Huyện Ninh Giang, Hải Dương: Xã Vĩnh Hòa; Thị trấn Ninh Giang; Xã Hồng Dụ; Xã Hiệp Lực
Phường Phù Liễn|Quận Kiến An, Hải Phòng: Phường Đồng Hòa*; Phường Bắc Sơn*; Phường Nam Sơn*; Phường Ngọc Sơn; Phường Trần Thành Ngọ*; Phường Văn Đẩu*; Phường Bắc Hà|Huyện An Lão, Hải Phòng: Thị trấn Trường Sơn*
Xã Phú Thái|Thị xã Kinh Môn, Hải Dương: Xã Thượng Quận*|Huyện Kim Thành, Hải Dương: Thị trấn Phú Thái; Xã Kim Xuyên; Xã Kim Anh; Xã Kim Liên
Phường Phạm Sư Mạnh|Thị xã Kinh Môn, Hải Dương: Phường Phạm Thái; Phường An Sinh; Phường Hiệp Sơn
Xã Quyết Thắng|Huyện Tiên Lãng, Hải Phòng: Xã Đại Thắng; Xã Tiên Cường; Xã Tự Cường
Xã Thanh Hà|Huyện Thanh Hà, Hải Dương: Thị trấn Thanh Hà; Xã Thanh Tân; Xã Thanh Sơn
Xã Thanh Miện|Huyện Thanh Miện, Hải Dương: Thị trấn Thanh Miện*; Xã Tứ Cường; Xã Ngũ Hùng; Xã Cao Thắng
Phường Thiên Hương|Thành phố Thủy Nguyên, Hải Phòng: Phường Lê Hồng Phong*; Phường Thiên Hương; Phường Hoàng Lâm; Phường Hoa Động*
Phường Thành Đông|Thành phố Hải Dương, Hải Dương: Phường Cẩm Thượng; Phường Bình Hàn; Phường Nguyễn Trãi; Xã An Thượng
Xã Thái Tân|Huyện Nam Sách, Hải Dương: Xã An Sơn; Xã Thái Tân; Xã Minh Tân
Xã Thượng Hồng|Huyện Bình Giang, Hải Dương: Xã Thúc Kháng*; Xã Tân Hồng*; Xã Thái Minh*; Xã Thái Dương*; Xã Thái Hòa*; Xã Bình Xuyên|Huyện Thanh Miện, Hải Dương: Xã Thanh Tùng*; Xã Đoàn Tùng*
Phường Thạch Khôi|Thành phố Hải Dương, Hải Dương: Phường Thạch Khôi; Xã Liên Hồng; Xã Gia Xuyên|Huyện Gia Lộc, Hải Dương: Xã Thống Nhất*
Phường Thủy Nguyên|Thành phố Thủy Nguyên, Hải Phòng: Phường Thủy Hà*; Phường An Lư*; Phường Thủy Đường; Phường Hoa Động*; Phường Dương Quan
Xã Tiên Lãng|Huyện Tiên Lãng, Hải Phòng: Thị trấn Tiên Lãng; Xã Quyết Tiến; Xã Khởi Nghĩa; Xã Tiên Thanh
Xã Tiên Minh|Huyện Tiên Lãng, Hải Phòng: Xã Tân Minh*; Xã Tiên Thắng; Xã Tiên Minh
Xã Trường Tân|Huyện Gia Lộc, Hải Dương: Xã Phạm Trấn; Xã Đoàn Thượng*; Xã Thống Kênh*; Xã Nhật Quang; Xã Quang Đức*|Huyện Thanh Miện, Hải Dương: Thị trấn Thanh Miện*
Phường Trần Hưng Đạo|Thành phố Chí Linh, Hải Dương: Xã Hưng Đạo; Xã Lê Lợi; Phường Cộng Hòa*
Phường Trần Liễu|Thị xã Kinh Môn, Hải Dương: Xã Hiệp Hòa; Xã Thượng Quận*; Phường An Phụ
Phường Trần Nhân Tông|Thành phố Chí Linh, Hải Dương: Phường Hoàng Tiến; Phường Hoàng Tân; Phường Văn Đức*
Xã Trần Phú|Huyện Nam Sách, Hải Dương: Xã Hiệp Cát; Xã Quốc Tuấn; Xã Trần Phú
Xã Tuệ Tĩnh|Huyện Cẩm Giàng, Hải Dương: Xã Cẩm Văn; Xã Cẩm Vũ; Xã Đức Chính
Xã Tân An|Huyện Ninh Giang, Hải Dương: Xã Đức Phúc; Xã An Đức; Xã Tân Phong
Phường Tân Hưng|Thành phố Hải Dương, Hải Dương: Phường Trần Phú*; Phường Hải Tân; Phường Tân Hưng; Xã Ngọc Sơn
Xã Tân Kỳ|Huyện Tứ Kỳ, Hải Dương: Xã Hưng Đạo*; Xã Kỳ Sơn; Xã Tân Kỳ; Xã Đại Hợp; Xã Dân An
Xã Tân Minh|Huyện Tiên Lãng, Hải Phòng: Xã Cấp Tiến; Xã Kiến Thiết; Xã Đoàn Lập; Xã Tân Minh*
Xã Tứ Kỳ|Huyện Tứ Kỳ, Hải Dương: Thị trấn Tứ Kỳ; Xã Quang Phục; Xã Quang Khải; Xã Minh Đức
Phường Tứ Minh|Thành phố Hải Dương, Hải Dương: Phường Tứ Minh*|Huyện Cẩm Giàng, Hải Dương: Thị trấn Lai Cách*; Xã Cẩm Đoài
Phường Việt Hòa|Thành phố Hải Dương, Hải Dương: Phường Tứ Minh*; Phường Việt Hòa|Huyện Cẩm Giàng, Hải Dương: Thị trấn Lai Cách*; Xã Cao An
Xã Việt Khê|Thành phố Thủy Nguyên, Hải Phòng: Xã Liên Xuân*; Xã Ninh Sơn
Xã Vĩnh Am|Huyện Vĩnh Bảo, Hải Phòng: Xã Liên Am; Xã Tam Cường; Xã Cao Minh
Xã Vĩnh Bảo|Huyện Vĩnh Bảo, Hải Phòng: Thị trấn Vĩnh Bảo; Xã Tân Hưng; Xã Tân Liên; Xã Vĩnh Hưng
Xã Vĩnh Hòa|Huyện Vĩnh Bảo, Hải Phòng: Xã Vĩnh Hòa; Xã Hùng Tiến
Xã Vĩnh Hải|Huyện Vĩnh Bảo, Hải Phòng: Xã Vĩnh Hải; Xã Tiền Phong
Xã Vĩnh Lại|Huyện Ninh Giang, Hải Dương: Xã Ứng Hòe; Xã Nghĩa An; Xã Tân Hương
Xã Vĩnh Thuận|Huyện Vĩnh Bảo, Hải Phòng: Xã Dũng Tiến; Xã Giang Biên; Xã Vĩnh An
Xã Vĩnh Thịnh|Huyện Vĩnh Bảo, Hải Phòng: Xã Thắng Thủy; Xã Trung Lập; Xã Việt Tiến
Xã Yết Kiêu|Huyện Gia Lộc, Hải Dương: Xã Thống Nhất*; Xã Yết Kiêu*; Xã Lê Lợi*
Phường Ái Quốc|Thành phố Hải Dương, Hải Dương: Phường Ái Quốc; Xã Quyết Thắng|Huyện Thanh Hà, Hải Dương: Xã Hồng Lạc*
Phường Đông Hải|Quận Hải An, Hải Phòng: Phường Đông Hải 1; Phường Đông Hải 2*; Phường Nam Hải*
Xã Đường An|Huyện Bình Giang, Hải Dương: Xã Thúc Kháng*; Xã Tân Hồng*; Xã Thái Minh*; Xã Thái Dương*; Xã Thái Hòa*
Xã Đại Sơn|Huyện Thanh Hà, Hải Dương: Xã Thanh Hải*|Huyện Tứ Kỳ, Hải Dương: Xã Đại Sơn; Xã Hưng Đạo*; Xã Bình Lãng
Phường Đồ Sơn|Quận Đồ Sơn, Hải Phòng: Phường Ngọc Xuyên*; Phường Hải Sơn; Phường Vạn Hương*|Quận Dương Kinh, Hải Phòng: Phường Tân Thành*
''',
    'Hồ Chí Minh': '''
Phường An Hội Tây|Quận Gò Vấp, Hồ Chí Minh: Phường 12; Phường 14
Phường An Hội Đông|Quận Gò Vấp, Hồ Chí Minh: Phường 15; Phường 16
Phường An Khánh|Thành phố Thủ Đức, Hồ Chí Minh: Phường Thảo Điền; Phường An Phú*; Phường An Khánh; Phường An Lợi Đông; Phường Thủ Thiêm
Xã An Long|Huyện Phú Giáo, Bình Dương: Xã An Linh; Xã An Long; Xã Tân Long
Phường An Lạc|Quận Bình Tân, Hồ Chí Minh: Phường Bình Trị Đông B; Phường An Lạc; Phường An Lạc A
Phường An Nhơn|Quận Gò Vấp, Hồ Chí Minh: Phường 6; Phường 5
Xã An Nhơn Tây|Huyện Củ Chi, Hồ Chí Minh: Xã Phú Mỹ Hưng; Xã An Phú; Xã An Nhơn Tây
Phường An Phú|Thành phố Thuận An, Bình Dương: Phường Bình Chuẩn*; Phường An Phú
Phường An Phú Đông|Quận 12, Hồ Chí Minh: Phường Thạnh Lộc; Phường An Phú Đông
Xã An Thới Đông|Huyện Cần Giờ, Hồ Chí Minh: Xã An Thới Đông*; Xã Lý Nhơn
Phường An Đông|Quận 5, Hồ Chí Minh: Phường 9; Phường 7; Phường 5
Phường Bà Rịa|Thành phố Bà Rịa, Bà Rịa - Vũng Tàu: Phường Phước Hưng; Phường Phước Nguyên; Phường Long Toàn; Phường Phước Trung
Xã Bà Điểm|Huyện Hóc Môn, Hồ Chí Minh: Xã Trung Chánh; Xã Xuân Thới Thượng; Xã Bà Điểm
Phường Bàn Cờ|Quận 3, Hồ Chí Minh: Phường 4*; Phường 5; Phường 3; Phường 2; Phường 1
Xã Bàu Bàng|Huyện Bàu Bàng, Bình Dương: Thị trấn Lai Uyên*
Xã Bàu Lâm|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Xã Tân Lâm; Xã Bàu Lâm
Xã Bình Chánh|Huyện Bình Chánh, Hồ Chí Minh: Xã An Phú Tây*; Xã Tân Quý Tây; Xã Bình Chánh
Xã Bình Châu|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Xã Bình Châu
Phường Bình Cơ|Thành phố Tân Uyên, Bình Dương: Phường Hội Nghĩa|Huyện Bắc Tân Uyên, Bình Dương: Xã Bình Mỹ
Phường Bình Dương|Thành phố Thủ Dầu Một, Bình Dương: Phường Hòa Phú; Phường Phú Mỹ; Phường Phú Tân|Thành phố Tân Uyên, Bình Dương: Phường Phú Chánh
Xã Bình Giã|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Xã Bình Giã; Xã Bình Trung; Xã Quảng Thành
Phường Bình Hòa|Thành phố Thuận An, Bình Dương: Phường Bình Hòa; Phường Vĩnh Phú*
Xã Bình Hưng|Quận 8, Hồ Chí Minh: Phường 7*|Huyện Bình Chánh, Hồ Chí Minh: Xã Bình Hưng; Xã Phong Phú
Phường Bình Hưng Hòa|Quận Tân Phú, Hồ Chí Minh: Phường Sơn Kỳ*|Quận Bình Tân, Hồ Chí Minh: Phường Bình Hưng Hòa; Phường Bình Hưng Hòa A*
Xã Bình Khánh|Huyện Cần Giờ, Hồ Chí Minh: Xã Bình Khánh; Xã Tam Thôn Hiệp; Xã An Thới Đông*
Xã Bình Lợi|Huyện Bình Chánh, Hồ Chí Minh: Xã Bình Lợi; Xã Lê Minh Xuân
Phường Bình Lợi Trung|Quận Bình Thạnh, Hồ Chí Minh: Phường 13; Phường 11; Phường 5
Xã Bình Mỹ|Huyện Củ Chi, Hồ Chí Minh: Xã Trung An; Xã Hòa Phú; Xã Bình Mỹ
Phường Bình Phú|Quận 6, Hồ Chí Minh: Phường 11; Phường 10|Quận 8, Hồ Chí Minh: Phường 16*
Phường Bình Quới|Quận Bình Thạnh, Hồ Chí Minh: Phường 27; Phường 28
Phường Bình Thạnh|Quận Bình Thạnh, Hồ Chí Minh: Phường 26; Phường 12; Phường 14
Phường Bình Thới|Quận 11, Hồ Chí Minh: Phường 3; Phường 8*; Phường 10
Phường Bình Tiên|Quận 6, Hồ Chí Minh: Phường 1; Phường 8; Phường 7
Phường Bình Trưng|Thành phố Thủ Đức, Hồ Chí Minh: Phường An Phú*; Phường Bình Trưng Đông; Phường Bình Trưng Tây
Phường Bình Trị Đông|Quận Bình Tân, Hồ Chí Minh: Phường Bình Hưng Hòa A*; Phường Bình Trị Đông; Phường Bình Trị Đông A*
Phường Bình Tân|Quận Bình Tân, Hồ Chí Minh: Phường Bình Hưng Hòa B; Phường Bình Trị Đông A*; Phường Tân Tạo*
Phường Bình Tây|Quận 6, Hồ Chí Minh: Phường 9; Phường 2
Phường Bình Đông|Quận 8, Hồ Chí Minh: Phường 5*; Phường 6; Phường 7*|Huyện Bình Chánh, Hồ Chí Minh: Xã An Phú Tây*
Phường Bảy Hiền|Quận Tân Bình, Hồ Chí Minh: Phường 12; Phường 11; Phường 10
Xã Bắc Tân Uyên|Huyện Bắc Tân Uyên, Bình Dương: Xã Tân Định; Thị trấn Tân Thành; Xã Đất Cuốc
Phường Bến Cát|Huyện Bàu Bàng, Bình Dương: Xã Tân Hưng; Xã Lai Hưng|Thành phố Bến Cát, Bình Dương: Phường Mỹ Phước*
Phường Bến Thành|Quận 1, Hồ Chí Minh: Phường Bến Thành; Phường Nguyễn Thái Bình*; Phường Phạm Ngũ Lão; Phường Cầu Ông Lãnh*
Phường Chánh Hiệp|Thành phố Thủ Dầu Một, Bình Dương: Phường Định Hòa; Phường Hiệp An*; Phường Tương Bình Hiệp; Phường Chánh Mỹ*
Phường Chánh Hưng|Quận 8, Hồ Chí Minh: Phường Rạch Ông; Phường Hưng Phú; Phường 4; Phường 5*
Phường Chánh Phú Hòa|Huyện Bàu Bàng, Bình Dương: Xã Hưng Hòa|Thành phố Bến Cát, Bình Dương: Phường Chánh Phú Hòa
Xã Châu Pha|Thành phố Phú Mỹ, Bà Rịa - Vũng Tàu: Xã Châu Pha; Xã Tóc Tiên
Xã Châu Đức|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Xã Xà Bang; Xã Cù Bị
Phường Chợ Lớn|Quận 5, Hồ Chí Minh: Phường 12; Phường 11; Phường 14; Phường 13
Phường Chợ Quán|Quận 5, Hồ Chí Minh: Phường 4; Phường 2; Phường 1
Phường Cát Lái|Thành phố Thủ Đức, Hồ Chí Minh: Phường Cát Lái; Phường Thạnh Mỹ Lợi
Đặc khu Côn Đảo|Huyện Côn Đảo, Bà Rịa - Vũng Tàu: Huyện Côn Đảo
Xã Cần Giờ|Huyện Cần Giờ, Hồ Chí Minh: Thị trấn Cần Thạnh; Xã Long Hòa
Phường Cầu Kiệu|Quận Phú Nhuận, Hồ Chí Minh: Phường 7; Phường 1; Phường 2; Phường 15*
Phường Cầu Ông Lãnh|Quận 1, Hồ Chí Minh: Phường Cầu Ông Lãnh*; Phường Cô Giang; Phường Nguyễn Cư Trinh; Phường Cầu Kho
Xã Củ Chi|Huyện Củ Chi, Hồ Chí Minh: Xã Phước Vĩnh An; Xã Tân Phú Trung; Xã Tân Thông Hội
Phường Diên Hồng|Quận 10, Hồ Chí Minh: Phường 14*; Phường 8; Phường 6
Phường Dĩ An|Thành phố Dĩ An, Bình Dương: Phường Dĩ An; Phường Tân Đông Hiệp*; Phường An Bình
Xã Dầu Tiếng|Huyện Dầu Tiếng, Bình Dương: Thị trấn Dầu Tiếng; Xã Định An; Xã Định Thành; Xã Định Hiệp*
Phường Gia Định|Quận Bình Thạnh, Hồ Chí Minh: Phường 7; Phường 2; Phường 1; Phường 17
Phường Gò Vấp|Quận Gò Vấp, Hồ Chí Minh: Phường 17; Phường 10
Phường Hiệp Bình|Thành phố Thủ Đức, Hồ Chí Minh: Phường Hiệp Bình Phước; Phường Hiệp Bình Chánh; Phường Linh Đông*
Xã Hiệp Phước|Huyện Nhà Bè, Hồ Chí Minh: Xã Nhơn Đức; Xã Long Thới; Xã Hiệp Phước
Phường Hòa Bình|Quận 11, Hồ Chí Minh: Phường 5; Phường 14
Xã Hòa Hiệp|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Xã Hòa Hiệp
Phường Hòa Hưng|Quận 10, Hồ Chí Minh: Phường 15; Phường 13; Phường 14*; Phường 12
Xã Hòa Hội|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Xã Hòa Bình; Xã Hòa Hưng; Xã Hòa Hội
Phường Hòa Lợi|Thành phố Bến Cát, Bình Dương: Phường Hòa Lợi; Phường Tân Định
Xã Hóc Môn|Huyện Hóc Môn, Hồ Chí Minh: Thị trấn Hóc Môn; Xã Tân Hiệp; Xã Tân Xuân
Xã Hưng Long|Huyện Bình Chánh, Hồ Chí Minh: Xã Hưng Long; Xã Đa Phước; Xã Qui Đức
Phường Hạnh Thông|Quận Gò Vấp, Hồ Chí Minh: Phường 1; Phường 3
Xã Hồ Tràm|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Thị trấn Phước Bửu; Xã Phước Thuận; Xã Phước Tân
Phường Khánh Hội|Quận 4, Hồ Chí Minh: Phường 9; Phường 8; Phường 4*; Phường 2*; Phường 15*
Xã Kim Long|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Xã Bàu Chinh; Xã Láng Lớn; Thị trấn Kim Long
Phường Linh Xuân|Thành phố Thủ Đức, Hồ Chí Minh: Phường Linh Xuân; Phường Linh Trung; Phường Linh Tây*
Phường Long Bình|Thành phố Thủ Đức, Hồ Chí Minh: Phường Long Bình; Phường Long Thạnh Mỹ*
Xã Long Hòa|Huyện Dầu Tiếng, Bình Dương: Xã Minh Thạnh*; Xã Minh Tân*; Xã Long Hòa; Xã Long Tân
Phường Long Hương|Thành phố Bà Rịa, Bà Rịa - Vũng Tàu: Phường Long Hương; Phường Kim Dinh; Xã Tân Hưng
Xã Long Hải|Huyện Long Đất, Bà Rịa - Vũng Tàu: Thị trấn Long Hải; Xã Phước Tỉnh; Xã Phước Hưng
Phường Long Nguyên|Huyện Bàu Bàng, Bình Dương: Xã Long Nguyên|Thành phố Bến Cát, Bình Dương: Phường Mỹ Phước*; Phường An Điền
Phường Long Phước|Thành phố Thủ Đức, Hồ Chí Minh: Phường Trường Thạnh; Phường Long Phước
Xã Long Sơn|Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu: Xã Long Sơn
Phường Long Trường|Thành phố Thủ Đức, Hồ Chí Minh: Phường Long Trường; Phường Phú Hữu
Xã Long Điền|Huyện Long Đất, Bà Rịa - Vũng Tàu: Thị trấn Long Điền; Xã Tam An
Phường Lái Thiêu|Thành phố Thuận An, Bình Dương: Phường Lái Thiêu; Phường Bình Nhâm; Phường Vĩnh Phú*
Phường Minh Phụng|Quận 11, Hồ Chí Minh: Phường 7; Phường 1; Phường 16
Xã Minh Thạnh|Huyện Dầu Tiếng, Bình Dương: Xã Minh Hòa; Xã Minh Thạnh*; Xã Minh Tân*
Xã Nghĩa Thành|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Xã Đá Bạc; Xã Nghĩa Thành
Xã Ngãi Giao|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Thị trấn Ngãi Giao; Xã Bình Ba; Xã Suối Nghệ
Phường Nhiêu Lộc|Quận 3, Hồ Chí Minh: Phường 14; Phường 12; Phường 11; Phường 9
Xã Nhuận Đức|Huyện Củ Chi, Hồ Chí Minh: Xã Nhuận Đức; Xã Phạm Văn Cội; Xã Trung Lập Hạ
Xã Nhà Bè|Huyện Nhà Bè, Hồ Chí Minh: Thị trấn Nhà Bè; Xã Phước Kiển; Xã Phước Lộc; Xã Phú Xuân
Phường Phú An|Thành phố Thủ Dầu Một, Bình Dương: Phường Tân An; Phường Hiệp An*|Thành phố Bến Cát, Bình Dương: Xã Phú An
Xã Phú Giáo|Huyện Phú Giáo, Bình Dương: Thị trấn Phước Vĩnh; Xã An Bình; Xã Tam Lập*
Xã Phú Hòa Đông|Huyện Củ Chi, Hồ Chí Minh: Xã Phú Hòa Đông; Xã Tân Thạnh Tây; Xã Tân Thạnh Đông
Phường Phú Lâm|Quận 6, Hồ Chí Minh: Phường 14; Phường 13; Phường 12
Phường Phú Lợi|Thành phố Thủ Dầu Một, Bình Dương: Phường Hiệp Thành*; Phường Phú Lợi; Phường Phú Hòa
Phường Phú Mỹ|Thành phố Phú Mỹ, Bà Rịa - Vũng Tàu: Phường Phú Mỹ; Phường Mỹ Xuân
Phường Phú Nhuận|Quận Phú Nhuận, Hồ Chí Minh: Phường 8; Phường 10; Phường 11; Phường 15*; Phường 13
Phường Phú Thuận|Quận 7, Hồ Chí Minh: Phường Phú Thuận; Phường Phú Mỹ*
Phường Phú Thạnh|Quận Tân Phú, Hồ Chí Minh: Phường Phú Thạnh; Phường Hiệp Tân; Phường Tân Thới Hòa*
Phường Phú Thọ|Quận 11, Hồ Chí Minh: Phường 15; Phường 11; Phường 8*
Phường Phú Thọ Hòa|Quận Tân Phú, Hồ Chí Minh: Phường Tân Quý*; Phường Tân Thành*; Phường Phú Thọ Hòa
Phường Phú Định|Quận 8, Hồ Chí Minh: Phường Xóm Củi; Phường 14; Phường 15; Phường 16*
Xã Phước Hòa|Huyện Phú Giáo, Bình Dương: Xã Tam Lập*; Xã Vĩnh Hòa; Xã Phước Hòa
Xã Phước Hải|Huyện Long Đất, Bà Rịa - Vũng Tàu: Xã Phước Hội; Thị trấn Phước Hải
Phường Phước Long|Thành phố Thủ Đức, Hồ Chí Minh: Phường Phước Long B; Phường Phước Long A; Phường Phước Bình
Xã Phước Thành|Huyện Phú Giáo, Bình Dương: Xã Phước Sang; Xã An Thái; Xã Tân Hiệp
Phường Phước Thắng|Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu: Phường 11; Phường 12
Phường Rạch Dừa|Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu: Phường Thắng Nhất; Phường Rạch Dừa; Phường 10
Phường Sài Gòn|Quận 1, Hồ Chí Minh: Phường Đa Kao*; Phường Bến Nghé; Phường Nguyễn Thái Bình*
Phường Tam Bình|Thành phố Thủ Đức, Hồ Chí Minh: Phường Bình Chiểu; Phường Tam Bình; Phường Tam Phú
Phường Tam Long|Thành phố Bà Rịa, Bà Rịa - Vũng Tàu: Phường Long Tâm; Xã Long Phước; Xã Hòa Long
Phường Tam Thắng|Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu: Phường 7; Phường Nguyễn An Ninh; Phường 8; Phường 9
Xã Thanh An|Huyện Dầu Tiếng, Bình Dương: Xã Định Hiệp*; Xã An Lập*; Xã Thanh An; Xã Thanh Tuyền*
Phường Thuận An|Thành phố Thuận An, Bình Dương: Phường An Thạnh; Phường Hưng Định; Xã An Sơn
Phường Thuận Giao|Thành phố Thuận An, Bình Dương: Phường Bình Chuẩn*; Phường Thuận Giao
Xã Thái Mỹ|Huyện Củ Chi, Hồ Chí Minh: Xã Trung Lập Thượng; Xã Phước Thạnh; Xã Thái Mỹ
Phường Thông Tây Hội|Quận Gò Vấp, Hồ Chí Minh: Phường 8; Phường 11
Xã Thường Tân|Huyện Bắc Tân Uyên, Bình Dương: Xã Hiếu Liêm; Xã Lạc An; Xã Tân Mỹ*; Xã Thường Tân
Xã Thạnh An|Huyện Cần Giờ, Hồ Chí Minh: Xã Thạnh An
Phường Thạnh Mỹ Tây|Quận Bình Thạnh, Hồ Chí Minh: Phường 25; Phường 19; Phường 22
Phường Thới An|Quận 12, Hồ Chí Minh: Phường Thạnh Xuân; Phường Thới An
Phường Thới Hòa|Thành phố Bến Cát, Bình Dương: Phường Thới Hòa
Phường Thủ Dầu Một|Thành phố Thủ Dầu Một, Bình Dương: Phường Hiệp Thành*; Phường Phú Cường; Phường Phú Thọ; Phường Chánh Nghĩa; Phường Chánh Mỹ*
Phường Thủ Đức|Thành phố Thủ Đức, Hồ Chí Minh: Phường Linh Chiểu; Phường Linh Tây*; Phường Linh Đông*; Phường Bình Thọ; Phường Trường Thọ
Phường Trung Mỹ Tây|Quận 12, Hồ Chí Minh: Phường Tân Chánh Hiệp; Phường Trung Mỹ Tây
Xã Trừ Văn Thố|Huyện Bàu Bàng, Bình Dương: Xã Trừ Văn Thố; Xã Cây Trường II; Thị trấn Lai Uyên*
Xã Tân An Hội|Huyện Củ Chi, Hồ Chí Minh: Thị trấn Củ Chi; Xã Phước Hiệp; Xã Tân An Hội
Phường Tân Bình|Quận Tân Bình, Hồ Chí Minh: Phường 13; Phường 14; Phường 15*
Phường Tân Hiệp|Thành phố Tân Uyên, Bình Dương: Phường Tân Hiệp; Phường Khánh Bình
Phường Tân Hòa|Quận Tân Bình, Hồ Chí Minh: Phường 6; Phường 8; Phường 9
Phường Tân Hưng|Quận 7, Hồ Chí Minh: Phường Tân Kiểng; Phường Tân Hưng; Phường Tân Quy; Phường Tân Phong
Phường Tân Hải|Thành phố Phú Mỹ, Bà Rịa - Vũng Tàu: Phường Tân Hòa; Phường Tân Hải
Phường Tân Khánh|Thành phố Tân Uyên, Bình Dương: Phường Tân Phước Khánh; Phường Tân Vĩnh Hiệp; Phường Thạnh Phước; Xã Thạnh Hội; Phường Thái Hòa*
Phường Tân Mỹ|Quận 7, Hồ Chí Minh: Phường Tân Phú; Phường Phú Mỹ*
Xã Tân Nhựt|Quận 8, Hồ Chí Minh: Phường 16*|Quận Bình Tân, Hồ Chí Minh: Phường Tân Tạo A*|Huyện Bình Chánh, Hồ Chí Minh: Thị trấn Tân Túc; Xã Tân Nhựt; Xã Tân Kiên*
Phường Tân Phú|Quận Tân Phú, Hồ Chí Minh: Phường Tân Thành*; Phường Phú Trung; Phường Hòa Thạnh; Phường Tân Thới Hòa*
Phường Tân Phước|Thành phố Phú Mỹ, Bà Rịa - Vũng Tàu: Phường Phước Hòa; Phường Tân Phước
Phường Tân Sơn|Quận Tân Bình, Hồ Chí Minh: Phường 15*
Phường Tân Sơn Hòa|Quận Tân Bình, Hồ Chí Minh: Phường 2; Phường 1; Phường 3
Phường Tân Sơn Nhì|Quận Tân Phú, Hồ Chí Minh: Phường Tân Sơn Nhì; Phường Sơn Kỳ*; Phường Tân Quý*; Phường Tân Thành*
Phường Tân Sơn Nhất|Quận Tân Bình, Hồ Chí Minh: Phường 4; Phường 7; Phường 5
Phường Tân Thuận|Quận 7, Hồ Chí Minh: Phường Tân Thuận Đông; Phường Tân Thuận Tây; Phường Bình Thuận
Phường Tân Thành|Thành phố Phú Mỹ, Bà Rịa - Vũng Tàu: Xã Sông Xoài; Phường Hắc Dịch
Phường Tân Thới Hiệp|Quận 12, Hồ Chí Minh: Phường Hiệp Thành; Phường Tân Thới Hiệp
Phường Tân Tạo|Quận Bình Tân, Hồ Chí Minh: Phường Tân Tạo*; Phường Tân Tạo A*|Huyện Bình Chánh, Hồ Chí Minh: Xã Tân Kiên*
Phường Tân Uyên|Thành phố Tân Uyên, Bình Dương: Phường Uyên Hưng; Xã Bạch Đằng|Huyện Bắc Tân Uyên, Bình Dương: Xã Tân Lập; Xã Tân Mỹ*
Xã Tân Vĩnh Lộc|Quận Bình Tân, Hồ Chí Minh: Phường Tân Tạo*|Huyện Bình Chánh, Hồ Chí Minh: Xã Phạm Văn Hai*; Xã Vĩnh Lộc B
Phường Tân Đông Hiệp|Thành phố Tân Uyên, Bình Dương: Phường Thái Hòa*|Thành phố Dĩ An, Bình Dương: Phường Tân Bình; Phường Tân Đông Hiệp*
Phường Tân Định|Quận 1, Hồ Chí Minh: Phường Tân Định; Phường Đa Kao*
Phường Tây Nam|Huyện Dầu Tiếng, Bình Dương: Xã An Lập*; Xã Thanh Tuyền*|Thành phố Bến Cát, Bình Dương: Phường An Tây
Phường Tây Thạnh|Quận Tân Phú, Hồ Chí Minh: Phường Tây Thạnh; Phường Sơn Kỳ*
Phường Tăng Nhơn Phú|Thành phố Thủ Đức, Hồ Chí Minh: Phường Long Thạnh Mỹ*; Phường Tân Phú; Phường Hiệp Phú; Phường Tăng Nhơn Phú A; Phường Tăng Nhơn Phú B
Phường Vĩnh Hội|Quận 4, Hồ Chí Minh: Phường 4*; Phường 3; Phường 2*; Phường 1
Xã Vĩnh Lộc|Huyện Bình Chánh, Hồ Chí Minh: Xã Phạm Văn Hai*; Xã Vĩnh Lộc A
Phường Vĩnh Tân|Thành phố Tân Uyên, Bình Dương: Phường Vĩnh Tân|Huyện Bắc Tân Uyên, Bình Dương: Thị trấn Tân Bình
Phường Vũng Tàu|Thành phố Vũng Tàu, Bà Rịa - Vũng Tàu: Phường 1; Phường Thắng Tam; Phường 2; Phường 3; Phường 4; Phường 5; Phường Thắng Nhì
Phường Vườn Lài|Quận 10, Hồ Chí Minh: Phường 10; Phường 9; Phường 1; Phường 2; Phường 4
Xã Xuyên Mộc|Huyện Xuyên Mộc, Bà Rịa - Vũng Tàu: Xã Xuyên Mộc; Xã Bông Trang; Xã Bưng Riềng
Phường Xuân Hòa|Quận 3, Hồ Chí Minh: Phường Võ Thị Sáu; Phường 4*
Xã Xuân Sơn|Huyện Châu Đức, Bà Rịa - Vũng Tàu: Xã Xuân Sơn; Xã Sơn Bình; Xã Suối Rao
Xã Xuân Thới Sơn|Huyện Hóc Môn, Hồ Chí Minh: Xã Tân Thới Nhì; Xã Xuân Thới Sơn; Xã Xuân Thới Đông
Phường Xóm Chiếu|Quận 4, Hồ Chí Minh: Phường 13; Phường 18; Phường 16; Phường 15*
Phường Đông Hòa|Thành phố Dĩ An, Bình Dương: Phường Bình An; Phường Bình Thắng; Phường Đông Hòa
Phường Đông Hưng Thuận|Quận 12, Hồ Chí Minh: Phường Tân Hưng Thuận; Phường Đông Hưng Thuận; Phường Tân Thới Nhất
Xã Đông Thạnh|Huyện Hóc Môn, Hồ Chí Minh: Xã Nhị Bình; Xã Đông Thạnh; Xã Thới Tam Thôn
Xã Đất Đỏ|Huyện Long Đất, Bà Rịa - Vũng Tàu: Thị trấn Đất Đỏ; Xã Phước Long Thọ; Xã Long Tân; Xã Láng Dài
Phường Đức Nhuận|Quận Phú Nhuận, Hồ Chí Minh: Phường 4; Phường 5; Phường 9
''',
    'Khánh Hòa': '''
Xã Anh Dũng|Huyện Ninh Sơn, Ninh Thuận: Xã Hòa Sơn; Xã Ma Nới
Phường Ba Ngòi|Thành phố Cam Ranh, Khánh Hòa: Phường Ba Ngòi; Xã Cam Phước Đông
Xã Bác Ái|Huyện Bác Ái, Ninh Thuận: Xã Phước Tiến; Xã Phước Thắng; Xã Phước Chính
Xã Bác Ái Tây|Huyện Bác Ái, Ninh Thuận: Xã Phước Bình; Xã Phước Hòa; Xã Phước Tân
Xã Bác Ái Đông|Huyện Bác Ái, Ninh Thuận: Xã Phước Thành; Xã Phước Đại
Phường Bảo An|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Phước Mỹ; Phường Bảo An; Xã Thành Hải
Phường Bắc Cam Ranh|Thành phố Cam Ranh, Khánh Hòa: Phường Cam Nghĩa; Phường Cam Phúc Bắc; Xã Cam Thành Nam
Xã Bắc Khánh Vĩnh|Huyện Khánh Vĩnh, Khánh Hòa: Xã Khánh Bình; Xã Khánh Đông
Phường Bắc Nha Trang|Thành phố Nha Trang, Khánh Hòa: Phường Vĩnh Hòa; Phường Vĩnh Hải; Phường Vĩnh Phước; Phường Vĩnh Thọ; Xã Vĩnh Lương; Xã Vĩnh Phương
Xã Bắc Ninh Hòa|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Sơn; Xã Ninh An; Xã Ninh Thọ
Xã Cam An|Huyện Cam Lâm, Khánh Hòa: Xã Cam Phước Tây; Xã Cam An Bắc*; Xã Cam An Nam*
Xã Cam Hiệp|Huyện Cam Lâm, Khánh Hòa: Xã Cam Tân*; Xã Cam Hòa*; Xã Sơn Tân; Xã Cam Hiệp Bắc*; Xã Cam Hiệp Nam*; Xã Suối Tân*
Phường Cam Linh|Thành phố Cam Ranh, Khánh Hòa: Phường Cam Thuận; Phường Cam Lợi; Phường Cam Linh
Xã Cam Lâm|Huyện Cam Lâm, Khánh Hòa: Xã Cam Tân*; Xã Cam Hòa*; Xã Cam Hải Đông; Xã Cam Hải Tây; Xã Cam Hiệp Bắc*; Thị trấn Cam Đức; Xã Cam Hiệp Nam*; Xã Cam Thành Bắc; Xã Cam An Bắc*; Xã Cam An Nam*; Xã Suối Tân*
Phường Cam Ranh|Thành phố Cam Ranh, Khánh Hòa: Phường Cam Phúc Nam; Phường Cam Lộc; Phường Cam Phú
Xã Cà Ná|Huyện Thuận Nam, Ninh Thuận: Xã Phước Diêm; Xã Cà Ná
Xã Công Hải|Huyện Thuận Bắc, Ninh Thuận: Xã Phước Chiến; Xã Công Hải
Xã Diên Khánh|Huyện Diên Khánh, Khánh Hòa: Thị trấn Diên Khánh; Xã Diên Toàn; Xã Diên An
Xã Diên Lâm|Huyện Diên Khánh, Khánh Hòa: Xã Diên Lâm; Xã Xuân Đồng
Xã Diên Lạc|Huyện Diên Khánh, Khánh Hòa: Xã Diên Lạc; Xã Diên Hòa; Xã Diên Thạnh
Xã Diên Thọ|Huyện Diên Khánh, Khánh Hòa: Xã Diên Thọ; Xã Diên Phước; Xã Diên Tân
Xã Diên Điền|Huyện Diên Khánh, Khánh Hòa: Xã Diên Điền; Xã Diên Sơn; Xã Diên Phú
Phường Hòa Thắng|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Phú; Phường Ninh Giang; Phường Ninh Hà
Xã Hòa Trí|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Thượng; Xã Ninh Trung; Xã Ninh Thân
Xã Khánh Sơn|Huyện Khánh Sơn, Khánh Hòa: Thị trấn Tô Hạp; Xã Sơn Hiệp; Xã Sơn Bình
Xã Khánh Vĩnh|Huyện Khánh Vĩnh, Khánh Hòa: Thị trấn Khánh Vĩnh; Xã Sông Cầu; Xã Khánh Phú
Xã Lâm Sơn|Huyện Ninh Sơn, Ninh Thuận: Xã Lâm Sơn; Xã Lương Sơn
Xã Mỹ Sơn|Huyện Bác Ái, Ninh Thuận: Xã Phước Trung|Huyện Ninh Sơn, Ninh Thuận: Xã Mỹ Sơn
Xã Nam Cam Ranh|Thành phố Cam Ranh, Khánh Hòa: Xã Cam Thịnh Tây; Xã Cam Thịnh Đông; Xã Cam Lập; Xã Cam Bình
Xã Nam Khánh Vĩnh|Huyện Khánh Vĩnh, Khánh Hòa: Xã Cầu Bà; Xã Liên Sang; Xã Khánh Thành; Xã Sơn Thái
Phường Nam Nha Trang|Thành phố Nha Trang, Khánh Hòa: Phường Phước Hải; Phường Phước Long; Phường Vĩnh Trường; Xã Vĩnh Thái; Xã Phước Đồng
Xã Nam Ninh Hòa|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Tân; Xã Ninh Hưng; Xã Ninh Lộc; Xã Ninh Ích
Phường Nha Trang|Thành phố Nha Trang, Khánh Hòa: Phường Vạn Thạnh; Phường Lộc Thọ; Phường Tân Tiến; Phường Phước Hòa; Phường Vĩnh Nguyên
Phường Ninh Chử|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Văn Hải|Huyện Ninh Hải, Ninh Thuận: Thị trấn Khánh Hải
Phường Ninh Hòa|Thị xã Ninh Hòa, Khánh Hòa: Phường Ninh Hiệp; Xã Ninh Đông; Phường Ninh Đa; Xã Ninh Phụng
Xã Ninh Hải|Huyện Ninh Hải, Ninh Thuận: Xã Phương Hải; Xã Tri Hải|Huyện Thuận Bắc, Ninh Thuận: Xã Bắc Sơn
Xã Ninh Phước|Huyện Ninh Phước, Ninh Thuận: Thị trấn Phước Dân; Xã Phước Thuận; Xã Phước Hải
Xã Ninh Sơn|Huyện Ninh Sơn, Ninh Thuận: Thị trấn Tân Sơn; Xã Quảng Sơn
Phường Phan Rang|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Phủ Hà; Phường Kinh Dinh; Phường Đạo Long; Phường Đài Sơn
Xã Phước Dinh|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Đông Hải*|Huyện Ninh Phước, Ninh Thuận: Xã An Hải|Huyện Thuận Nam, Ninh Thuận: Xã Phước Dinh
Xã Phước Hà|Huyện Thuận Nam, Ninh Thuận: Xã Phước Hà; Xã Nhị Hà
Xã Phước Hậu|Huyện Ninh Phước, Ninh Thuận: Xã Phước Sơn; Xã Phước Hậu; Xã Phước Vinh
Xã Phước Hữu|Huyện Ninh Phước, Ninh Thuận: Xã Phước Thái; Xã Phước Hữu
Xã Suối Dầu|Huyện Cam Lâm, Khánh Hòa: Xã Cam Tân*; Xã Cam Hòa*; Xã Suối Cát; Xã Suối Tân*
Xã Suối Hiệp|Huyện Diên Khánh, Khánh Hòa: Xã Bình Lộc; Xã Suối Hiệp; Xã Suối Tiên
Xã Thuận Bắc|Huyện Thuận Bắc, Ninh Thuận: Xã Phước Kháng; Xã Lợi Hải; Xã Bắc Phong
Xã Thuận Nam|Huyện Thuận Nam, Ninh Thuận: Xã Phước Nam; Xã Phước Ninh; Xã Phước Minh
Xã Trung Khánh Vĩnh|Huyện Khánh Vĩnh, Khánh Hòa: Xã Khánh Hiệp; Xã Khánh Trung
Đặc khu Trường Sa|Huyện Trường Sa, Khánh Hòa: Thị trấn Trường Sa; Xã Song Tử Tây; Xã Sinh Tồn
Xã Tu Bông|Huyện Vạn Ninh, Khánh Hòa: Xã Vạn Phước; Xã Vạn Long; Xã Vạn Khánh
Xã Tân Định|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Xuân; Xã Ninh Bình; Xã Ninh Quang
Xã Tây Khánh Sơn|Huyện Khánh Sơn, Khánh Hòa: Xã Thành Sơn; Xã Sơn Lâm
Xã Tây Khánh Vĩnh|Huyện Khánh Vĩnh, Khánh Hòa: Xã Khánh Thượng; Xã Khánh Nam; Xã Giang Ly
Phường Tây Nha Trang|Thành phố Nha Trang, Khánh Hòa: Phường Ngọc Hiệp; Phường Phương Sài; Xã Vĩnh Ngọc; Xã Vĩnh Thạnh; Xã Vĩnh Trung; Xã Vĩnh Hiệp
Xã Tây Ninh Hòa|Thị xã Ninh Hòa, Khánh Hòa: Xã Ninh Tây; Xã Ninh Sim
Xã Vĩnh Hải|Huyện Ninh Hải, Ninh Thuận: Xã Vĩnh Hải; Xã Nhơn Hải; Xã Thanh Hải
Xã Vạn Hưng|Huyện Vạn Ninh, Khánh Hòa: Xã Xuân Sơn; Xã Vạn Hưng
Xã Vạn Ninh|Huyện Vạn Ninh, Khánh Hòa: Thị trấn Vạn Giã; Xã Vạn Phú; Xã Vạn Lương
Xã Vạn Thắng|Huyện Vạn Ninh, Khánh Hòa: Xã Vạn Bình; Xã Vạn Thắng
Xã Xuân Hải|Huyện Ninh Hải, Ninh Thuận: Xã Tân Hải; Xã Xuân Hải; Xã Hộ Hải
Phường Đô Vinh|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Đô Vinh|Huyện Ninh Sơn, Ninh Thuận: Xã Nhơn Sơn
Phường Đông Hải|Thành phố Phan Rang - Tháp Chàm, Ninh Thuận: Phường Đông Hải*; Phường Mỹ Đông; Phường Mỹ Bình; Phường Mỹ Hải
Xã Đông Khánh Sơn|Huyện Khánh Sơn, Khánh Hòa: Xã Sơn Trung; Xã Ba Cụm Bắc; Xã Ba Cụm Nam
Phường Đông Ninh Hòa|Thị xã Ninh Hòa, Khánh Hòa: Phường Ninh Hải; Phường Ninh Diêm; Phường Ninh Thủy; Xã Ninh Phước
Xã Đại Lãnh|Huyện Vạn Ninh, Khánh Hòa: Xã Đại Lãnh; Xã Vạn Thọ; Xã Vạn Thạnh
''',
    'Lai Châu': '''
Xã Bum Nưa|Huyện Mường Tè, Lai Châu: Xã Pa Vệ Sủ; Xã Bum Nưa
Xã Bum Tở|Huyện Mường Tè, Lai Châu: Thị trấn Mường Tè; Xã Bum Tở; Xã Kan Hồ
Xã Bình Lư|Huyện Tam Đường, Lai Châu: Thị trấn Tam Đường; Xã Bình Lư; Xã Sơn Bình
Xã Bản Bo|Huyện Tam Đường, Lai Châu: Xã Bản Bo; Xã Nà Tăm
Xã Dào San|Huyện Phong Thổ, Lai Châu: Xã Tung Qua Lìn; Xã Mù Sang; Xã Dào San
Xã Hua Bum|Huyện Mường Tè, Lai Châu: Xã Vàng San|Huyện Nậm Nhùn, Lai Châu: Xã Hua Bum
Xã Hồng Thu|Huyện Sìn Hồ, Lai Châu: Xã Phìn Hồ; Xã Hồng Thu; Xã Ma Quai
Xã Khoen On|Huyện Than Uyên, Lai Châu: Xã Ta Gia; Xã Khoen On
Xã Khun Há|Huyện Tam Đường, Lai Châu: Xã Bản Hon; Xã Khun Há
Xã Khổng Lào|Huyện Phong Thổ, Lai Châu: Xã Bản Lang; Xã Hoang Thèn; Xã Khổng Lào
Xã Lê Lợi|Huyện Sìn Hồ, Lai Châu: Xã Chăn Nưa|Huyện Nậm Nhùn, Lai Châu: Xã Lê Lợi; Xã Pú Đao; Xã Nậm Pì
Xã Mù Cả|Huyện Mường Tè, Lai Châu: Xã Mù Cả
Xã Mường Khoa|Huyện Tân Uyên, Lai Châu: Xã Mường Khoa; Xã Phúc Khoa
Xã Mường Kim|Huyện Than Uyên, Lai Châu: Xã Pha Mu; Xã Tà Hừa; Xã Mường Kim; Xã Tà Mung
Xã Mường Mô|Huyện Nậm Nhùn, Lai Châu: Xã Mường Mô; Xã Nậm Chà
Xã Mường Than|Huyện Than Uyên, Lai Châu: Xã Phúc Than; Xã Mường Mít
Xã Mường Tè|Huyện Mường Tè, Lai Châu: Xã Mường Tè; Xã Nậm Khao
Xã Nậm Cuổi|Huyện Sìn Hồ, Lai Châu: Xã Nậm Cuổi; Xã Nậm Hăn
Xã Nậm Hàng|Huyện Nậm Nhùn, Lai Châu: Thị trấn Nậm Nhùn; Xã Nậm Manh; Xã Nậm Hàng
Xã Nậm Mạ|Huyện Sìn Hồ, Lai Châu: Xã Nậm Mạ; Xã Căn Co
Xã Nậm Sỏ|Huyện Tân Uyên, Lai Châu: Xã Nậm Sỏ; Xã Tà Mít
Xã Nậm Tăm|Huyện Sìn Hồ, Lai Châu: Xã Lùng Thàng; Xã Nậm Tăm; Xã Nậm Cha
Xã Pa Tần|Huyện Sìn Hồ, Lai Châu: Xã Pa Tần|Huyện Nậm Nhùn, Lai Châu: Xã Nậm Ban; Xã Trung Chải
Xã Pa Ủ|Huyện Mường Tè, Lai Châu: Xã Tá Bạ; Xã Pa ủ
Xã Phong Thổ|Huyện Phong Thổ, Lai Châu: Xã Huổi Luông; Thị trấn Phong Thổ; Xã Ma Li Pho; Xã Mường So
Xã Pu Sam Cáp|Huyện Sìn Hồ, Lai Châu: Xã Pu Sam Cáp; Xã Pa Khóa; Xã Noong Hẻo
Xã Pắc Ta|Huyện Tân Uyên, Lai Châu: Xã Hố Mít; Xã Pắc Ta
Xã Sin Suối Hồ|Huyện Tam Đường, Lai Châu: Xã Thèn Sin|Huyện Phong Thổ, Lai Châu: Xã Nậm Xe; Xã Sin Suối Hồ
Xã Sì Lở Lầu|Huyện Phong Thổ, Lai Châu: Xã Sì Lở Lầu; Xã Mồ Sì San; Xã Pa Vây Sử; Xã Vàng Ma Chải
Xã Sìn Hồ|Huyện Sìn Hồ, Lai Châu: Thị trấn Sìn Hồ; Xã Phăng Sô Lin; Xã Tả Phìn; Xã Sà Dề Phìn
Xã Than Uyên|Huyện Than Uyên, Lai Châu: Thị trấn Than Uyên; Xã Mường Than; Xã Mường Cang; Xã Hua Nà
Xã Thu Lũm|Huyện Mường Tè, Lai Châu: Xã Thu Lũm; Xã Ka Lăng
Xã Tà Tổng|Huyện Mường Tè, Lai Châu: Xã Tà Tổng
Phường Tân Phong|Thành phố Lai Châu, Lai Châu: Phường Tân Phong; Phường Đông Phong; Xã San Thàng|Huyện Tam Đường, Lai Châu: Xã Nùng Nàng; Xã Bản Giang
Xã Tân Uyên|Huyện Tân Uyên, Lai Châu: Thị trấn Tân Uyên; Xã Thân Thuộc; Xã Trung Đồng; Xã Nậm Cần
Xã Tả Lèng|Huyện Tam Đường, Lai Châu: Xã Tả Lèng; Xã Giang Ma; Xã Hồ Thầu
Xã Tủa Sín Chải|Huyện Sìn Hồ, Lai Châu: Xã Tả Ngảo; Xã Làng Mô; Xã Tủa Sín Chải
Phường Đoàn Kết|Thành phố Lai Châu, Lai Châu: Phường Quyết Thắng; Phường Quyết Tiến; Phường Đoàn Kết; Xã Sùng Phài|Huyện Phong Thổ, Lai Châu: Xã Lản Nhì Thàng
''',
    'Lào Cai': '''
Xã A Mú Sung|Huyện Bát Xát, Lào Cai: Xã A Mú Sung; Xã Nậm Chạc
Xã Bát Xát|Huyện Bát Xát, Lào Cai: Thị trấn Bát Xát; Xã Bản Vược; Xã Bản Qua; Xã Quang Kim; Xã Phìn Ngan
Xã Bản Hồ|Thị xã Sa Pa, Lào Cai: Xã Thanh Bình; Xã Bản Hồ
Xã Bản Liền|Huyện Bắc Hà, Lào Cai: Xã Bản Liền; Xã Nậm Khánh
Xã Bản Lầu|Huyện Mường Khương, Lào Cai: Xã Lùng Vai; Xã Bản Lầu; Xã Bản Sen
Xã Bản Xèo|Huyện Bát Xát, Lào Cai: Xã Mường Vi; Xã Bản Xèo; Xã Pa Cheo
Xã Bảo Hà|Huyện Bảo Yên, Lào Cai: Xã Kim Sơn; Xã Cam Cọn; Xã Bảo Hà|Huyện Văn Bàn, Lào Cai: Xã Tân Thượng; Xã Tân An
Xã Bảo Nhai|Huyện Bắc Hà, Lào Cai: Xã Cốc Ly; Xã Nậm Đét; Xã Bảo Nhai
Xã Bảo Thắng|Huyện Bảo Thắng, Lào Cai: Thị trấn Phố Lu; Xã Thái Niên; Xã Sơn Hải; Xã Sơn Hà
Xã Bảo Yên|Huyện Bảo Yên, Lào Cai: Thị trấn Phố Ràng; Xã Xuân Thượng; Xã Yên Sơn; Xã Lương Sơn
Xã Bảo Ái|Huyện Yên Bình, Yên Bái: Xã Tân Nguyên; Xã Bảo Ái; Xã Mông Sơn; Xã Cảm Ân
Xã Bắc Hà|Huyện Bắc Hà, Lào Cai: Thị trấn Bắc Hà; Xã Thải Giàng Phố; Xã Hoàng Thu Phố; Xã Bản Phố; Xã Na Hối; Xã Nậm Mòn
Phường Cam Đường|Thành phố Lào Cai, Lào Cai: Phường Bắc Lệnh; Phường Pom Hán; Phường Xuân Tăng; Phường Bình Minh; Phường Bắc Cường; Phường Nam Cường; Xã Cam Đường
Xã Cao Sơn|Huyện Mường Khương, Lào Cai: Xã Lùng Khấu Nhin; Xã Cao Sơn; Xã La Pan Tẩn; Xã Tả Thàng
Xã Chiềng Ken|Huyện Văn Bàn, Lào Cai: Xã Chiềng Ken; Xã Nậm Tha
Xã Châu Quế|Huyện Văn Yên, Yên Bái: Xã Châu Quế Thượng; Xã Châu Quế Hạ
Xã Chấn Thịnh|Huyện Văn Chấn, Yên Bái: Xã Đại Lịch; Xã Tân Thịnh; Xã Chấn Thịnh
Xã Chế Tạo|Huyện Mù Căng Chải, Yên Bái: Xã Chế Tạo
Xã Cát Thịnh|Huyện Văn Chấn, Yên Bái: Xã Cát Thịnh
Xã Cảm Nhân|Huyện Yên Bình, Yên Bái: Xã Xuân Long; Xã Cảm Nhân; Xã Ngọc Chấn
Phường Cầu Thia|Thị xã Nghĩa Lộ, Yên Bái: Phường Cầu Thia; Xã Thanh Lương; Xã Hạnh Sơn; Xã Phúc Sơn; Xã Thạch Lương
Xã Cốc Lầu|Huyện Bắc Hà, Lào Cai: Xã Nậm Lúc; Xã Cốc Lầu; Xã Bản Cái
Xã Cốc San|Thành phố Lào Cai, Lào Cai: Xã Đồng Tuyển; Xã Cốc San|Huyện Bát Xát, Lào Cai: Xã Tòng Sành
Xã Dương Quỳ|Huyện Văn Bàn, Lào Cai: Xã Dương Quỳ; Xã Thẩm Dương
Xã Dền Sáng|Huyện Bát Xát, Lào Cai: Xã Dền Sáng; Xã Sàng Ma Sáo; Xã Dền Thàng
Xã Gia Hội|Huyện Văn Chấn, Yên Bái: Xã Nậm Búng; Xã Gia Hội; Xã Nậm Lành
Xã Gia Phú|Thành phố Lào Cai, Lào Cai: Xã Thống Nhất|Huyện Bảo Thắng, Lào Cai: Xã Gia Phú; Xã Xuân Giao
Xã Hưng Khánh|Huyện Trấn Yên, Yên Bái: Xã Hồng Ca; Xã Hưng Khánh
Xã Hạnh Phúc|Huyện Trạm Tấu, Yên Bái: Thị trấn Trạm Tấu; Xã Xà Hồ; Xã Bản Công; Xã Hát Lừu
Xã Hợp Thành|Thành phố Lào Cai, Lào Cai: Xã Tả Phời; Xã Hợp Thành
Xã Khao Mang|Huyện Mù Căng Chải, Yên Bái: Xã Hồ Bốn; Xã Khao Mang
Xã Khánh Hòa|Huyện Lục Yên, Yên Bái: Xã An Lạc; Xã Tô Mậu; Xã Khánh Hòa; Xã Động Quan
Xã Khánh Yên|Huyện Văn Bàn, Lào Cai: Xã Khánh Yên Trung; Xã Khánh Yên Hạ; Xã Liêm Phú
Xã Lao Chải|Huyện Mù Căng Chải, Yên Bái: Xã Lao Chải
Xã Liên Sơn|Thị xã Nghĩa Lộ, Yên Bái: Xã Nghĩa Phúc; Xã Sơn A|Huyện Văn Chấn, Yên Bái: Thị trấn Nông trường Liên Sơn
Phường Lào Cai|Thành phố Lào Cai, Lào Cai: Phường Duyên Hải; Phường Lào Cai; Phường Cốc Lếu; Phường Kim Tân; Xã Vạn Hòa|Huyện Bảo Thắng, Lào Cai: Xã Bản Phiệt
Xã Lâm Giang|Huyện Văn Yên, Yên Bái: Xã Lang Thíp; Xã Lâm Giang
Xã Lâm Thượng|Huyện Lục Yên, Yên Bái: Xã Tân Phượng; Xã Lâm Thượng; Xã Khánh Thiện; Xã Mai Sơn
Xã Lùng Phình|Huyện Si Ma Cai, Lào Cai: Xã Lùng Thẩn|Huyện Bắc Hà, Lào Cai: Xã Lùng Phình; Xã Tả Van Chư
Xã Lương Thịnh|Huyện Trấn Yên, Yên Bái: Xã Lương Thịnh; Xã Hưng Thịnh
Xã Lục Yên|Huyện Lục Yên, Yên Bái: Thị trấn Yên Thế; Xã Minh Xuân; Xã Yên Thắng; Xã Liễu Đô
Xã Minh Lương|Huyện Văn Bàn, Lào Cai: Xã Minh Lương; Xã Nậm Xây
Xã Mù Cang Chải|Huyện Mù Căng Chải, Yên Bái: Thị trấn Mù Cang Chải; Xã Mồ Dề; Xã Chế Cu Nha; Xã Kim Nọi
Xã Mường Bo|Thị xã Sa Pa, Lào Cai: Xã Mường Bo; Xã Liên Minh
Xã Mường Hum|Huyện Bát Xát, Lào Cai: Xã Mường Hum; Xã Trung Lèng Hồ; Xã Nậm Pung
Xã Mường Khương|Huyện Mường Khương, Lào Cai: Xã Tung Chung Phố; Thị trấn Mường Khương; Xã Nậm Chảy; Xã Nấm Lư; Xã Thanh Bình
Xã Mường Lai|Huyện Lục Yên, Yên Bái: Xã Mường Lai; Xã Vĩnh Lạc; Xã Minh Tiến; Xã An Phú
Xã Mậu A|Huyện Văn Yên, Yên Bái: Thị trấn Mậu A; Xã Mậu Đông; Xã Ngòi A; Xã An Thịnh; Xã Yên Thái
Xã Mỏ Vàng|Huyện Văn Yên, Yên Bái: Xã Mỏ Vàng|Huyện Văn Chấn, Yên Bái: Xã An Lương
Phường Nam Cường|Thành phố Yên Bái, Yên Bái: Xã Minh Bảo; Phường Nam Cường; Xã Tuy Lộc|Huyện Trấn Yên, Yên Bái: Xã Cường Thịnh
Phường Nghĩa Lộ|Thị xã Nghĩa Lộ, Yên Bái: Phường Pú Trạng; Phường Tân An; Xã Nghĩa An|Huyện Văn Chấn, Yên Bái: Xã Nghĩa Sơn
Xã Nghĩa Tâm|Huyện Văn Chấn, Yên Bái: Xã Bình Thuận; Xã Minh An; Xã Nghĩa Tâm
Xã Nghĩa Đô|Huyện Bảo Yên, Lào Cai: Xã Tân Tiến; Xã Nghĩa Đô; Xã Vĩnh Yên
Xã Ngũ Chỉ Sơn|Thị xã Sa Pa, Lào Cai: Xã Ngũ Chỉ Sơn
Xã Nậm Chày|Huyện Văn Bàn, Lào Cai: Xã Nậm Chày; Xã Dần Thàng
Xã Nậm Có|Huyện Mù Căng Chải, Yên Bái: Xã Nậm Có
Xã Nậm Xé|Huyện Văn Bàn, Lào Cai: Xã Nậm Xé
Xã Pha Long|Huyện Mường Khương, Lào Cai: Xã Pha Long; Xã Tả Ngài Chồ; Xã Dìn Chin; Xã Tả Gia Khâu
Xã Phong Dụ Hạ|Huyện Văn Yên, Yên Bái: Xã Phong Dụ Hạ; Xã Xuân Tầm
Xã Phong Dụ Thượng|Huyện Văn Yên, Yên Bái: Xã Phong Dụ Thượng
Xã Phong Hải|Huyện Bảo Thắng, Lào Cai: Thị trấn Nông trường Phong Hải; Xã Bản Cầm
Xã Phình Hồ|Huyện Trạm Tấu, Yên Bái: Xã Phình Hồ; Xã Làng Nhì; Xã Bản Mù
Xã Phúc Khánh|Huyện Bảo Yên, Lào Cai: Xã Việt Tiến; Xã Phúc Khánh
Xã Phúc Lợi|Huyện Lục Yên, Yên Bái: Xã Trúc Lâu; Xã Phúc Lợi; Xã Trung Tâm
Xã Púng Luông|Huyện Mù Căng Chải, Yên Bái: Xã La Pán Tẩn; Xã Dế Xu Phình; Xã Púng Luông; Xã Nậm Khắt
Xã Quy Mông|Huyện Trấn Yên, Yên Bái: Xã Quy Mông; Xã Kiên Thành; Xã Y Can
Phường Sa Pa|Thị xã Sa Pa, Lào Cai: Phường Sa Pa; Phường Sa Pả; Phường Ô Quý Hồ; Phường Phan Si Păng; Phường Hàm Rồng; Phường Cầu Mây
Xã Si Ma Cai|Huyện Si Ma Cai, Lào Cai: Xã Nàn Sán; Thị trấn Si Ma Cai; Xã Sán Chải; Xã Cán Cấu; Xã Quan Hồ Thẩn
Xã Sín Chéng|Huyện Si Ma Cai, Lào Cai: Xã Thào Chư Phìn; Xã Bản Mế; Xã Sín Chéng; Xã Nàn Sín
Xã Sơn Lương|Huyện Văn Chấn, Yên Bái: Xã Sùng Đô; Xã Nậm Mười; Xã Sơn Lương; Xã Suối Quyền
Xã Thác Bà|Huyện Yên Bình, Yên Bái: Thị trấn Thác Bà; Xã Bạch Hà; Xã Vũ Linh; Xã Vĩnh Kiên; Xã Hán Đà; Xã Đại Minh
Xã Thượng Bằng La|Huyện Văn Chấn, Yên Bái: Thị trấn Nông trường Trần Phú; Xã Thượng Bằng La
Xã Thượng Hà|Huyện Bảo Yên, Lào Cai: Xã Điện Quan; Xã Thượng Hà; Xã Minh Tân
Phường Trung Tâm|Thị xã Nghĩa Lộ, Yên Bái: Phường Trung Tâm; Xã Nghĩa Lợi; Xã Nghĩa Lộ; Xã Phù Nham
Xã Trạm Tấu|Huyện Trạm Tấu, Yên Bái: Xã Túc Đán; Xã Pá Lau; Xã Trạm Tấu; Xã Pá Hu
Xã Trấn Yên|Huyện Trấn Yên, Yên Bái: Thị trấn Cổ Phúc; Xã Tân Đồng; Xã Báo Đáp; Xã Thành Thịnh; Xã Hòa Cuông; Xã Minh Quán
Xã Trịnh Tường|Huyện Bát Xát, Lào Cai: Xã Trịnh Tường; Xã Cốc Mỳ
Xã Tà Xi Láng|Huyện Trạm Tấu, Yên Bái: Xã Tà Si Láng
Xã Tân Hợp|Huyện Văn Yên, Yên Bái: Xã Tân Hợp; Xã Đại Sơn; Xã Nà Hẩu
Xã Tân Lĩnh|Huyện Lục Yên, Yên Bái: Xã Minh Chuẩn; Xã Khai Trung; Xã Tân Lĩnh; Xã Tân Lập; Xã Phan Thanh
Xã Tú Lệ|Huyện Mù Căng Chải, Yên Bái: Xã Cao Phạ|Huyện Văn Chấn, Yên Bái: Xã Tú Lệ
Xã Tả Củ Tỷ|Huyện Bắc Hà, Lào Cai: Xã Lùng Cải; Xã Tả Củ Tỷ
Xã Tả Phìn|Thị xã Sa Pa, Lào Cai: Xã Trung Chải; Xã Tả Phìn
Xã Tả Van|Thị xã Sa Pa, Lào Cai: Xã Hoàng Liên; Xã Mường Hoa; Xã Tả Van
Xã Tằng Loỏng|Huyện Bảo Thắng, Lào Cai: Thị trấn Tằng Loỏng; Xã Phú Nhuận
Xã Việt Hồng|Huyện Trấn Yên, Yên Bái: Xã Việt Cường; Xã Việt Hồng; Xã Vân Hội
Xã Võ Lao|Huyện Văn Bàn, Lào Cai: Xã Võ Lao; Xã Nậm Mả; Xã Nậm Dạng
Xã Văn Bàn|Huyện Văn Bàn, Lào Cai: Thị trấn Khánh Yên; Xã Sơn Thủy; Xã Khánh Yên Thượng; Xã Làng Giàng; Xã Hòa Mạc
Xã Văn Chấn|Huyện Văn Chấn, Yên Bái: Xã Suối Giàng; Xã Suối Bu; Thị trấn Sơn Thịnh; Xã Đồng Khê
Phường Văn Phú|Thành phố Yên Bái, Yên Bái: Phường Yên Thịnh; Xã Tân Thịnh; Xã Văn Phú|Huyện Yên Bình, Yên Bái: Xã Phú Thịnh
Xã Xuân Hòa|Huyện Bảo Yên, Lào Cai: Xã Xuân Hòa; Xã Tân Dương
Xã Xuân Quang|Huyện Bảo Thắng, Lào Cai: Xã Phong Niên; Xã Xuân Quang; Xã Trì Quang
Xã Xuân Ái|Huyện Văn Yên, Yên Bái: Xã Yên Hợp; Xã Đại Phác; Xã Yên Phú; Xã Xuân Ái; Xã Viễn Sơn
Xã Y Tý|Huyện Bát Xát, Lào Cai: Xã A Lù; Xã Y Tý
Phường Yên Bái|Thành phố Yên Bái, Yên Bái: Phường Yên Ninh; Phường Minh Tân; Phường Nguyễn Thái Học; Phường Đồng Tâm; Phường Hồng Hà
Xã Yên Bình|Huyện Yên Bình, Yên Bái: Thị trấn Yên Bình; Xã Tân Hương; Xã Đại Đồng; Xã Thịnh Hưng
Xã Yên Thành|Huyện Yên Bình, Yên Bái: Xã Phúc Ninh; Xã Mỹ Gia; Xã Xuân Lai; Xã Yên Thành; Xã Phúc An
Phường Âu Lâu|Thành phố Yên Bái, Yên Bái: Xã Âu Lâu; Xã Giới Phiên; Phường Hợp Minh|Huyện Trấn Yên, Yên Bái: Xã Minh Quân
Xã Đông Cuông|Huyện Văn Yên, Yên Bái: Xã An Bình; Xã Quang Minh; Xã Đông An; Xã Đông Cuông
''',
    'Lâm Đồng': '''
Phường 1 Bảo Lộc|Thành phố Bảo Lộc, Lâm Đồng: Phường Lộc Phát; Phường 1; Xã Lộc Thanh
Phường 2 Bảo Lộc|Thành phố Bảo Lộc, Lâm Đồng: Phường 2; Xã Đamb'ri|Huyện Bảo Lâm, Lâm Đồng: Xã Lộc Tân
Phường 3 Bảo Lộc|Thành phố Bảo Lộc, Lâm Đồng: Phường Lộc Tiến; Xã Lộc Châu; Xã Đại Lào
Phường B'Lao|Thành phố Bảo Lộc, Lâm Đồng: Phường B'lao; Phường Lộc Sơn; Xã Lộc Nga
Phường Bình Thuận|Thành phố Phan Thiết, Bình Thuận: Phường Phú Tài; Xã Phong Nẫm|Huyện Hàm Thuận Bắc, Bình Thuận: Xã Hàm Hiệp
Xã Bảo Lâm 1|Huyện Bảo Lâm, Lâm Đồng: Thị trấn Lộc Thắng; Xã Lộc Ngãi; Xã Lộc Quảng
Xã Bảo Lâm 2|Huyện Bảo Lâm, Lâm Đồng: Xã Lộc Đức; Xã Lộc An; Xã Tân Lạc
Xã Bảo Lâm 3|Huyện Bảo Lâm, Lâm Đồng: Xã Lộc Thành; Xã Lộc Nam
Xã Bảo Lâm 4|Huyện Bảo Lâm, Lâm Đồng: Xã Lộc Lâm; Xã Lộc Phú; Xã B'Lá
Xã Bảo Lâm 5|Huyện Bảo Lâm, Lâm Đồng: Xã Lộc Bảo; Xã Lộc Bắc
Xã Bảo Thuận|Huyện Di Linh, Lâm Đồng: Xã Tân Nghĩa; Xã Đinh Lạc; Xã Bảo Thuận
Xã Bắc Bình|Huyện Bắc Bình, Bình Thuận: Thị trấn Chợ Lầu; Xã Phan Hòa; Xã Phan Hiệp; Xã Phan Rí Thành
Phường Bắc Gia Nghĩa|Thành phố Gia Nghĩa, Đắk Nông: Phường Nghĩa Đức; Phường Nghĩa Thành; Phường Quảng Thành|Huyện Đăk Glong, Đắk Nông: Xã Đắk Ha
Xã Bắc Ruộng|Huyện Tánh Linh, Bình Thuận: Xã Bắc Ruộng; Xã Măng Tố
Phường Cam Ly - Đà Lạt|Thành phố Đà Lạt, Lâm Đồng: Phường 6; Phường 5; Xã Tà Nung
Xã Cát Tiên|Huyện Đạ Huoai, Lâm Đồng: Thị trấn Cát Tiên; Xã Nam Ninh; Xã Quảng Ngãi
Xã Cát Tiên 2|Huyện Đạ Huoai, Lâm Đồng: Xã Phước Cát 2; Thị trấn Phước Cát; Xã Đức Phổ
Xã Cát Tiên 3|Huyện Đạ Huoai, Lâm Đồng: Xã Tiên Hoàng; Xã Gia Viễn; Xã Đồng Nai Thượng
Xã Cư Jút|Huyện Cư Jút, Đắk Nông: Thị trấn Ea T'Ling; Xã Tâm Thắng; Xã Cư Knia; Xã Trúc Sơn
Xã D'Ran|Huyện Đơn Dương, Lâm Đồng: Thị trấn D'Ran; Xã Lạc Xuân
Xã Di Linh|Huyện Di Linh, Lâm Đồng: Thị trấn Di Linh; Xã Tân Châu; Xã Liên Đầm; Xã Gung Ré
Xã Gia Hiệp|Huyện Di Linh, Lâm Đồng: Xã Gia Hiệp; Xã Tam Bố
Xã Hiệp Thạnh|Huyện Đức Trọng, Lâm Đồng: Xã Hiệp An; Xã Liên Hiệp; Xã Hiệp Thạnh
Xã Hoài Đức|Huyện Đức Linh, Bình Thuận: Thị trấn Đức Tài; Xã Đức Hạnh; Xã Đức Tín
Xã Hàm Kiệm|Huyện Hàm Thuận Nam, Bình Thuận: Xã Mương Mán; Xã Hàm Kiệm; Xã Hàm Cường
Xã Hàm Liêm|Huyện Hàm Thuận Bắc, Bình Thuận: Xã Hàm Liêm; Xã Hàm Chính
Xã Hàm Thuận|Huyện Hàm Thuận Bắc, Bình Thuận: Thị trấn Ma Lâm; Xã Thuận Minh; Xã Hàm Đức
Xã Hàm Thuận Bắc|Huyện Hàm Thuận Bắc, Bình Thuận: Xã Thuận Hòa; Xã Hàm Phú; Xã Hàm Trí
Xã Hàm Thuận Nam|Huyện Hàm Thuận Nam, Bình Thuận: Thị trấn Thuận Nam; Xã Hàm Minh
Xã Hàm Thạnh|Huyện Hàm Thuận Nam, Bình Thuận: Xã Mỹ Thạnh; Xã Hàm Cần; Xã Hàm Thạnh
Phường Hàm Thắng|Thành phố Phan Thiết, Bình Thuận: Phường Xuân An|Huyện Hàm Thuận Bắc, Bình Thuận: Thị trấn Phú Long; Xã Hàm Thắng
Xã Hàm Tân|Huyện Hàm Tân, Bình Thuận: Thị trấn Tân Nghĩa; Xã Tân Hà; Xã Tân Xuân
Xã Hòa Bắc|Huyện Di Linh, Lâm Đồng: Xã Hòa Nam; Xã Hòa Bắc
Xã Hòa Ninh|Huyện Di Linh, Lâm Đồng: Xã Đinh Trang Hòa; Xã Hòa Ninh; Xã Hòa Trung
Xã Hòa Thắng|Huyện Bắc Bình, Bình Thuận: Xã Hòa Thắng*; Xã Hồng Phong
Xã Hải Ninh|Huyện Bắc Bình, Bình Thuận: Xã Bình An; Xã Phan Điền; Xã Hải Ninh
Xã Hồng Sơn|Huyện Hàm Thuận Bắc, Bình Thuận: Xã Hồng Liêm; Xã Hồng Sơn
Xã Hồng Thái|Huyện Bắc Bình, Bình Thuận: Xã Phan Thanh; Xã Hồng Thái; Xã Hòa Thắng*
Xã Ka Đô|Huyện Đơn Dương, Lâm Đồng: Xã Lạc Lâm; Xã Ka Đô
Xã Kiến Đức|Huyện Đắk R'Lấp, Đắk Nông: Thị trấn Kiến Đức; Xã Kiến Thành; Xã Nghĩa Thắng; Xã Đạo Nghĩa
Xã Krông Nô|Huyện Krông Nô, Đắk Nông: Thị trấn Đắk Mâm; Xã Tân Thành; Xã Đắk Drô
Xã La Dạ|Huyện Hàm Thuận Bắc, Bình Thuận: Xã La Dạ; Xã Đa Mi
Phường La Gi|Thị xã La Gi, Bình Thuận: Phường Tân Thiện; Phường Tân An; Phường Bình Tân; Xã Tân Bình
Phường Lang Biang - Đà Lạt|Thành phố Đà Lạt, Lâm Đồng: Phường 7|Huyện Lạc Dương, Lâm Đồng: Thị trấn Lạc Dương; Xã Lát
Xã Liên Hương|Huyện Tuy Phong, Bình Thuận: Thị trấn Liên Hương; Xã Phú Lạc; Xã Phước Thể; Xã Bình Thạnh
Phường Lâm Viên - Đà Lạt|Thành phố Đà Lạt, Lâm Đồng: Phường 8; Phường 12; Phường 9
Xã Lương Sơn|Huyện Bắc Bình, Bình Thuận: Xã Sông Bình; Thị trấn Lương Sơn
Xã Lạc Dương|Huyện Lạc Dương, Lâm Đồng: Xã Đạ Chais; Xã Đạ Nhim; Xã Đạ Sar
Phường Mũi Né|Thành phố Phan Thiết, Bình Thuận: Phường Mũi Né; Phường Hàm Tiến; Xã Thiện Nghiệp
Xã Nam Ban Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Thị trấn Nam Ban; Xã Mê Linh; Xã Đông Thanh; Xã Gia Lâm
Xã Nam Dong|Huyện Cư Jút, Đắk Nông: Xã Nam Dong; Xã Đắk D'rông
Phường Nam Gia Nghĩa|Thành phố Gia Nghĩa, Đắk Nông: Phường Nghĩa Phú; Phường Nghĩa Tân; Xã Đắk R'Moan
Xã Nam Hà Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Xã Phi Tô; Xã Nam Hà
Xã Nam Thành|Huyện Đức Linh, Bình Thuận: Xã Đa Kai; Xã Sùng Nhơn; Xã Mê Pu
Xã Nam Đà|Huyện Krông Nô, Đắk Nông: Xã Đắk Sôr; Xã Buôn Choáh; Xã Nam Đà
Xã Nghị Đức|Huyện Tánh Linh, Bình Thuận: Xã Nghị Đức; Xã Đức Phú
Xã Nhân Cơ|Huyện Đắk R'Lấp, Đắk Nông: Xã Đắk Wer; Xã Nhân Cơ; Xã Nhân Đạo
Xã Ninh Gia|Huyện Đức Trọng, Lâm Đồng: Xã Ninh Gia
Xã Nâm Nung|Huyện Krông Nô, Đắk Nông: Xã Nâm Nung; Xã Nâm N'Đir
Xã Phan Rí Cửa|Huyện Tuy Phong, Bình Thuận: Thị trấn Phan Rí Cửa; Xã Phong Phú*; Xã Hòa Minh; Xã Chí Công
Xã Phan Sơn|Huyện Bắc Bình, Bình Thuận: Xã Phan Sơn; Xã Phan Lâm
Phường Phan Thiết|Thành phố Phan Thiết, Bình Thuận: Phường Phú Trinh; Phường Lạc Đạo; Phường Bình Hưng
Đặc khu Phú Quý|Huyện Phú Quí, Bình Thuận: Xã Ngũ Phụng; Xã Long Hải; Xã Tam Thanh
Xã Phú Sơn Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Xã Phú Sơn; Xã Đạ Đờn
Phường Phú Thủy|Thành phố Phan Thiết, Bình Thuận: Phường Phú Hài; Phường Phú Thủy; Phường Thanh Hải
Xã Phúc Thọ Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Xã Phúc Thọ; Xã Tân Thanh
Phường Phước Hội|Thị xã La Gi, Bình Thuận: Phường Phước Hội; Phường Phước Lộc; Xã Tân Phước
Xã Quảng Hòa|Huyện Đăk Glong, Đắk Nông: Xã Quảng Hòa
Xã Quảng Khê|Huyện Đăk Glong, Đắk Nông: Xã Quảng Khê; Xã Đắk Plao
Xã Quảng Lập|Huyện Đơn Dương, Lâm Đồng: Xã Ka Đơn; Xã Quảng Lập
Xã Quảng Phú|Huyện Krông Nô, Đắk Nông: Xã Đức Xuyên; Xã Đắk Nang; Xã Quảng Phú
Xã Quảng Sơn|Huyện Đăk Glong, Đắk Nông: Xã Quảng Sơn
Xã Quảng Trực|Huyện Tuy Đức, Đắk Nông: Xã Quảng Trực
Xã Quảng Tân|Huyện Tuy Đức, Đắk Nông: Xã Đắk Ngo; Xã Quảng Tân
Xã Quảng Tín|Huyện Đắk R'Lấp, Đắk Nông: Xã Quảng Tín; Xã Đắk Sin; Xã Hưng Bình; Xã Đắk Ru
Xã Suối Kiết|Huyện Tánh Linh, Bình Thuận: Xã Gia Huynh; Xã Suối Kiết
Xã Sông Lũy|Huyện Bắc Bình, Bình Thuận: Xã Sông Lũy; Xã Phan Tiến; Xã Bình Tân
Xã Sơn Mỹ|Huyện Hàm Tân, Bình Thuận: Xã Tân Thắng; Xã Thắng Hải; Xã Sơn Mỹ
Xã Sơn Điền|Huyện Di Linh, Lâm Đồng: Xã Sơn Điền; Xã Gia Bắc
Xã Thuận An|Huyện Đắk Mil, Đắk Nông: Xã Đắk Lao; Xã Thuận An
Xã Thuận Hạnh|Huyện Đắk Song, Đắk Nông: Xã Thuận Hà; Xã Thuận Hạnh
Phường Tiến Thành|Thành phố Phan Thiết, Bình Thuận: Phường Đức Long; Xã Tiến Thành
Xã Trà Tân|Huyện Đức Linh, Bình Thuận: Xã Tân Hà; Xã Đông Hà; Xã Trà Tân
Xã Trường Xuân|Huyện Đắk Song, Đắk Nông: Xã Nâm N'Jang; Xã Trường Xuân
Xã Tuy Phong|Huyện Tuy Phong, Bình Thuận: Xã Phan Dũng; Xã Phong Phú*
Xã Tuy Đức|Huyện Tuy Đức, Đắk Nông: Xã Đắk Búk So; Xã Quảng Tâm; Xã Đắk R'Tíh
Xã Tuyên Quang|Thành phố Phan Thiết, Bình Thuận: Xã Tiến Lợi|Huyện Hàm Thuận Nam, Bình Thuận: Xã Hàm Mỹ
Xã Tà Hine|Huyện Đức Trọng, Lâm Đồng: Xã Tà Hine; Xã Đà Loan; Xã Ninh Loan
Xã Tà Năng|Huyện Đức Trọng, Lâm Đồng: Xã Tà Năng; Xã Đa Quyn
Xã Tà Đùng|Huyện Đăk Glong, Đắk Nông: Xã Đắk R'Măng; Xã Đắk Som
Xã Tánh Linh|Huyện Tánh Linh, Bình Thuận: Thị trấn Lạc Tánh; Xã Gia An; Xã Đức Thuận
Xã Tân Hà Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Xã Hoài Đức; Xã Tân Hà; Xã Liên Hà; Xã Đan Phượng
Xã Tân Hải|Thị xã La Gi, Bình Thuận: Xã Tân Hải; Xã Tân Tiến
Xã Tân Hội|Huyện Đức Trọng, Lâm Đồng: Xã N'Thol Hạ; Xã Tân Hội; Xã Tân Thành
Xã Tân Lập|Huyện Hàm Thuận Nam, Bình Thuận: Xã Tân Lập|Huyện Hàm Tân, Bình Thuận: Xã Sông Phan
Xã Tân Minh|Huyện Hàm Tân, Bình Thuận: Thị trấn Tân Minh; Xã Tân Phúc; Xã Tân Đức
Xã Tân Thành|Huyện Hàm Thuận Nam, Bình Thuận: Xã Thuận Quý; Xã Tân Thuận; Xã Tân Thành
Xã Vĩnh Hảo|Huyện Tuy Phong, Bình Thuận: Xã Vĩnh Hảo; Xã Vĩnh Tân
Phường Xuân Hương - Đà Lạt|Thành phố Đà Lạt, Lâm Đồng: Phường 2; Phường 1; Phường 4; Phường 10; Phường 3
Phường Xuân Trường - Đà Lạt|Thành phố Đà Lạt, Lâm Đồng: Phường 11; Xã Xuân Thọ; Xã Trạm Hành; Xã Xuân Trường
Xã Đam Rông 1|Huyện Đam Rông, Lâm Đồng: Xã Phi Liêng; Xã Đạ K'Nàng
Xã Đam Rông 2|Huyện Đam Rông, Lâm Đồng: Xã Liêng Srônh; Xã Rô Men
Xã Đam Rông 3|Huyện Đam Rông, Lâm Đồng: Xã Đạ M'Rông; Xã Đạ Rsal
Xã Đam Rông 4|Huyện Đam Rông, Lâm Đồng: Xã Đạ Tông; Xã Đạ Long|Huyện Lạc Dương, Lâm Đồng: Xã Đưng KNớ
Xã Đinh Trang Thượng|Huyện Di Linh, Lâm Đồng: Xã Đinh Trang Thượng; Xã Tân Thượng; Xã Tân Lâm
Xã Đinh Văn Lâm Hà|Huyện Lâm Hà, Lâm Đồng: Thị trấn Đinh Văn; Xã Tân Văn|Huyện Đức Trọng, Lâm Đồng: Xã Bình Thạnh
Phường Đông Gia Nghĩa|Thành phố Gia Nghĩa, Đắk Nông: Phường Nghĩa Trung; Xã Đắk Nia
Xã Đông Giang|Huyện Hàm Thuận Bắc, Bình Thuận: Xã Đông Tiến; Xã Đông Giang
Xã Đơn Dương|Huyện Đơn Dương, Lâm Đồng: Thị trấn Thạnh Mỹ; Xã Đạ Ròn; Xã Tu Tra
Xã Đạ Huoai|Huyện Đạ Huoai, Lâm Đồng: Thị trấn Ma Đa Guôi; Xã Đạ Oai; Xã Ma Đa Guôi
Xã Đạ Huoai 2|Huyện Đạ Huoai, Lâm Đồng: Thị trấn Đạ M'ri; Xã Hà Lâm
Xã Đạ Huoai 3|Huyện Đạ Huoai, Lâm Đồng: Xã Bà Gia
Xã Đạ Tẻh|Huyện Đạ Huoai, Lâm Đồng: Thị trấn Đạ Tẻh; Xã An Nhơn; Xã Đạ Lây
Xã Đạ Tẻh 2|Huyện Đạ Huoai, Lâm Đồng: Xã Quảng Trị; Xã Đạ Kho; Xã Đạ Pal
Xã Đạ Tẻh 3|Huyện Đạ Huoai, Lâm Đồng: Xã Quốc Oai; Xã Mỹ Đức
Xã Đắk Mil|Huyện Đắk Mil, Đắk Nông: Xã Đắk R'La; Xã Đắk Gằn; Xã Đắk N'Drót
Xã Đắk Song|Huyện Đắk Song, Đắk Nông: Xã Đắk Môl; Xã Đắk Hòa
Xã Đắk Sắk|Huyện Đắk Mil, Đắk Nông: Xã Long Sơn; Xã Đắk Sắk|Huyện Krông Nô, Đắk Nông: Xã Nam Xuân
Xã Đắk Wil|Huyện Cư Jút, Đắk Nông: Xã Đắk Wil; Xã Ea Pô
Xã Đồng Kho|Huyện Tánh Linh, Bình Thuận: Xã La Ngâu; Xã Huy Khiêm; Xã Đồng Kho; Xã Đức Bình
Xã Đức An|Huyện Đắk Song, Đắk Nông: Thị trấn Đức An; Xã Nam Bình; Xã Đắk N'Drung
Xã Đức Linh|Huyện Đức Linh, Bình Thuận: Thị trấn Võ Xu; Xã Nam Chính; Xã Vũ Hòa
Xã Đức Lập|Huyện Đắk Mil, Đắk Nông: Thị trấn Đắk Mil; Xã Đức Mạnh; Xã Đức Minh
Xã Đức Trọng|Huyện Đức Trọng, Lâm Đồng: Thị trấn Liên Nghĩa; Xã Phú Hội
''',
    'Lạng Sơn': '''
Xã Ba Sơn|Huyện Cao Lộc, Lạng Sơn: Xã Cao Lâu; Xã Xuất Lễ; Xã Mẫu Sơn
Xã Bình Gia|Huyện Bình Gia, Lạng Sơn: Xã Hoàng Văn Thụ; Xã Mông Ân; Thị trấn Bình Gia
Xã Bắc Sơn|Huyện Bắc Sơn, Lạng Sơn: Thị trấn Bắc Sơn; Xã Long Đống; Xã Bắc Quỳnh
Xã Bằng Mạc|Huyện Chi Lăng, Lạng Sơn: Xã Gia Lộc; Xã Bằng Hữu; Xã Thượng Cường; Xã Bằng Mạc
Xã Cai Kinh|Huyện Hữu Lũng, Lạng Sơn: Xã Yên Sơn; Xã Yên Vượng; Xã Cai Kinh
Xã Cao Lộc|Huyện Cao Lộc, Lạng Sơn: Xã Thanh Lòa; Xã Thạch Đạn; Xã Lộc Yên
Xã Chi Lăng|Huyện Chi Lăng, Lạng Sơn: Thị trấn Đồng Mỏ; Thị trấn Chi Lăng; Xã Chi Lăng
Xã Chiến Thắng|Huyện Chi Lăng, Lạng Sơn: Xã Vân An; Xã Vân Thủy; Xã Chiến Thắng; Xã Liên Sơn
Xã Châu Sơn|Huyện Đình Lập, Lạng Sơn: Xã Kiên Mộc*; Xã Cường Lợi; Xã Châu Sơn; Xã Đồng Thắng; Xã Bắc Lãng
Xã Công Sơn|Huyện Cao Lộc, Lạng Sơn: Xã Hải Yến; Xã Hòa Cư; Xã Công Sơn
Xã Hoa Thám|Huyện Bình Gia, Lạng Sơn: Xã Hưng Đạo; Xã Hoa Thám
Xã Hoàng Văn Thụ|Huyện Văn Lãng, Lạng Sơn: Xã Tân Thanh; Xã Tân Mỹ; Xã Hồng Thái; Xã Hoàng Văn Thụ; Xã Nhạc Kỳ
Xã Hưng Vũ|Huyện Bắc Sơn, Lạng Sơn: Xã Hưng Vũ; Xã Trấn Yên
Xã Hồng Phong|Huyện Bình Gia, Lạng Sơn: Xã Hồng Phong; Xã Minh Khai
Xã Hội Hoan|Huyện Văn Lãng, Lạng Sơn: Xã Hội Hoan; Xã Gia Miễn
Xã Hữu Liên|Huyện Hữu Lũng, Lạng Sơn: Xã Hữu Liên; Xã Yên Thịnh
Xã Hữu Lũng|Huyện Hữu Lũng, Lạng Sơn: Thị trấn Hữu Lũng; Xã Đồng Tân; Xã Hồ Sơn
Xã Khuất Xá|Huyện Lộc Bình, Lạng Sơn: Xã Tam Gia; Xã Khuất Xá
Xã Kháng Chiến|Huyện Tràng Định, Lạng Sơn: Xã Tân Minh; Xã Trung Thành; Xã Kháng Chiến
Xã Khánh Khê|Huyện Cao Lộc, Lạng Sơn: Xã Bình Trung; Xã Xuân Long|Huyện Văn Quan, Lạng Sơn: Xã Khánh Khê
Xã Kiên Mộc|Huyện Đình Lập, Lạng Sơn: Xã Bắc Xa; Xã Bính Xá*; Xã Kiên Mộc*
Phường Kỳ Lừa|Thành phố Lạng Sơn, Lạng Sơn: Phường Hoàng Văn Thụ|Huyện Cao Lộc, Lạng Sơn: Thị trấn Cao Lộc; Xã Hợp Thành; Xã Gia Cát; Xã Tân Liên
Phường Lương Văn Tri|Thành phố Lạng Sơn, Lạng Sơn: Phường Chi Lăng; Xã Quảng Lạc
Xã Lộc Bình|Huyện Lộc Bình, Lạng Sơn: Thị trấn Lộc Bình; Xã Khánh Xuân; Xã Hữu Khánh; Xã Đồng Bục
Xã Lợi Bác|Huyện Lộc Bình, Lạng Sơn: Xã Sàn Viên; Xã Lợi Bác
Xã Mẫu Sơn|Huyện Lộc Bình, Lạng Sơn: Xã Mẫu Sơn; Xã Yên Khoái; Xã Tú Mịch
Xã Na Dương|Huyện Lộc Bình, Lạng Sơn: Thị trấn Na Dương; Xã Tú Đoạn; Xã Đông Quan
Xã Na Sầm|Huyện Văn Lãng, Lạng Sơn: Thị trấn Na Sầm; Xã Bắc Hùng; Xã Hoàng Việt
Xã Nhân Lý|Huyện Chi Lăng, Lạng Sơn: Xã Bắc Thủy; Xã Mai Sao; Xã Nhân Lý; Xã Lâm Sơn
Xã Nhất Hòa|Huyện Bắc Sơn, Lạng Sơn: Xã Nhất Hòa; Xã Tân Thành; Xã Nhất Tiến
Xã Quan Sơn|Huyện Chi Lăng, Lạng Sơn: Xã Hữu Kiên; Xã Quan Sơn
Xã Quý Hòa|Huyện Bình Gia, Lạng Sơn: Xã Vĩnh Yên; Xã Quý Hòa
Xã Quốc Khánh|Huyện Tràng Định, Lạng Sơn: Xã Quốc Khánh; Xã Tri Phương; Xã Đội Cấn
Xã Quốc Việt|Huyện Tràng Định, Lạng Sơn: Xã Đào Viên; Xã Quốc Việt
Phường Tam Thanh|Thành phố Lạng Sơn, Lạng Sơn: Phường Tam Thanh; Xã Hoàng Đồng
Xã Thiện Hòa|Huyện Bình Gia, Lạng Sơn: Xã Yên Lỗ; Xã Thiện Hòa
Xã Thiện Long|Huyện Bình Gia, Lạng Sơn: Xã Thiện Long; Xã Hòa Bình; Xã Tân Hòa
Xã Thiện Thuật|Huyện Bình Gia, Lạng Sơn: Xã Quang Trung; Xã Thiện Thuật
Xã Thiện Tân|Huyện Hữu Lũng, Lạng Sơn: Xã Thiện Tân; Xã Thanh Sơn; Xã Đồng Tiến
Xã Thái Bình|Huyện Đình Lập, Lạng Sơn: Thị trấn Nông trường Thái Bình; Xã Thái Bình; Xã Lâm Ca
Xã Thất Khê|Huyện Tràng Định, Lạng Sơn: Xã Chí Minh; Xã Chi Lăng; Thị trấn Thất Khê
Xã Thống Nhất|Huyện Lộc Bình, Lạng Sơn: Xã Thống Nhất; Xã Minh Hiệp; Xã Hữu Lân
Xã Thụy Hùng|Huyện Văn Lãng, Lạng Sơn: Xã Trùng Khánh; Xã Thụy Hùng; Xã Thanh Long
Xã Tri Lễ|Huyện Văn Quan, Lạng Sơn: Xã Lương Năng; Xã Tri Lễ; Xã Hữu Lễ
Xã Tràng Định|Huyện Tràng Định, Lạng Sơn: Xã Đề Thám; Xã Hùng Sơn; Xã Hùng Việt
Xã Tuấn Sơn|Huyện Hữu Lũng, Lạng Sơn: Xã Minh Sơn; Xã Minh Hòa; Xã Hòa Thắng
Xã Tân Thành|Huyện Hữu Lũng, Lạng Sơn: Xã Hòa Lạc; Xã Tân Thành; Xã Hòa Sơn
Xã Tân Tiến|Huyện Tràng Định, Lạng Sơn: Xã Tân Tiến; Xã Tân Yên; Xã Kim Đồng
Xã Tân Tri|Huyện Bắc Sơn, Lạng Sơn: Xã Vạn Thủy; Xã Đồng ý; Xã Tân Tri
Xã Tân Văn|Huyện Bình Gia, Lạng Sơn: Xã Hồng Thái; Xã Bình La; Xã Tân Văn
Xã Tân Đoàn|Huyện Cao Lộc, Lạng Sơn: Xã Tân Thành|Huyện Văn Quan, Lạng Sơn: Xã Tân Đoàn; Xã Tràng Phái
Xã Vân Nham|Huyện Hữu Lũng, Lạng Sơn: Xã Minh Tiến; Xã Nhật Tiến; Xã Vân Nham
Xã Văn Lãng|Huyện Văn Lãng, Lạng Sơn: Xã Bắc La; Xã Tân Tác; Xã Bắc Việt; Xã Thành Hòa
Xã Văn Quan|Huyện Văn Quan, Lạng Sơn: Thị trấn Văn Quan; Xã Hòa Bình; Xã Tú Xuyên
Xã Vũ Lăng|Huyện Bắc Sơn, Lạng Sơn: Xã Tân Lập; Xã Chiêu Vũ; Xã Tân Hương; Xã Vũ Lăng
Xã Vũ Lễ|Huyện Bắc Sơn, Lạng Sơn: Xã Vũ Sơn; Xã Chiến Thắng; Xã Vũ Lễ
Xã Vạn Linh|Huyện Chi Lăng, Lạng Sơn: Xã Vạn Linh; Xã Hòa Bình; Xã Y Tịch
Xã Xuân Dương|Huyện Lộc Bình, Lạng Sơn: Xã Nam Quan; Xã Xuân Dương; Xã Ái Quốc
Xã Yên Bình|Huyện Hữu Lũng, Lạng Sơn: Xã Yên Bình; Xã Quyết Thắng; Xã Hòa Bình
Xã Yên Phúc|Huyện Văn Quan, Lạng Sơn: Xã An Sơn; Xã Bình Phúc; Xã Yên Phúc
Xã Điềm He|Huyện Văn Quan, Lạng Sơn: Xã Trấn Ninh; Xã Liên Hội; Xã Điềm He
Xã Đoàn Kết|Huyện Tràng Định, Lạng Sơn: Xã Khánh Long; Xã Đoàn Kết; Xã Cao Minh
Xã Đình Lập|Huyện Đình Lập, Lạng Sơn: Thị trấn Đình Lập; Xã Bính Xá*; Xã Đình Lập
Phường Đông Kinh|Thành phố Lạng Sơn, Lạng Sơn: Phường Vĩnh Trại; Phường Đông Kinh; Xã Mai Pha|Huyện Cao Lộc, Lạng Sơn: Xã Yên Trạch
Xã Đồng Đăng|Huyện Cao Lộc, Lạng Sơn: Thị trấn Đồng Đăng; Xã Bảo Lâm; Xã Hồng Phong; Xã Thụy Hùng; Xã Phú Xá
''',
    'Nghệ An': '''
Xã An Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Thịnh; Xã Diễn Tân; Xã Diễn Trung; Xã Diễn An
Xã Anh Sơn|Huyện Anh Sơn, Nghệ An: Thị trấn Kim Nhan; Xã Đức Sơn; Xã Phúc Sơn
Xã Anh Sơn Đông|Huyện Anh Sơn, Nghệ An: Xã Tào Sơn; Xã Vĩnh Sơn; Xã Lạng Sơn
Xã Bình Chuẩn|Huyện Con Cuông, Nghệ An: Xã Bình Chuẩn
Xã Bình Minh|Huyện Yên Thành, Nghệ An: Xã Mã Thành; Xã Tiến Thành; Xã Tân Thành; Xã Đức Thành
Xã Bích Hào|Huyện Thanh Chương, Nghệ An: Xã Thanh Tùng; Xã Thanh Lâm; Xã Mai Giang; Xã Thanh Xuân
Xã Bạch Hà|Huyện Đô Lương, Nghệ An: Xã Hiến Sơn; Xã Mỹ Sơn; Xã Trù Sơn; Xã Đại Sơn
Xã Bạch Ngọc|Huyện Đô Lương, Nghệ An: Xã Giang Sơn Đông; Xã Giang Sơn Tây; Xã Bạch Ngọc; Xã Bồi Sơn
Xã Bắc Lý|Huyện Kỳ Sơn, Nghệ An: Xã Bắc Lý
Xã Cam Phục|Huyện Con Cuông, Nghệ An: Xã Cam Lâm; Xã Đôn Phục
Xã Chiêu Lưu|Huyện Kỳ Sơn, Nghệ An: Xã Bảo Thắng; Xã Chiêu Lưu
Xã Châu Bình|Huyện Quỳ Châu, Nghệ An: Xã Châu Bình
Xã Châu Hồng|Huyện Quỳ Hợp, Nghệ An: Xã Châu Tiến; Xã Châu Hồng; Xã Châu Thành
Xã Châu Khê|Huyện Con Cuông, Nghệ An: Xã Lạng Khê; Xã Châu Khê
Xã Châu Lộc|Huyện Quỳ Hợp, Nghệ An: Xã Liên Hợp; Xã Châu Lộc
Xã Châu Tiến|Huyện Quỳ Châu, Nghệ An: Xã Châu Bính; Xã Châu Thuận; Xã Châu Tiến; Xã Châu Thắng
Xã Con Cuông|Huyện Con Cuông, Nghệ An: Xã Chi Khê; Thị trấn Trà Lân; Xã Yên Khê
Xã Cát Ngạn|Huyện Thanh Chương, Nghệ An: Xã Cát Văn; Xã Minh Sơn; Xã Phong Thịnh
Phường Cửa Lò|Thành phố Vinh, Nghệ An: Phường Nghi Thủy; Phường Nghi Tân; Phường Thu Thủy; Phường Nghi Hòa; Phường Nghi Hải; Phường Nghi Hương; Phường Nghi Thu
Xã Diễn Châu|Huyện Diễn Châu, Nghệ An: Xã Ngọc Bích; Xã Diễn Hoa; Thị trấn Diễn Thành; Xã Diễn Phúc
Xã Giai Lạc|Huyện Yên Thành, Nghệ An: Xã Lăng Thành; Xã Hậu Thành; Xã Phúc Thành
Xã Giai Xuân|Huyện Tân Kỳ, Nghệ An: Xã Tân Hợp; Xã Giai Xuân
Xã Hoa Quân|Huyện Thanh Chương, Nghệ An: Xã Thanh Hương; Xã Thanh Thịnh; Xã Thanh An; Xã Thanh Quả
Phường Hoàng Mai|Thị xã Hoàng Mai, Nghệ An: Xã Quỳnh Vinh; Phường Quỳnh Thiện; Xã Quỳnh Trang
Xã Huồi Tụ|Huyện Kỳ Sơn, Nghệ An: Xã Huồi Tụ
Xã Hùng Chân|Huyện Quỳ Châu, Nghệ An: Xã Châu Phong; Xã Châu Hoàn; Xã Diên Lãm
Xã Hùng Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Lâm; Xã Diễn Đoài; Xã Diễn Trường; Xã Diễn Yên
Xã Hưng Nguyên|Huyện Hưng Nguyên, Nghệ An: Thị trấn Hưng Nguyên; Xã Hưng Tây; Xã Hưng Đạo; Xã Thịnh Mỹ
Xã Hưng Nguyên Nam|Huyện Hưng Nguyên, Nghệ An: Xã Hưng Lĩnh; Xã Thông Tân; Xã Long Xá; Xã Xuân Lam
Xã Hạnh Lâm|Huyện Thanh Chương, Nghệ An: Xã Hạnh Lâm; Xã Thanh Đức
Xã Hải Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Hoàng; Xã Diễn Mỹ; Xã Hùng Hải; Xã Diễn Kim
Xã Hải Lộc|Huyện Nghi Lộc, Nghệ An: Xã Nghi Yên; Xã Nghi Tiến; Xã Nghi Thiết
Xã Hợp Minh|Huyện Yên Thành, Nghệ An: Xã Long Thành; Xã Vĩnh Thành; Xã Viên Thành; Xã Bảo Thành; Xã Sơn Thành
Xã Hữu Khuông|Huyện Tương Dương, Nghệ An: Xã Hữu Khuông
Xã Hữu Kiệm|Huyện Kỳ Sơn, Nghệ An: Xã Bảo Nam; Xã Hữu Lập; Xã Hữu Kiệm
Xã Keng Đu|Huyện Kỳ Sơn, Nghệ An: Xã Keng Đu
Xã Kim Bảng|Huyện Thanh Chương, Nghệ An: Xã Kim Bảng; Xã Thanh Thủy; Xã Thanh Hà
Xã Kim Liên|Huyện Nam Đàn, Nghệ An: Xã Nam Giang; Xã Hùng Tiến; Xã Kim Liên; Xã Xuân Hồng; Xã Nam Cát
Xã Lam Thành|Huyện Hưng Nguyên, Nghệ An: Xã Hưng Nghĩa; Xã Phúc Lợi; Xã Châu Nhân; Xã Hưng Thành
Xã Lương Sơn|Huyện Đô Lương, Nghệ An: Xã Hồng Sơn; Xã Bài Sơn; Xã Tràng Sơn; Xã Đông Sơn
Xã Lượng Minh|Huyện Tương Dương, Nghệ An: Xã Lượng Minh
Xã Minh Châu|Huyện Diễn Châu, Nghệ An: Xã Hạnh Quảng; Xã Diễn Nguyên; Xã Diễn Cát; Xã Minh Châu
Xã Minh Hợp|Huyện Quỳ Hợp, Nghệ An: Xã Minh Hợp; Xã Văn Lợi; Xã Hạ Sơn
Xã Môn Sơn|Huyện Con Cuông, Nghệ An: Xã Lục Dạ; Xã Môn Sơn
Xã Mường Chọng|Huyện Quỳ Hợp, Nghệ An: Xã Nam Sơn; Xã Châu Lý; Xã Bắc Sơn
Xã Mường Ham|Huyện Quỳ Hợp, Nghệ An: Xã Châu Cường; Xã Châu Thái
Xã Mường Lống|Huyện Kỳ Sơn, Nghệ An: Xã Mường Lống
Xã Mường Quàng|Huyện Quế Phong, Nghệ An: Xã Châu Thôn; Xã Quang Phong; Xã Cắm Muộn
Xã Mường Típ|Huyện Kỳ Sơn, Nghệ An: Xã Mường Típ; Xã Mường Ải
Xã Mường Xén|Huyện Kỳ Sơn, Nghệ An: Thị trấn Mường Xén; Xã Tà Cạ; Xã Tây Sơn
Xã Mậu Thạch|Huyện Con Cuông, Nghệ An: Xã Thạch Ngàn; Xã Mậu Đức
Xã Mỹ Lý|Huyện Kỳ Sơn, Nghệ An: Xã Mỹ Lý
Xã Na Loi|Huyện Kỳ Sơn, Nghệ An: Xã Đoọc Mạy; Xã Na Loi
Xã Na Ngoi|Huyện Kỳ Sơn, Nghệ An: Xã Na Ngoi; Xã Nậm Càn
Xã Nam Đàn|Huyện Nam Đàn, Nghệ An: Xã Nam Hưng; Xã Nghĩa Thái; Xã Nam Thanh
Xã Nga My|Huyện Tương Dương, Nghệ An: Xã Nga My; Xã Xiêng My
Xã Nghi Lộc|Huyện Nghi Lộc, Nghệ An: Thị trấn Quán Hành; Xã Nghi Trung; Xã Diên Hoa; Xã Nghi Vạn
Xã Nghĩa Hành|Huyện Tân Kỳ, Nghệ An: Xã Phú Sơn; Xã Tân Hương; Xã Nghĩa Hành
Xã Nghĩa Hưng|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Hưng; Xã Nghĩa Thành
Xã Nghĩa Khánh|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Đức; Xã Nghĩa An; Xã Nghĩa Khánh
Xã Nghĩa Lâm|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Yên; Xã Nghĩa Lạc; Xã Nghĩa Lâm; Xã Nghĩa Sơn
Xã Nghĩa Lộc|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Long; Xã Nghĩa Lộc
Xã Nghĩa Mai|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Mai; Xã Nghĩa Minh; Xã Nghĩa Hồng
Xã Nghĩa Thọ|Huyện Nghĩa Đàn, Nghệ An: Xã Nghĩa Lợi; Xã Nghĩa Thọ; Xã Nghĩa Hội
Xã Nghĩa Đàn|Huyện Nghĩa Đàn, Nghệ An: Thị trấn Nghĩa Đàn; Xã Nghĩa Bình; Xã Nghĩa Trung
Xã Nghĩa Đồng|Huyện Tân Kỳ, Nghệ An: Xã Bình Hợp; Xã Nghĩa Đồng
Xã Nhân Hòa|Huyện Anh Sơn, Nghệ An: Xã Tam Đỉnh; Xã Hùng Sơn; Xã Cẩm Sơn
Xã Nhôn Mai|Huyện Tương Dương, Nghệ An: Xã Mai Sơn; Xã Nhôn Mai
Xã Nậm Cắn|Huyện Kỳ Sơn, Nghệ An: Xã Nậm Cắn; Xã Phà Đánh
Xã Phúc Lộc|Huyện Nghi Lộc, Nghệ An: Xã Nghi Lâm; Xã Nghi Mỹ; Xã Nghi Công Bắc; Xã Nghi Công Nam
Xã Quan Thành|Huyện Yên Thành, Nghệ An: Xã Xuân Thành; Xã Bắc Thành; Xã Trung Thành; Xã Nam Thành
Xã Quang Đồng|Huyện Yên Thành, Nghệ An: Xã Kim Thành; Xã Quang Thành; Xã Đồng Thành
Xã Quảng Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Liên; Xã Xuân Tháp; Xã Diễn Thái; Xã Diễn Đồng
Xã Quế Phong|Huyện Quế Phong, Nghệ An: Thị trấn Kim Sơn; Xã Nậm Giải; Xã Châu Kim; Xã Mường Nọc
Xã Quỳ Châu|Huyện Quỳ Châu, Nghệ An: Thị trấn Tân Lạc; Xã Châu Hội; Xã Châu Nga; Xã Châu Hạnh
Xã Quỳ Hợp|Huyện Quỳ Hợp, Nghệ An: Thị trấn Quỳ Hợp; Xã Châu Quang; Xã Thọ Hợp; Xã Châu Đình
Xã Quỳnh Anh|Huyện Quỳnh Lưu, Nghệ An: Xã Quỳnh Bảng; Xã Quỳnh Thanh; Xã Quỳnh Đôi; Xã Minh Lương; Xã Quỳnh Yên
Xã Quỳnh Lưu|Huyện Quỳnh Lưu, Nghệ An: Xã Quỳnh Hậu; Thị trấn Cầu Giát; Xã Bình Sơn; Xã Quỳnh Diễn; Xã Quỳnh Giang
Phường Quỳnh Mai|Thị xã Hoàng Mai, Nghệ An: Phường Mai Hùng; Phường Quỳnh Xuân; Phường Quỳnh Phương; Xã Quỳnh Liên
Xã Quỳnh Phú|Huyện Quỳnh Lưu, Nghệ An: Xã An Hòa; Xã Phú Nghĩa; Xã Văn Hải; Xã Thuận Long
Xã Quỳnh Sơn|Huyện Quỳnh Lưu, Nghệ An: Xã Ngọc Sơn; Xã Quỳnh Sơn; Xã Quỳnh Lâm
Xã Quỳnh Tam|Huyện Quỳnh Lưu, Nghệ An: Xã Quỳnh Châu; Xã Tân Sơn; Xã Quỳnh Tam
Xã Quỳnh Thắng|Huyện Quỳnh Lưu, Nghệ An: Xã Quỳnh Thắng; Xã Tân Thắng
Xã Quỳnh Văn|Huyện Quỳnh Lưu, Nghệ An: Xã Quỳnh Tân; Xã Quỳnh Văn; Xã Quỳnh Thạch
Xã Sơn Lâm|Huyện Thanh Chương, Nghệ An: Xã Thanh Sơn; Xã Ngọc Lâm
Xã Tam Hợp|Huyện Quỳ Hợp, Nghệ An: Xã Yên Hợp; Xã Đồng Hợp; Xã Tam Hợp; Xã Nghĩa Xuân
Xã Tam Quang|Huyện Tương Dương, Nghệ An: Xã Tam Đình; Xã Tam Quang
Xã Tam Thái|Huyện Tương Dương, Nghệ An: Xã Tam Thái; Xã Tam Hợp
Xã Tam Đồng|Huyện Thanh Chương, Nghệ An: Xã Thanh Mỹ; Xã Thanh Tiên; Xã Thanh Liên
Xã Thiên Nhẫn|Huyện Nam Đàn, Nghệ An: Xã Khánh Sơn; Xã Trung Phúc Cường; Xã Nam Kim
Xã Thuần Trung|Huyện Đô Lương, Nghệ An: Xã Lạc Sơn; Xã Trung Sơn; Xã Xuân Sơn; Xã Minh Sơn; Xã Thuận Sơn; Xã Nhân Sơn
Xã Thành Bình Thọ|Huyện Anh Sơn, Nghệ An: Xã Thọ Sơn; Xã Thành Sơn; Xã Bình Sơn
Phường Thành Vinh|Thành phố Vinh, Nghệ An: Phường Đông Vĩnh; Phường Lê Lợi; Phường Hưng Bình; Phường Cửa Nam; Phường Quang Trung; Xã Hưng Chính
Phường Thái Hòa|Thị xã Thái Hòa, Nghệ An: Phường Hòa Hiếu; Phường Quang Phong; Phường Long Sơn
Xã Thông Thụ|Huyện Quế Phong, Nghệ An: Xã Thông Thụ; Xã Đồng Văn
Xã Thần Lĩnh|Huyện Nghi Lộc, Nghệ An: Xã Nghi Hưng; Xã Nghi Đồng; Xã Nghi Phương
Xã Tiên Đồng|Huyện Tân Kỳ, Nghệ An: Xã Đồng Văn; Xã Tiên Kỳ
Xã Tiền Phong|Huyện Quế Phong, Nghệ An: Xã Hạnh Dịch; Xã Tiền Phong
Xã Tri Lễ|Huyện Quế Phong, Nghệ An: Xã Tri Lễ; Xã Nậm Nhoóng
Xã Trung Lộc|Huyện Nghi Lộc, Nghệ An: Xã Nghi Quang; Xã Nghi Thuận; Xã Nghi Long; Xã Nghi Xá
Phường Trường Vinh|Thành phố Vinh, Nghệ An: Phường Hưng Phúc; Phường Hưng Dũng; Phường Trường Thi; Phường Bến Thủy; Phường Trung Đô; Xã Hưng Hòa; Phường Vinh Tân
Xã Tân An|Huyện Tân Kỳ, Nghệ An: Xã Nghĩa Phúc; Xã Tân An; Xã Hương Sơn
Xã Tân Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Thọ; Xã Diễn Lợi; Xã Diễn Lộc; Xã Diễn Phú
Xã Tân Kỳ|Huyện Tân Kỳ, Nghệ An: Thị trấn Tân Kỳ; Xã Nghĩa Dũng; Xã Kỳ Sơn; Xã Kỳ Tân
Phường Tân Mai|Thị xã Hoàng Mai, Nghệ An: Xã Quỳnh Lộc; Xã Quỳnh Lập; Phường Quỳnh Dị
Xã Tân Phú|Huyện Tân Kỳ, Nghệ An: Xã Tân Phú; Xã Tân Xuân; Xã Nghĩa Thái; Xã Hoàn Long
Phường Tây Hiếu|Thị xã Thái Hòa, Nghệ An: Phường Quang Tiến; Xã Nghĩa Tiến; Xã Tây Hiếu
Xã Tương Dương|Huyện Tương Dương, Nghệ An: Thị trấn Thạch Giám; Xã Lưu Kiền; Xã Xá Lượng
Phường Vinh Hưng|Thành phố Vinh, Nghệ An: Phường Quán Bàu; Phường Hưng Đông; Xã Nghi Liên; Xã Nghi Kim
Phường Vinh Lộc|Thành phố Vinh, Nghệ An: Phường Hưng Lộc; Xã Nghi Phong; Xã Nghi Xuân; Xã Phúc Thọ; Xã Nghi Thái
Phường Vinh Phú|Thành phố Vinh, Nghệ An: Phường Hà Huy Tập; Phường Nghi Phú; Xã Nghi Ân; Phường Nghi Đức
Xã Vân Du|Huyện Yên Thành, Nghệ An: Xã Tây Thành; Xã Thịnh Thành; Xã Minh Thành
Xã Vân Tụ|Huyện Yên Thành, Nghệ An: Xã Liên Thành; Xã Mỹ Thành; Xã Vân Tụ
Xã Văn Hiến|Huyện Đô Lương, Nghệ An: Xã Thượng Sơn; Xã Hòa Sơn; Xã Tân Sơn; Xã Thái Sơn; Xã Quang Sơn
Xã Văn Kiều|Huyện Nghi Lộc, Nghệ An: Xã Nghi Văn; Xã Nghi Kiều
Xã Vĩnh Tường|Huyện Anh Sơn, Nghệ An: Xã Tường Sơn; Xã Hoa Sơn; Xã Hội Sơn
Xã Vạn An|Huyện Nam Đàn, Nghệ An: Thị trấn Nam Đàn; Xã Xuân Hòa; Xã Thượng Tân Lộc
Xã Xuân Lâm|Huyện Thanh Chương, Nghệ An: Xã Ngọc Sơn; Xã Xuân Dương; Xã Minh Tiến
Xã Yên Hòa|Huyện Tương Dương, Nghệ An: Xã Yên Hòa; Xã Yên Thắng
Xã Yên Na|Huyện Tương Dương, Nghệ An: Xã Yên Tĩnh; Xã Yên Na
Xã Yên Thành|Huyện Yên Thành, Nghệ An: Thị trấn Hoa Thành; Xã Tăng Thành; Xã Văn Thành; Xã Đông Thành
Xã Yên Trung|Huyện Hưng Nguyên, Nghệ An: Xã Hưng Trung; Xã Hưng Yên Nam; Xã Hưng Yên Bắc
Xã Yên Xuân|Huyện Anh Sơn, Nghệ An: Xã Long Sơn; Xã Khai Sơn; Xã Lĩnh Sơn; Xã Cao Sơn
Xã Đô Lương|Huyện Đô Lương, Nghệ An: Thị trấn Đô Lương; Xã Bắc Sơn; Xã Đặng Sơn; Xã Nam Sơn; Xã Lưu Sơn; Xã Yên Sơn; Xã Văn Sơn; Xã Đà Sơn; Xã Thịnh Sơn
Xã Đông Hiếu|Thị xã Thái Hòa, Nghệ An: Xã Nghĩa Mỹ; Xã Nghĩa Thuận; Xã Đông Hiếu
Xã Đông Lộc|Huyện Nghi Lộc, Nghệ An: Xã Khánh Hợp; Xã Nghi Thạch; Xã Thịnh Trường
Xã Đông Thành|Huyện Yên Thành, Nghệ An: Xã Đô Thành; Xã Thọ Thành; Xã Phú Thành
Xã Đại Huệ|Huyện Nam Đàn, Nghệ An: Xã Nam Anh; Xã Nam Xuân; Xã Nam Lĩnh
Xã Đại Đồng|Huyện Thanh Chương, Nghệ An: Thị trấn Dùng; Xã Thanh Phong; Xã Đại Đồng; Xã Thanh Ngọc; Xã Đồng Văn
Xã Đức Châu|Huyện Diễn Châu, Nghệ An: Xã Diễn Hồng; Xã Diễn Phong; Xã Diễn Vạn; Xã Diễn Kỷ
''',
    'Ninh Bình': '''
Xã Bình An|Huyện Bình Lục, Hà Nam: Xã Ngọc Lũ; Xã Bình An; Xã Trung Lương
Xã Bình Giang|Huyện Bình Lục, Hà Nam: Xã An Ninh; Xã Bồ Đề; Xã Vũ Bản
Xã Bình Lục|Huyện Bình Lục, Hà Nam: Xã Bình Nghĩa; Xã Tràng An; Xã Đồng Du
Xã Bình Minh|Huyện Kim Sơn, Ninh Bình: Thị trấn Bình Minh; Xã Kim Mỹ; Xã Cồn Thoi
Xã Bình Mỹ|Huyện Bình Lục, Hà Nam: Thị trấn Bình Mỹ; Xã Đồn Xá; Xã La Sơn
Xã Bình Sơn|Huyện Bình Lục, Hà Nam: Xã An Đổ; Xã Tiêu Động; Xã An Lão
Xã Bắc Lý|Huyện Lý Nhân, Hà Nam: Xã Chân Lý; Xã Đạo Lý; Xã Bắc Lý
Phường Châu Sơn|Thành phố Phủ Lý, Hà Nam: Phường Châu Sơn; Phường Thanh Tuyền|Huyện Thanh Liêm, Hà Nam: Thị trấn Kiện Khê
Xã Chất Bình|Huyện Kim Sơn, Ninh Bình: Xã Hồi Ninh; Xã Xuân Chính; Xã Chất Bình
Xã Cát Thành|Huyện Trực Ninh, Nam Định: Xã Việt Hùng; Xã Trực Đạo; Thị trấn Cát Thành
Xã Cúc Phương|Huyện Nho Quan, Ninh Bình: Xã Cúc Phương; Xã Văn Phương
Xã Cổ Lễ|Huyện Trực Ninh, Nam Định: Thị trấn Cổ Lễ; Xã Trung Đông; Xã Trực Tuấn
Phường Duy Hà|Thị xã Duy Tiên, Hà Nam: Phường Duy Minh; Phường Duy Hải; Phường Hoàng Đông*
Phường Duy Tiên|Thị xã Duy Tiên, Hà Nam: Phường Hòa Mạc*; Xã Chuyên Ngoại; Xã Trác Văn; Xã Yên Nam
Phường Duy Tân|Thị xã Duy Tiên, Hà Nam: Phường Hòa Mạc*; Xã Mộc Hoàn; Phường Châu Giang
Xã Gia Hưng|Huyện Gia Viễn, Ninh Bình: Xã Gia Hưng; Xã Liên Sơn; Xã Gia Phú
Xã Gia Lâm|Huyện Nho Quan, Ninh Bình: Xã Xích Thổ; Xã Gia Lâm; Xã Gia Sơn
Xã Gia Phong|Huyện Gia Viễn, Ninh Bình: Xã Gia Minh; Xã Gia Lạc; Xã Gia Phong
Xã Gia Trấn|Huyện Gia Viễn, Ninh Bình: Xã Gia Thanh; Xã Gia Xuân; Xã Gia Trấn
Xã Gia Tường|Huyện Nho Quan, Ninh Bình: Xã Gia Thủy; Xã Gia Tường; Xã Đức Long
Xã Gia Viễn|Huyện Gia Viễn, Ninh Bình: Thị trấn Thịnh Vượng; Xã Gia Hòa
Xã Gia Vân|Huyện Gia Viễn, Ninh Bình: Xã Gia Vân; Xã Gia Lập; Xã Gia Tân*
Xã Giao Bình|Huyện Giao Thủy, Nam Định: Xã Giao Tân; Xã Giao Yến; Xã Bạch Long
Xã Giao Hòa|Huyện Giao Thủy, Nam Định: Xã Hồng Thuận; Xã Giao An; Xã Giao Lạc
Xã Giao Hưng|Huyện Giao Thủy, Nam Định: Xã Giao Nhân; Xã Giao Châu; Xã Giao Long
Xã Giao Minh|Huyện Giao Thủy, Nam Định: Xã Giao Hương; Xã Giao Thiện; Xã Giao Thanh
Xã Giao Ninh|Huyện Giao Thủy, Nam Định: Thị trấn Quất Lâm; Xã Giao Thịnh; Xã Giao Phong
Xã Giao Phúc|Huyện Giao Thủy, Nam Định: Xã Giao Hà; Xã Giao Xuân; Xã Giao Hải
Xã Giao Thủy|Huyện Giao Thủy, Nam Định: Thị trấn Giao Thủy; Xã Bình Hòa
Xã Hiển Khánh|Huyện Vụ Bản, Nam Định: Xã Hiển Khánh; Xã Hợp Hưng; Xã Trung Thành; Xã Quang Trung
Phường Hoa Lư|Thành phố Hoa Lư, Ninh Bình: Phường Đông Thành; Phường Tân Thành; Phường Vân Giang; Phường Bích Đào; Phường Nam Bình; Phường Nam Thành; Phường Ninh Khánh; Xã Ninh Nhất; Xã Ninh Tiến; Phường Ninh Mỹ; Xã Ninh Khang
Phường Hà Nam|Thành phố Phủ Lý, Hà Nam: Phường Quang Trung*; Phường Lam Hạ; Phường Tân Hiệp|Thị xã Duy Tiên, Hà Nam: Phường Tiên Nội*; Phường Hoàng Đông*; Xã Tiên Ngoại*
Xã Hải An|Huyện Hải Hậu, Nam Định: Xã Hải Phong; Xã Hải An; Xã Hải Giang
Xã Hải Anh|Huyện Hải Hậu, Nam Định: Xã Hải Minh; Xã Hải Anh; Xã Hải Đường
Xã Hải Hưng|Huyện Hải Hậu, Nam Định: Xã Hải Nam; Xã Hải Hưng; Xã Hải Lộc
Xã Hải Hậu|Huyện Hải Hậu, Nam Định: Thị trấn Yên Định; Xã Hải Trung; Xã Hải Long
Xã Hải Quang|Huyện Hải Hậu, Nam Định: Xã Hải Quang; Xã Hải Đông; Xã Hải Tây
Xã Hải Thịnh|Huyện Hải Hậu, Nam Định: Thị trấn Thịnh Long; Xã Hải Ninh; Xã Hải Châu
Xã Hải Tiến|Huyện Hải Hậu, Nam Định: Thị trấn Cồn; Xã Hải Sơn; Xã Hải Tân
Xã Hải Xuân|Huyện Hải Hậu, Nam Định: Xã Hải Phú; Xã Hải Xuân; Xã Hải Hòa
Xã Hồng Phong|Huyện Nghĩa Hưng, Nam Định: Xã Nghĩa Hồng; Xã Nghĩa Phong; Xã Nghĩa Phú
Phường Hồng Quang|Thành phố Nam Định, Nam Định: Phường Nam Vân|Huyện Nam Trực, Nam Định: Xã Nghĩa An; Xã Hồng Quang
Xã Khánh Hội|Huyện Yên Khánh, Ninh Bình: Xã Khánh Mậu; Xã Khánh Hội; Xã Khánh Thủy
Xã Khánh Nhạc|Huyện Yên Khánh, Ninh Bình: Xã Khánh Nhạc; Xã Khánh Hồng
Xã Khánh Thiện|Huyện Yên Khánh, Ninh Bình: Xã Khánh Thiện; Xã Khánh Lợi; Xã Khánh Cường
Xã Khánh Trung|Huyện Yên Khánh, Ninh Bình: Xã Khánh Trung; Xã Khánh Công; Xã Khánh Thành
Phường Kim Bảng|Thị xã Kim Bảng, Hà Nam: Phường Quế; Xã Văn Xá; Phường Ngọc Sơn
Xã Kim Sơn|Huyện Kim Sơn, Ninh Bình: Xã Kim Định; Xã Ân Hòa; Xã Hùng Tiến
Phường Kim Thanh|Thị xã Kim Bảng, Hà Nam: Phường Tân Tựu; Xã Hoàng Tây
Xã Kim Đông|Huyện Kim Sơn, Ninh Bình: Xã Kim Trung; Xã Kim Đông
Xã Lai Thành|Huyện Kim Sơn, Ninh Bình: Xã Tân Thành; Xã Yên Lộc; Xã Lai Thành
Xã Liêm Hà|Huyện Thanh Liêm, Hà Nam: Xã Liêm Phong; Xã Thanh Hà; Xã Liêm Cần
Phường Liêm Tuyền|Thành phố Phủ Lý, Hà Nam: Phường Tân Liêm; Xã Đinh Xá; Xã Trịnh Xá
Xã Liên Minh|Huyện Vụ Bản, Nam Định: Xã Liên Minh; Xã Đại Thắng; Xã Vĩnh Hào
Phường Lê Hồ|Thị xã Kim Bảng, Hà Nam: Phường Đại Cương; Phường Lê Hồ; Phường Đồng Hóa
Xã Lý Nhân|Huyện Lý Nhân, Hà Nam: Xã Hợp Lý; Xã Chính Lý; Xã Văn Lý
Phường Lý Thường Kiệt|Thị xã Kim Bảng, Hà Nam: Xã Liên Sơn; Phường Thi Sơn; Xã Thanh Sơn
Xã Minh Thái|Huyện Trực Ninh, Nam Định: Xã Trực Đại; Xã Trực Thái; Xã Trực Thắng
Xã Minh Tân|Huyện Vụ Bản, Nam Định: Xã Minh Tân; Xã Cộng Hòa
Phường Mỹ Lộc|Thành phố Nam Định, Nam Định: Phường Hưng Lộc; Xã Mỹ Thuận; Xã Mỹ Lộc
Phường Nam Hoa Lư|Thành phố Hoa Lư, Ninh Bình: Phường Ninh Sơn; Phường Ninh Phong; Xã Ninh Hải; Xã Ninh Vân; Xã Ninh An
Xã Nam Hồng|Huyện Nam Trực, Nam Định: Xã Nam Thắng; Xã Tân Thịnh; Xã Nam Hồng
Xã Nam Lý|Huyện Lý Nhân, Hà Nam: Xã Phú Phúc; Xã Tiến Thắng; Xã Hòa Hậu
Xã Nam Minh|Huyện Nam Trực, Nam Định: Xã Nam Dương; Xã Bình Minh; Xã Nam Tiến
Xã Nam Ninh|Huyện Nam Trực, Nam Định: Xã Nam Hoa; Xã Nam Thanh; Xã Nam Lợi; Xã Nam Hải
Xã Nam Trực|Huyện Nam Trực, Nam Định: Thị trấn Nam Giang; Xã Nam Cường; Xã Nam Hùng
Xã Nam Xang|Huyện Lý Nhân, Hà Nam: Xã Nguyên Lý; Xã Công Lý; Xã Đức Lý
Phường Nam Định|Thành phố Nam Định, Nam Định: Phường Vị Xuyên; Phường Trần Hưng Đạo; Phường Cửa Bắc; Phường Năng Tĩnh; Phường Quang Trung; Phường Lộc Vượng; Phường Cửa Nam; Xã Mỹ Phúc
Xã Nam Đồng|Huyện Nam Trực, Nam Định: Xã Đồng Sơn; Xã Nam Thái
Xã Nghĩa Hưng|Huyện Nghĩa Hưng, Nam Định: Thị trấn Liễu Đề; Xã Nghĩa Thái; Xã Nghĩa Châu; Xã Nghĩa Trung
Xã Nghĩa Lâm|Huyện Nghĩa Hưng, Nam Định: Xã Nghĩa Hùng; Xã Nghĩa Lâm; Xã Nghĩa Hải
Xã Nghĩa Sơn|Huyện Nghĩa Hưng, Nam Định: Xã Nghĩa Sơn; Xã Nghĩa Lạc
Phường Nguyễn Úy|Thị xã Kim Bảng, Hà Nam: Xã Nguyễn Úy; Phường Tượng Lĩnh; Phường Tân Sơn
Xã Nho Quan|Huyện Nho Quan, Ninh Bình: Xã Đồng Phong; Xã Yên Quang; Thị trấn Nho Quan
Xã Nhân Hà|Huyện Lý Nhân, Hà Nam: Xã Nhân Thịnh; Xã Nhân Mỹ; Xã Xuân Khê
Xã Ninh Cường|Huyện Trực Ninh, Nam Định: Xã Trực Cường; Thị trấn Ninh Cường; Xã Trực Hùng
Xã Ninh Giang|Huyện Trực Ninh, Nam Định: Xã Phương Định; Xã Trực Chính; Xã Liêm Hải
Xã Phong Doanh|Huyện Ý Yên, Nam Định: Xã Yên Thọ; Xã Phú Hưng; Xã Yên Chính
Xã Phát Diệm|Huyện Kim Sơn, Ninh Bình: Thị trấn Phát Diệm; Xã Kim Chính; Xã Thượng Kiệm
Phường Phù Vân|Thành phố Phủ Lý, Hà Nam: Phường Lê Hồng Phong; Xã Phù Vân; Xã Kim Bình
Xã Phú Long|Huyện Nho Quan, Ninh Bình: Xã Kỳ Phú; Xã Phú Long
Xã Phú Sơn|Huyện Nho Quan, Ninh Bình: Xã Thạch Bình; Xã Phú Sơn; Xã Lạc Vân
Phường Phủ Lý|Thành phố Phủ Lý, Hà Nam: Phường Quang Trung*; Phường Châu Cầu; Phường Liêm Chính; Phường Thanh Châu
Xã Quang Hưng|Huyện Trực Ninh, Nam Định: Xã Trực Khang; Xã Trực Thuận; Xã Trực Mỹ
Xã Quang Thiện|Huyện Kim Sơn, Ninh Bình: Xã Quang Thiện; Xã Như Hòa; Xã Đồng Hướng
Xã Quỳnh Lưu|Huyện Nho Quan, Ninh Bình: Xã Phú Lộc; Xã Quỳnh Lưu
Xã Quỹ Nhất|Huyện Nghĩa Hưng, Nam Định: Thị trấn Quỹ Nhất; Xã Nghĩa Thành; Xã Nghĩa Lợi
Xã Rạng Đông|Huyện Nghĩa Hưng, Nam Định: Thị trấn Rạng Đông; Xã Phúc Thắng; Xã Nam Điền
Phường Tam Chúc|Thị xã Kim Bảng, Hà Nam: Xã Thụy Lôi; Xã Khả Phong; Phường Ba Sao
Phường Tam Điệp|Thành phố Tam Điệp, Ninh Bình: Phường Bắc Sơn; Phường Tây Sơn; Xã Quang Sơn
Xã Thanh Bình|Huyện Thanh Liêm, Hà Nam: Xã Liêm Thuận; Xã Liêm Túc; Xã Liêm Sơn
Xã Thanh Liêm|Huyện Thanh Liêm, Hà Nam: Xã Thanh Hương; Xã Thanh Tâm; Xã Thanh Nguyên
Xã Thanh Lâm|Huyện Thanh Liêm, Hà Nam: Xã Thanh Tân; Xã Thanh Nghị; Xã Thanh Hải
Xã Thanh Sơn|Huyện Nho Quan, Ninh Bình: Xã Thượng Hòa; Xã Thanh Sơn; Xã Văn Phú
Phường Thiên Trường|Thành phố Nam Định, Nam Định: Phường Lộc Hạ; Xã Mỹ Trung; Xã Mỹ Tân
Phường Thành Nam|Thành phố Nam Định, Nam Định: Phường Mỹ Xá|Huyện Vụ Bản, Nam Định: Xã Đại An
Phường Tiên Sơn|Thị xã Duy Tiên, Hà Nam: Phường Tiên Nội*; Xã Tiên Ngoại*; Xã Tiên Sơn
Phường Trung Sơn|Thành phố Tam Điệp, Ninh Bình: Phường Trung Sơn; Phường Nam Sơn; Xã Đông Sơn
Phường Trường Thi|Thành phố Nam Định, Nam Định: Phường Trường Thi|Huyện Vụ Bản, Nam Định: Xã Thành Lợi
Xã Trần Thương|Huyện Lý Nhân, Hà Nam: Xã Trần Hưng Đạo; Xã Nhân Nghĩa; Xã Nhân Bình
Xã Trực Ninh|Huyện Trực Ninh, Nam Định: Xã Trực Hưng; Xã Trực Nội; Xã Trực Thanh
Xã Tân Minh|Huyện Ý Yên, Nam Định: Xã Trung Nghĩa; Xã Tân Minh
Xã Tân Thanh|Huyện Thanh Liêm, Hà Nam: Xã Thanh Thủy; Xã Thanh Phong; Thị trấn Tân Thanh
Phường Tây Hoa Lư|Huyện Nho Quan, Ninh Bình: Xã Phúc Sơn|Huyện Gia Viễn, Ninh Bình: Xã Gia Tân*; Xã Gia Sinh|Thành phố Hoa Lư, Ninh Bình: Phường Ninh Giang; Xã Trường Yên; Xã Ninh Hòa
Xã Vĩnh Trụ|Huyện Lý Nhân, Hà Nam: Thị trấn Vĩnh Trụ; Xã Nhân Khang; Xã Nhân Chính
Xã Vũ Dương|Huyện Ý Yên, Nam Định: Xã Yên Bình; Xã Yên Mỹ; Xã Yên Dương; Xã Yên Ninh
Xã Vạn Thắng|Huyện Ý Yên, Nam Định: Xã Yên Lương; Xã Yên Tiến; Xã Yên Thắng
Phường Vị Khê|Thành phố Nam Định, Nam Định: Phường Nam Phong|Huyện Nam Trực, Nam Định: Xã Nam Điền
Xã Vụ Bản|Huyện Vụ Bản, Nam Định: Thị trấn Gôi; Xã Kim Thái; Xã Tam Thanh
Xã Xuân Giang|Huyện Xuân Trường, Nam Định: Xã Xuân Giang; Xã Xuân Tân; Xã Xuân Phú
Xã Xuân Hưng|Huyện Xuân Trường, Nam Định: Xã Trà Lũ; Xã Thọ Nghiệp; Xã Xuân Vinh
Xã Xuân Hồng|Huyện Xuân Trường, Nam Định: Xã Xuân Châu; Xã Xuân Hồng; Xã Xuân Thành; Xã Xuân Thượng
Xã Xuân Trường|Huyện Xuân Trường, Nam Định: Thị trấn Xuân Trường; Xã Xuân Ngọc; Xã Xuân Ninh; Xã Xuân Phúc
Xã Yên Cường|Huyện Ý Yên, Nam Định: Xã Yên Phúc; Xã Yên Cường; Xã Yên Lộc; Xã Yên Nhân
Xã Yên Khánh|Huyện Yên Khánh, Ninh Bình: Thị trấn Yên Ninh; Xã Khánh Cư; Xã Khánh Hải; Xã Khánh Vân
Xã Yên Mô|Huyện Yên Mô, Ninh Bình: Thị trấn Yên Thịnh; Xã Khánh Dương; Xã Yên Hòa
Xã Yên Mạc|Huyện Yên Mô, Ninh Bình: Xã Yên Mỹ; Xã Yên Mạc; Xã Yên Lâm
Phường Yên Sơn|Thành phố Tam Điệp, Ninh Bình: Xã Yên Sơn; Phường Tân Bình|Huyện Nho Quan, Ninh Bình: Xã Quảng Lạc
Phường Yên Thắng|Thành phố Tam Điệp, Ninh Bình: Phường Yên Bình|Huyện Yên Mô, Ninh Bình: Xã Khánh Thượng; Xã Yên Thắng
Xã Yên Từ|Huyện Yên Mô, Ninh Bình: Xã Yên Phong; Xã Yên Từ; Xã Yên Nhân
Xã Yên Đồng|Huyện Ý Yên, Nam Định: Xã Yên Đồng; Xã Yên Khang; Xã Yên Trị
Xã Ý Yên|Huyện Ý Yên, Nam Định: Thị trấn Lâm; Xã Yên Khánh; Xã Yên Phong; Xã Hồng Quang
Phường Đông A|Thành phố Nam Định, Nam Định: Phường Lộc Hòa; Xã Mỹ Hà; Xã Mỹ Thắng
Phường Đông Hoa Lư|Thành phố Hoa Lư, Ninh Bình: Phường Ninh Phúc|Huyện Yên Khánh, Ninh Bình: Xã Khánh Phú; Xã Khánh Hòa; Xã Khánh An
Xã Đại Hoàng|Huyện Gia Viễn, Ninh Bình: Xã Gia Phương; Xã Tiến Thắng; Xã Gia Trung
Xã Định Hóa|Huyện Kim Sơn, Ninh Bình: Xã Định Hóa; Xã Văn Hải; Xã Kim Tân
Xã Đồng Thái|Huyện Yên Mô, Ninh Bình: Xã Yên Thành; Xã Yên Đồng; Xã Yên Thái
Xã Đồng Thịnh|Huyện Nghĩa Hưng, Nam Định: Xã Đồng Thịnh; Xã Hoàng Nam
Phường Đồng Văn|Thị xã Duy Tiên, Hà Nam: Phường Đồng Văn; Phường Bạch Thượng; Phường Yên Bắc
''',
    'Phú Thọ': '''
Xã An Bình|Huyện Lạc Thủy, Hòa Bình: Xã Hưng Thi; Xã Thống Nhất; Xã An Bình
Xã An Nghĩa|Huyện Lạc Thủy, Hòa Bình: Thị trấn Ba Hàng Đồi; Xã Phú Nghĩa; Xã Phú Thành
Xã Bao La|Huyện Mai Châu, Hòa Bình: Xã Bao La; Xã Xăm Khòe; Xã Mai Hịch
Xã Bình Nguyên|Huyện Bình Xuyên, Vĩnh Phúc: Thị trấn Hương Canh; Xã Tam Hợp; Xã Quất Lưu; Xã Sơn Lôi
Xã Bình Phú|Huyện Phù Ninh, Phú Thọ: Xã Tiên Du; Xã An Đạo; Xã Bình Phú
Xã Bình Tuyền|Huyện Bình Xuyên, Vĩnh Phúc: Xã Trung Mỹ; Thị trấn Bá Hiến
Xã Bình Xuyên|Huyện Bình Xuyên, Vĩnh Phúc: Thị trấn Gia Khánh; Xã Thiện Kế; Xã Hương Sơn
Xã Bản Nguyên|Huyện Lâm Thao, Phú Thọ: Xã Cao Xá; Xã Vĩnh Lại; Xã Bản Nguyên
Xã Bằng Luân|Huyện Đoan Hùng, Phú Thọ: Xã Bằng Luân; Xã Bằng Doãn; Xã Phúc Lai
Xã Cao Dương|Huyện Lương Sơn, Hòa Bình: Xã Cao Dương; Xã Thanh Sơn; Xã Thanh Cao
Xã Cao Phong|Huyện Cao Phong, Hòa Bình: Thị trấn Cao Phong; Xã Thu Phong; Xã Hợp Phong
Xã Cao Sơn|Huyện Đà Bắc, Hòa Bình: Xã Tân Minh; Xã Cao Sơn
Xã Chân Mộng|Huyện Đoan Hùng, Phú Thọ: Xã Hùng Long; Xã Yên Kiện; Xã Chân Mộng
Xã Chí Tiên|Huyện Thanh Ba, Phú Thọ: Xã Chí Tiên; Xã Sơn Cương; Xã Thanh Hà
Xã Chí Đám|Huyện Đoan Hùng, Phú Thọ: Xã Hùng Xuyên; Xã Chí Đám
Xã Cẩm Khê|Huyện Cẩm Khê, Phú Thọ: Thị trấn Cẩm Khê; Xã Minh Tân; Xã Phong Thịnh
Xã Cự Đồng|Huyện Thanh Sơn, Phú Thọ: Xã Tất Thắng; Xã Cự Đồng; Xã Thắng Sơn
Xã Dân Chủ|Huyện Phù Ninh, Phú Thọ: Xã Trị Quận; Xã Hạ Giáp; Xã Bảo Thanh; Xã Gia Thanh
Xã Dũng Tiến|Huyện Kim Bôi, Hòa Bình: Xã Cuối Hạ; Xã Mỵ Hòa; Xã Nuông Dăm
Xã Hiền Lương|Huyện Hạ Hòa, Phú Thọ: Xã Hiền Lương; Xã Xuân Áng
Xã Hiền Quan|Huyện Tam Nông, Phú Thọ: Xã Hiền Quan; Xã Bắc Sơn; Xã Thanh Uyên
Xã Hoàng An|Huyện Tam Dương, Vĩnh Phúc: Xã An Hòa; Xã Hoàng Đan; Xã Hoàng Lâu
Xã Hoàng Cương|Huyện Thanh Ba, Phú Thọ: Xã Ninh Dân; Xã Mạn Lạn; Xã Hoàng Cương
Xã Hy Cương|Thành phố Việt Trì, Phú Thọ: Xã Hy Cương; Xã Chu Hóa; Xã Thanh Đình
Phường Hòa Bình|Thành phố Hòa Bình, Hòa Bình: Phường Thịnh Lang; Phường Hữu Nghị; Phường Tân Thịnh; Phường Đồng Tiến; Phường Phương Lâm; Phường Quỳnh Lâm; Phường Trung Minh
Xã Hùng Việt|Huyện Cẩm Khê, Phú Thọ: Xã Nhật Tiến; Xã Hùng Việt
Xã Hương Cần|Huyện Thanh Sơn, Phú Thọ: Xã Hương Cần; Xã Yên Lãng; Xã Yên Lương
Xã Hạ Hòa|Huyện Hạ Hòa, Phú Thọ: Thị trấn Hạ Hòa; Xã Gia Điền; Xã Ấm Hạ; Xã Minh Hạc
Xã Hải Lựu|Huyện Sông Lô, Vĩnh Phúc: Xã Hải Lựu; Xã Nhân Đạo; Xã Đôn Nhân; Xã Phương Khoan
Xã Hội Thịnh|Huyện Tam Dương, Vĩnh Phúc: Xã Thanh Vân; Xã Duy Phiên; Xã Hội Thịnh
Xã Hợp Kim|Huyện Kim Bôi, Hòa Bình: Xã Kim Lập; Xã Nam Thượng; Xã Sào Báy
Xã Hợp Lý|Huyện Lập Thạch, Vĩnh Phúc: Xã Quang Sơn; Xã Ngọc Mỹ; Xã Hợp Lý
Xã Khả Cửu|Huyện Thanh Sơn, Phú Thọ: Xã Khả Cửu; Xã Đông Cửu; Xã Thượng Cửu
Xã Kim Bôi|Huyện Kim Bôi, Hòa Bình: Thị trấn Bo; Xã Vĩnh Đồng; Xã Kim Bôi
Phường Kỳ Sơn|Thành phố Hòa Bình, Hòa Bình: Phường Kỳ Sơn; Xã Mông Hóa; Xã Độc Lập
Xã Lai Đồng|Huyện Tân Sơn, Phú Thọ: Xã Kiệt Sơn; Xã Đồng Sơn; Xã Lai Đồng; Xã Tân Sơn
Xã Liên Châu|Huyện Yên Lạc, Vĩnh Phúc: Xã Liên Châu; Xã Đại Tự; Xã Hồng Châu
Xã Liên Hòa|Huyện Lập Thạch, Vĩnh Phúc: Thị trấn Hoa Sơn; Xã Liên Hòa; Xã Bàn Giản
Xã Liên Minh|Huyện Thanh Ba, Phú Thọ: Xã Đỗ Sơn; Xã Đỗ Xuyên; Xã Lương Lỗ
Xã Liên Sơn|Huyện Lương Sơn, Hòa Bình: Xã Cao Sơn*; Xã Cư Yên; Xã Liên Sơn
Xã Long Cốc|Huyện Tân Sơn, Phú Thọ: Xã Long Cốc; Xã Tam Thanh; Xã Vinh Tiền
Xã Lâm Thao|Huyện Lâm Thao, Phú Thọ: Thị trấn Lâm Thao; Thị trấn Hùng Sơn; Xã Thạch Sơn
Xã Lương Sơn|Huyện Lương Sơn, Hòa Bình: Thị trấn Lương Sơn; Xã Lâm Sơn; Xã Hòa Sơn; Xã Tân Vinh; Xã Nhuận Trạch; Xã Cao Sơn*
Xã Lạc Lương|Huyện Yên Thủy, Hòa Bình: Xã Lạc Sỹ; Xã Lạc Lương; Xã Bảo Hiệu; Xã Đa Phúc
Xã Lạc Sơn|Huyện Lạc Sơn, Hòa Bình: Thị trấn Vụ Bản; Xã Hương Nhượng; Xã Vũ Bình
Xã Lạc Thủy|Huyện Lạc Thủy, Hòa Bình: Thị trấn Chi Nê; Xã Khoan Dụ; Xã Đồng Tâm; Xã Yên Bồng
Xã Lập Thạch|Huyện Lập Thạch, Vĩnh Phúc: Thị trấn Lập Thạch; Xã Xuân Hòa; Xã Vân Trục; Xã Tử Du
Xã Mai Châu|Huyện Mai Châu, Hòa Bình: Thị trấn Mai Châu; Xã Đồng Tân*; Xã Tòng Đậu; Xã Nà Phòn; Xã Thành Sơn
Xã Mai Hạ|Huyện Mai Châu, Hòa Bình: Xã Chiềng Châu; Xã Mai Hạ; Xã Vạn Mai
Xã Minh Hòa|Huyện Yên Lập, Phú Thọ: Xã Minh Hòa; Xã Ngọc Lập; Xã Ngọc Đồng
Xã Minh Đài|Huyện Tân Sơn, Phú Thọ: Xã Mỹ Thuận; Xã Minh Đài; Xã Văn Luông
Xã Mường Bi|Huyện Tân Lạc, Hòa Bình: Xã Phú Cường; Xã Mỹ Hòa; Xã Phong Phú
Xã Mường Hoa|Huyện Tân Lạc, Hòa Bình: Xã Suối Hoa; Xã Phú Vinh
Xã Mường Thàng|Huyện Cao Phong, Hòa Bình: Xã Tây Phong; Xã Dũng Phong; Xã Nam Phong; Xã Thạch Yên
Xã Mường Vang|Huyện Lạc Sơn, Hòa Bình: Xã Quý Hòa; Xã Tuân Đạo; Xã Tân Lập
Xã Mường Động|Huyện Kim Bôi, Hòa Bình: Xã Tú Sơn; Xã Vĩnh Tiến; Xã Đông Bắc; Xã Hợp Tiến
Xã Nguyệt Đức|Huyện Yên Lạc, Vĩnh Phúc: Xã Văn Tiến; Xã Nguyệt Đức; Xã Trung Kiên; Xã Trung Hà
Xã Ngọc Sơn|Huyện Lạc Sơn, Hòa Bình: Xã Ngọc Sơn; Xã Tự Do; Xã Ngọc Lâu
Xã Nhân Nghĩa|Huyện Lạc Sơn, Hòa Bình: Xã Mỹ Thành; Xã Văn Nghĩa; Xã Nhân Nghĩa
Phường Nông Trang|Thành phố Việt Trì, Phú Thọ: Phường Nông Trang; Xã Thụy Vân; Phường Minh Phương
Xã Nật Sơn|Huyện Kim Bôi, Hòa Bình: Xã Đú Sáng; Xã Hùng Sơn; Xã Bình Sơn; Xã Xuân Thủy
Phường Phong Châu|Thị xã Phú Thọ, Phú Thọ: Phường Phong Châu; Xã Phú Hộ; Xã Hà Thạch
Xã Phù Ninh|Huyện Phù Ninh, Phú Thọ: Thị trấn Phong Châu; Xã Phú Lộc; Xã Phú Nham; Xã Phù Ninh
Xã Phùng Nguyên|Huyện Lâm Thao, Phú Thọ: Xã Sơn Vi; Xã Phùng Nguyên; Xã Tứ Xã
Xã Phú Khê|Huyện Cẩm Khê, Phú Thọ: Xã Phú Khê; Xã Hương Lung
Xã Phú Mỹ|Huyện Phù Ninh, Phú Thọ: Xã Phú Mỹ; Xã Lệ Mỹ; Xã Liên Hoa
Phường Phú Thọ|Thị xã Phú Thọ, Phú Thọ: Phường Hùng Vương; Xã Hà Lộc; Xã Văn Lung
Phường Phúc Yên|Thành phố Phúc Yên, Vĩnh Phúc: Phường Hùng Vương; Phường Hai Bà Trưng; Phường Phúc Thắng; Phường Nam Viêm; Phường Tiền Châu
Xã Pà Cò|Huyện Mai Châu, Hòa Bình: Xã Pà Cò; Xã Hang Kia; Xã Đồng Tân*; Xã Cun Pheo
Xã Quy Đức|Huyện Đà Bắc, Hòa Bình: Xã Đoàn Kết; Xã Đồng Ruộng; Xã Trung Thành; Xã Yên Hòa
Xã Quyết Thắng|Huyện Lạc Sơn, Hòa Bình: Xã Quyết Thắng; Xã Định Cư; Xã Chí Đạo
Xã Quảng Yên|Huyện Thanh Ba, Phú Thọ: Xã Đông Lĩnh; Xã Đại An; Xã Quảng Yên
Xã Sông Lô|Huyện Sông Lô, Vĩnh Phúc: Xã Yên Thạch; Xã Đồng Thịnh; Xã Tứ Yên; Xã Đức Bác
Xã Sơn Lương|Huyện Yên Lập, Phú Thọ: Xã Mỹ Lung; Xã Mỹ Lương; Xã Lương Sơn
Xã Sơn Đông|Huyện Lập Thạch, Vĩnh Phúc: Xã Tây Sơn; Xã Sơn Đông|Huyện Sông Lô, Vĩnh Phúc: Xã Cao Phong
Xã Tam Dương|Huyện Tam Dương, Vĩnh Phúc: Thị trấn Hợp Hòa; Thị trấn Kim Long; Xã Hướng Đạo; Xã Đạo Tú
Xã Tam Dương Bắc|Huyện Tam Dương, Vĩnh Phúc: Xã Hoàng Hoa; Xã Đồng Tĩnh|Huyện Tam Đảo, Vĩnh Phúc: Xã Tam Quan
Xã Tam Hồng|Huyện Yên Lạc, Vĩnh Phúc: Thị trấn Tam Hồng; Xã Yên Đồng; Xã Yên Phương
Xã Tam Nông|Huyện Tam Nông, Phú Thọ: Thị trấn Hưng Hóa; Xã Hương Nộn; Xã Dân Quyền
Xã Tam Sơn|Huyện Sông Lô, Vĩnh Phúc: Xã Đồng Quế; Xã Tân Lập; Thị trấn Tam Sơn
Xã Tam Đảo|Huyện Tam Đảo, Vĩnh Phúc: Thị trấn Tam Đảo; Thị trấn Hợp Châu; Xã Hồ Sơn; Xã Minh Quang
Xã Thanh Ba|Huyện Thanh Ba, Phú Thọ: Thị trấn Thanh Ba; Xã Vân Lĩnh; Xã Hanh Cù; Xã Đồng Xuân
Phường Thanh Miếu|Thành phố Việt Trì, Phú Thọ: Phường Tiên Cát; Phường Thọ Sơn; Phường Thanh Miếu; Phường Bạch Hạc; Xã Sông Lô
Xã Thanh Sơn|Huyện Thanh Sơn, Phú Thọ: Thị trấn Thanh Sơn; Xã Sơn Hùng; Xã Giáp Lai; Xã Thục Luyện; Xã Thạch Khoán
Xã Thanh Thủy|Huyện Thanh Thủy, Phú Thọ: Thị trấn Thanh Thủy; Xã Sơn Thủy; Xã Bảo Yên; Xã Đoan Hạ
Xã Thu Cúc|Huyện Tân Sơn, Phú Thọ: Xã Thu Cúc
Xã Thung Nai|Huyện Cao Phong, Hòa Bình: Xã Bình Thanh; Xã Thung Nai; Xã Bắc Phong
Xã Thái Hòa|Huyện Lập Thạch, Vĩnh Phúc: Xã Bắc Bình; Xã Thái Hòa; Xã Liễn Sơn
Xã Thượng Cốc|Huyện Lạc Sơn, Hòa Bình: Xã Miền Đồi; Xã Văn Sơn; Xã Thượng Cốc
Xã Thượng Long|Huyện Yên Lập, Phú Thọ: Xã Nga Hoàng; Xã Thượng Long; Xã Phúc Khánh
Xã Thịnh Minh|Thành phố Hòa Bình, Hòa Bình: Xã Thịnh Minh; Xã Hợp Thành; Xã Quang Tiến
Xã Thọ Văn|Huyện Tam Nông, Phú Thọ: Xã Tề Lễ; Xã Thọ Văn; Xã Dị Nậu
Phường Thống Nhất|Thành phố Hòa Bình, Hòa Bình: Phường Thái Bình; Phường Dân Chủ; Phường Thống Nhất|Huyện Đà Bắc, Hòa Bình: Xã Vầy Nưa*
Xã Thổ Tang|Huyện Vĩnh Tường, Vĩnh Phúc: Thị trấn Thổ Tang; Xã Thượng Trưng; Xã Tuân Chính
Xã Tiên Lương|Huyện Cẩm Khê, Phú Thọ: Xã Tiên Lương; Xã Minh Thắng; Xã Phượng Vĩ
Xã Tiên Lữ|Huyện Lập Thạch, Vĩnh Phúc: Xã Xuân Lôi; Xã Đồng Ích; Xã Tiên Lữ; Xã Văn Quán
Xã Tiền Phong|Huyện Đà Bắc, Hòa Bình: Xã Tiền Phong; Xã Vầy Nưa*
Xã Toàn Thắng|Huyện Tân Lạc, Hòa Bình: Xã Nhân Mỹ; Xã Lỗ Sơn; Xã Gia Mô
Xã Trung Sơn|Huyện Yên Lập, Phú Thọ: Xã Trung Sơn
Xã Trạm Thản|Huyện Phù Ninh, Phú Thọ: Xã Trạm Thản; Xã Trung Giáp; Xã Tiên Phú
Xã Tu Vũ|Huyện Thanh Thủy, Phú Thọ: Xã Đồng Trung; Xã Hoàng Xá; Xã Tu Vũ
Phường Tân Hòa|Thành phố Hòa Bình, Hòa Bình: Phường Tân Hòa; Xã Yên Mông; Xã Hòa Bình
Xã Tân Lạc|Huyện Tân Lạc, Hòa Bình: Thị trấn Mãn Đức; Xã Tử Nê; Xã Thanh Hối; Xã Ngọc Mỹ; Xã Đông Lai
Xã Tân Mai|Huyện Mai Châu, Hòa Bình: Xã Tân Thành; Xã Sơn Thủy
Xã Tân Pheo|Huyện Đà Bắc, Hòa Bình: Xã Giáp Đắt; Xã Tân Pheo; Xã Đồng Chum
Xã Tân Sơn|Huyện Tân Sơn, Phú Thọ: Xã Thạch Kiệt; Xã Thu Ngạc; Thị trấn Tân Phú
Xã Tây Cốc|Huyện Đoan Hùng, Phú Thọ: Xã Phú Lâm; Xã Tây Cốc; Xã Ca Đình
Xã Tề Lỗ|Huyện Yên Lạc, Vĩnh Phúc: Xã Đồng Văn; Xã Trung Nguyên; Xã Tề Lỗ
Phường Việt Trì|Thành phố Việt Trì, Phú Thọ: Phường Dữu Lâu; Phường Tân Dân; Phường Gia Cẩm; Xã Trưng Vương; Phường Minh Nông
Xã Vân Bán|Huyện Cẩm Khê, Phú Thọ: Xã Tùng Khê; Xã Tam Sơn; Xã Văn Bán
Phường Vân Phú|Thành phố Việt Trì, Phú Thọ: Phường Vân Phú; Xã Phượng Lâu; Xã Kim Đức; Xã Hùng Lô
Xã Vân Sơn|Huyện Tân Lạc, Hòa Bình: Xã Quyết Chiến; Xã Vân Sơn; Xã Ngổ Luông
Xã Võ Miếu|Huyện Thanh Sơn, Phú Thọ: Xã Địch Quả; Xã Võ Miếu; Xã Cự Thắng
Xã Văn Lang|Huyện Hạ Hòa, Phú Thọ: Xã Bằng Giã; Xã Vô Tranh; Xã Văn Lang; Xã Minh Côi
Xã Văn Miếu|Huyện Thanh Sơn, Phú Thọ: Xã Văn Miếu; Xã Tân Minh; Xã Tân Lập
Xã Vĩnh An|Huyện Vĩnh Tường, Vĩnh Phúc: Xã Kim Xá; Xã Yên Bình; Xã Chấn Hưng
Xã Vĩnh Chân|Huyện Hạ Hòa, Phú Thọ: Xã Lang Sơn; Xã Yên Luật; Xã Vĩnh Chân
Xã Vĩnh Hưng|Huyện Vĩnh Tường, Vĩnh Phúc: Xã Nghĩa Hưng; Xã Yên Lập; Xã Đại Đồng
Xã Vĩnh Phú|Huyện Vĩnh Tường, Vĩnh Phúc: Xã Ngũ Kiên; Xã An Nhân; Xã Vĩnh Thịnh; Xã Vĩnh Phú
Phường Vĩnh Phúc|Thành phố Vĩnh Yên, Vĩnh Phúc: Phường Liên Bảo; Phường Đống Đa; Phường Ngô Quyền; Phường Định Trung; Phường Khai Quang
Xã Vĩnh Thành|Huyện Vĩnh Tường, Vĩnh Phúc: Xã Sao Đại Việt; Xã Lũng Hòa; Xã Tân Phú
Xã Vĩnh Tường|Huyện Vĩnh Tường, Vĩnh Phúc: Thị trấn Vĩnh Tường; Xã Lương Điền; Xã Vũ Di; Thị trấn Tứ Trưng
Phường Vĩnh Yên|Thành phố Vĩnh Yên, Vĩnh Phúc: Phường Tích Sơn; Phường Hội Hợp; Phường Đồng Tâm; Xã Thanh Trù
Xã Vạn Xuân|Huyện Tam Nông, Phú Thọ: Xã Lam Sơn; Xã Vạn Xuân; Xã Quang Húc
Phường Xuân Hòa|Thành phố Phúc Yên, Vĩnh Phúc: Phường Xuân Hòa; Phường Đồng Xuân; Xã Ngọc Thanh; Xã Cao Minh
Xã Xuân Lãng|Huyện Bình Xuyên, Vĩnh Phúc: Thị trấn Đạo Đức; Xã Tân Phong; Thị trấn Thanh Lãng; Xã Phú Xuân
Xã Xuân Lũng|Huyện Lâm Thao, Phú Thọ: Xã Tiên Kiên; Xã Xuân Lũng; Xã Xuân Huy
Xã Xuân Viên|Huyện Yên Lập, Phú Thọ: Xã Xuân An; Xã Xuân Viên; Xã Xuân Thủy
Xã Xuân Đài|Huyện Tân Sơn, Phú Thọ: Xã Xuân Đài; Xã Xuân Sơn; Xã Kim Thượng
Xã Yên Kỳ|Huyện Hạ Hòa, Phú Thọ: Xã Phương Viên; Xã Hương Xạ; Xã Yên Kỳ
Xã Yên Lãng|Huyện Sông Lô, Vĩnh Phúc: Xã Lãng Công; Xã Quang Yên
Xã Yên Lạc|Huyện Yên Lạc, Vĩnh Phúc: Thị trấn Yên Lạc; Xã Đồng Cương; Xã Bình Định
Xã Yên Lập|Huyện Yên Lập, Phú Thọ: Thị trấn Yên Lập; Xã Hưng Long; Xã Đồng Lạc; Xã Đồng Thịnh
Xã Yên Phú|Huyện Lạc Sơn, Hòa Bình: Xã Xuất Hóa; Xã Yên Phú; Xã Bình Hẻm
Xã Yên Sơn|Huyện Thanh Sơn, Phú Thọ: Xã Lương Nha; Xã Yên Sơn; Xã Tinh Nhuệ
Xã Yên Thủy|Huyện Yên Thủy, Hòa Bình: Thị trấn Hàng Trạm; Xã Lạc Thịnh; Xã Phú Lai
Xã Yên Trị|Huyện Yên Thủy, Hòa Bình: Xã Hữu Lợi; Xã Đoàn Kết; Xã Yên Trị; Xã Ngọc Lương
Phường Âu Cơ|Thị xã Phú Thọ, Phú Thọ: Phường Âu Cơ; Xã Thanh Minh; Phường Thanh Vinh
Xã Đan Thượng|Huyện Hạ Hòa, Phú Thọ: Xã Đại Phạm; Xã Đan Thượng; Xã Hà Lương; Xã Tứ Hiệp
Xã Đoan Hùng|Huyện Đoan Hùng, Phú Thọ: Thị trấn Đoan Hùng; Xã Ngọc Quan; Xã Hợp Nhất
Xã Đà Bắc|Huyện Đà Bắc, Hòa Bình: Thị trấn Đà Bắc; Xã Tú Lý; Xã Toàn Sơn; Xã Hiền Lương
Xã Đào Xá|Huyện Thanh Thủy, Phú Thọ: Xã Đào Xá; Xã Thạch Đồng; Xã Xuân Lộc; Xã Tân Phương
Xã Đông Thành|Huyện Thanh Ba, Phú Thọ: Xã Võ Lao; Xã Khải Xuân; Xã Đông Thành
Xã Đại Đình|Huyện Tam Đảo, Vĩnh Phúc: Xã Bồ Lý; Thị trấn Đại Đình
Xã Đại Đồng|Huyện Lạc Sơn, Hòa Bình: Xã Yên Nghiệp; Xã Tân Mỹ; Xã Ân Nghĩa
Xã Đạo Trù|Huyện Tam Đảo, Vĩnh Phúc: Xã Đạo Trù; Xã Yên Dương
Xã Đồng Lương|Huyện Cẩm Khê, Phú Thọ: Xã Yên Dưỡng; Xã Điêu Lương; Xã Đồng Lương
Xã Đức Nhàn|Huyện Đà Bắc, Hòa Bình: Xã Nánh Nghê; Xã Mường Chiềng
''',
    'Quảng Ngãi': '''
Xã An Phú|Thành phố Quảng Ngãi, Quảng Ngãi: Xã Nghĩa Dũng; Xã Nghĩa Dõng; Xã Nghĩa Hà; Xã An Phú
Xã Ba Dinh|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Dinh; Xã Ba Giang
Xã Ba Gia|Huyện Sơn Tịnh, Quảng Ngãi: Xã Tịnh Trà; Xã Tịnh Hiệp; Xã Tịnh Bắc
Xã Ba Tô|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Tô; Xã Ba Lế; Xã Ba Nam
Xã Ba Tơ|Huyện Ba Tơ, Quảng Ngãi: Thị trấn Ba Tơ; Xã Ba Cung; Xã Ba Bích
Xã Ba Vinh|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Điền; Xã Ba Vinh
Xã Ba Vì|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Ngạc; Xã Ba Tiêu; Xã Ba Vì
Xã Ba Xa|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Xa
Xã Ba Động|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Thành; Xã Ba Động; Xã Ba Liên
Xã Bình Chương|Huyện Bình Sơn, Quảng Ngãi: Xã Bình Chương; Xã Bình Mỹ
Xã Bình Minh|Huyện Bình Sơn, Quảng Ngãi: Xã Bình Khương; Xã Bình An; Xã Bình Minh
Xã Bình Sơn|Huyện Bình Sơn, Quảng Ngãi: Thị trấn Châu Ổ; Xã Bình Thạnh; Xã Bình Chánh; Xã Bình Nguyên; Xã Bình Dương; Xã Bình Trung; Xã Bình Long
Xã Bờ Y|Huyện Ngọc Hồi, Kon Tum: Thị trấn Plei Kần; Xã Đăk Xú; Xã Pờ Y
Xã Cà Đam|Huyện Trà Bồng, Quảng Ngãi: Xã Trà Tân; Xã Trà Bùi*
Phường Cẩm Thành|Thành phố Quảng Ngãi, Quảng Ngãi: Phường Nghĩa Chánh; Phường Trần Hưng Đạo; Phường Nguyễn Nghiêm; Phường Chánh Lộ
Xã Dục Nông|Huyện Ngọc Hồi, Kon Tum: Xã Đăk Ang; Xã Đăk Dục; Xã Đăk Nông
Xã Ia Chim|Thành phố Kon Tum, Kon Tum: Xã Ia Chim; Xã Đăk Năng; Xã Đoàn Kết
Xã Ia Tơi|Huyện Ia H'Drai, Kon Tum: Xã Ia Dom; Xã Ia Tơi
Xã Ia Đal|Huyện Ia H'Drai, Kon Tum: Xã Ia Đal
Xã Khánh Cường|Thị xã Đức Phổ, Quảng Ngãi: Xã Phổ Cường; Xã Phổ Khánh
Xã Kon Braih|Huyện Kon Rẫy, Kon Tum: Xã Đăk Ruồng; Xã Đăk Tờ Re; Xã Tân Lập
Xã Kon Plông|Huyện Kon Plông, Kon Tum: Xã Ngọc Tem; Xã Pờ Ê; Xã Hiếu
Phường Kon Tum|Thành phố Kon Tum, Kon Tum: Phường Quang Trung; Phường Quyết Thắng; Phường Trường Chinh; Phường Thắng Lợi; Phường Thống Nhất
Xã Kon Đào|Huyện Đắk Tô, Kon Tum: Xã Đăk Trăm; Xã Văn Lem; Xã Kon Đào
Xã Long Phụng|Huyện Mộ Đức, Quảng Ngãi: Xã Thắng Lợi; Xã Đức Nhuận; Xã Đức Hiệp
Xã Lân Phong|Huyện Mộ Đức, Quảng Ngãi: Xã Đức Phong; Xã Đức Lân
Đặc khu Lý Sơn|Huyện Lý Sơn, Quảng Ngãi: Huyện Lý Sơn
Xã Minh Long|Huyện Minh Long, Quảng Ngãi: Xã Thanh An; Xã Long Môn; Xã Long Hiệp
Xã Mô Rai|Huyện Sa Thầy, Kon Tum: Xã Mô Rai
Xã Măng Bút|Huyện Kon Plông, Kon Tum: Xã Đăk Nên; Xã Đăk Ring; Xã Măng Bút
Xã Măng Ri|Huyện Tu Mơ Rông, Kon Tum: Xã Ngọk Lây; Xã Măng Ri; Xã Ngọk Yêu; Xã Tê Xăng; Xã Văn Xuôi
Xã Măng Đen|Huyện Kon Plông, Kon Tum: Xã Đăk Tăng; Xã Măng Cành; Thị trấn Măng Đen
Xã Mỏ Cày|Huyện Mộ Đức, Quảng Ngãi: Xã Đức Chánh; Xã Đức Minh; Xã Đức Thạnh
Xã Mộ Đức|Huyện Mộ Đức, Quảng Ngãi: Thị trấn Mộ Đức; Xã Đức Hòa; Xã Đức Tân; Xã Đức Phú
Xã Nghĩa Giang|Huyện Tư Nghĩa, Quảng Ngãi: Xã Nghĩa Thuận; Xã Nghĩa Kỳ; Xã Nghĩa Điền
Xã Nghĩa Hành|Huyện Nghĩa Hành, Quảng Ngãi: Thị trấn Chợ Chùa; Xã Hành Thuận; Xã Hành Trung
Phường Nghĩa Lộ|Thành phố Quảng Ngãi, Quảng Ngãi: Phường Lê Hồng Phong; Phường Trần Phú; Phường Quảng Phú; Phường Nghĩa Lộ
Xã Nguyễn Nghiêm|Thị xã Đức Phổ, Quảng Ngãi: Xã Phổ Phong; Xã Phổ Nhơn
Xã Ngọc Linh|Huyện Đắk Glei, Kon Tum: Xã Mường Hoong; Xã Ngọc Linh
Xã Ngọk Bay|Thành phố Kon Tum, Kon Tum: Xã Kroong; Xã Ngọk Bay; Xã Vinh Quang
Xã Ngọk Réo|Huyện Đăk Hà, Kon Tum: Xã Ngọk Wang; Xã Ngọk Réo
Xã Ngọk Tụ|Huyện Đắk Tô, Kon Tum: Xã Đăk Rơ Nga; Xã Ngọk Tụ
Xã Phước Giang|Huyện Nghĩa Hành, Quảng Ngãi: Xã Hành Dũng; Xã Hành Nhân; Xã Hành Minh
Xã Rờ Kơi|Huyện Sa Thầy, Kon Tum: Xã Rờ Kơi
Xã Sa Bình|Huyện Sa Thầy, Kon Tum: Xã Hơ Moong; Xã Sa Nghĩa; Xã Sa Bình
Phường Sa Huỳnh|Thị xã Đức Phổ, Quảng Ngãi: Phường Phổ Thạnh; Xã Phổ Châu
Xã Sa Loong|Huyện Ngọc Hồi, Kon Tum: Xã Đăk Kan; Xã Sa Loong
Xã Sa Thầy|Huyện Sa Thầy, Kon Tum: Thị trấn Sa Thầy; Xã Sa Nhơn; Xã Sa Sơn
Xã Sơn Hà|Huyện Sơn Hà, Quảng Ngãi: Thị trấn Di Lăng; Xã Sơn Bao; Xã Sơn Thượng
Xã Sơn Hạ|Huyện Sơn Hà, Quảng Ngãi: Xã Sơn Hạ; Xã Sơn Thành; Xã Sơn Nham
Xã Sơn Kỳ|Huyện Sơn Hà, Quảng Ngãi: Xã Sơn Kỳ; Xã Sơn Ba
Xã Sơn Linh|Huyện Sơn Hà, Quảng Ngãi: Xã Sơn Linh; Xã Sơn Giang; Xã Sơn Cao
Xã Sơn Mai|Huyện Minh Long, Quảng Ngãi: Xã Long Sơn; Xã Long Mai
Xã Sơn Thủy|Huyện Sơn Hà, Quảng Ngãi: Xã Sơn Trung; Xã Sơn Hải; Xã Sơn Thủy
Xã Sơn Tây|Huyện Sơn Tây, Quảng Ngãi: Xã Sơn Tân; Xã Sơn Dung; Xã Sơn Long
Xã Sơn Tây Hạ|Huyện Sơn Tây, Quảng Ngãi: Xã Sơn Màu; Xã Sơn Tinh; Xã Sơn Lập
Xã Sơn Tây Thượng|Huyện Sơn Tây, Quảng Ngãi: Xã Sơn Bua; Xã Sơn Mùa; Xã Sơn Liên
Xã Sơn Tịnh|Huyện Sơn Tịnh, Quảng Ngãi: Xã Tịnh Bình; Xã Tịnh Sơn; Thị trấn Tịnh Hà
Xã Thanh Bồng|Huyện Trà Bồng, Quảng Ngãi: Xã Trà Hiệp; Xã Trà Lâm; Xã Trà Thanh
Xã Thiện Tín|Huyện Nghĩa Hành, Quảng Ngãi: Xã Hành Thiện; Xã Hành Tín Tây; Xã Hành Tín Đông
Xã Thọ Phong|Huyện Sơn Tịnh, Quảng Ngãi: Xã Tịnh Thọ; Xã Tịnh Phong
Xã Trà Bồng|Huyện Trà Bồng, Quảng Ngãi: Thị trấn Trà Xuân; Xã Trà Thủy; Xã Trà Sơn
Phường Trà Câu|Thị xã Đức Phổ, Quảng Ngãi: Xã Phổ An; Xã Phổ Thuận; Phường Phổ Văn; Phường Phổ Quang
Xã Trà Giang|Huyện Tư Nghĩa, Quảng Ngãi: Xã Nghĩa Lâm; Xã Nghĩa Thắng; Xã Nghĩa Sơn
Phường Trương Quang Trọng|Thành phố Quảng Ngãi, Quảng Ngãi: Phường Trương Quang Trọng; Xã Tịnh Ấn Đông; Xã Tịnh Ấn Tây; Xã Tịnh An
Xã Trường Giang|Huyện Sơn Tịnh, Quảng Ngãi: Xã Tịnh Đông; Xã Tịnh Giang; Xã Tịnh Minh
Xã Tu Mơ Rông|Huyện Tu Mơ Rông, Kon Tum: Xã Tu Mơ Rông; Xã Đăk Hà
Xã Tây Trà|Huyện Trà Bồng, Quảng Ngãi: Xã Sơn Trà; Xã Trà Phong; Xã Trà Xinh
Xã Tây Trà Bồng|Huyện Trà Bồng, Quảng Ngãi: Xã Trà Bùi*; Xã Hương Trà; Xã Trà Tây
Xã Tư Nghĩa|Huyện Tư Nghĩa, Quảng Ngãi: Thị trấn La Hà; Xã Nghĩa Hòa; Xã Nghĩa Thương; Xã Nghĩa Trung
Xã Tịnh Khê|Thành phố Quảng Ngãi, Quảng Ngãi: Xã Tịnh Kỳ; Xã Tịnh Thiện; Xã Tịnh Châu; Xã Tịnh Khê; Xã Tịnh Long
Xã Vạn Tường|Huyện Bình Sơn, Quảng Ngãi: Xã Bình Thuận; Xã Bình Đông; Xã Bình Trị; Xã Bình Hải; Xã Bình Phước; Xã Bình Hòa
Xã Vệ Giang|Huyện Tư Nghĩa, Quảng Ngãi: Thị trấn Sông Vệ; Xã Nghĩa Hiệp; Xã Nghĩa Phương
Xã Xốp|Huyện Đắk Glei, Kon Tum: Xã Đăk Choong; Xã Xốp
Xã Ya Ly|Huyện Sa Thầy, Kon Tum: Xã Ya Xiêr; Xã Ya Tăng; Xã Ya ly
Xã Đình Cương|Huyện Nghĩa Hành, Quảng Ngãi: Xã Hành Đức; Xã Hành Phước; Xã Hành Thịnh
Xã Đông Sơn|Thành phố Quảng Ngãi, Quảng Ngãi: Xã Tịnh Hòa|Huyện Bình Sơn, Quảng Ngãi: Xã Bình Thanh; Xã Bình Hiệp; Xã Bình Tân Phú; Xã Bình Châu
Xã Đông Trà Bồng|Huyện Trà Bồng, Quảng Ngãi: Xã Trà Giang; Xã Trà Bình; Xã Trà Phú
Phường Đăk Bla|Thành phố Kon Tum, Kon Tum: Phường Lê Lợi; Phường Nguyễn Trãi; Phường Trần Hưng Đạo
Phường Đăk Cấm|Thành phố Kon Tum, Kon Tum: Phường Duy Tân; Phường Ngô Mây; Xã Đăk Cấm
Xã Đăk Hà|Huyện Đăk Hà, Kon Tum: Thị trấn Đăk Hà; Xã Hà Mòn; Xã Đăk La
Xã Đăk Kôi|Huyện Kon Rẫy, Kon Tum: Xã Đăk Kôi; Xã Đăk Tơ Lung
Xã Đăk Long|Huyện Đắk Glei, Kon Tum: Xã Đăk Long
Xã Đăk Mar|Huyện Đăk Hà, Kon Tum: Xã Đăk Hring; Xã Đăk Mar
Xã Đăk Môn|Huyện Đắk Glei, Kon Tum: Xã Đăk Kroong; Xã Đăk Môn
Xã Đăk Plô|Huyện Đắk Glei, Kon Tum: Xã Đăk Blô; Xã Đăk Man; Xã Đăk Nhoong
Xã Đăk Pxi|Huyện Đăk Hà, Kon Tum: Xã Đăk Pxi; Xã Đăk Long
Xã Đăk Pék|Huyện Đắk Glei, Kon Tum: Thị trấn Đăk Glei; Xã Đăk Pék
Xã Đăk Rve|Huyện Kon Rẫy, Kon Tum: Thị trấn Đăk Rve; Xã Đăk Pne
Xã Đăk Rơ Wa|Thành phố Kon Tum, Kon Tum: Xã Đăk Blà; Xã Chư Hreng; Xã Đăk Rơ Wa; Xã Hòa Bình
Xã Đăk Sao|Huyện Tu Mơ Rông, Kon Tum: Xã Đăk Na; Xã Đăk Sao
Xã Đăk Tô|Huyện Đắk Tô, Kon Tum: Thị trấn Đăk Tô; Xã Tân Cảnh; Xã Diên Bình; Xã Pô Kô
Xã Đăk Tờ Kan|Huyện Tu Mơ Rông, Kon Tum: Xã Đăk Rơ Ông; Xã Đăk Tờ Kan
Xã Đăk Ui|Huyện Đăk Hà, Kon Tum: Xã Đăk Ui; Xã Đăk Ngọk
Xã Đặng Thùy Trâm|Huyện Ba Tơ, Quảng Ngãi: Xã Ba Khâm; Xã Ba Trang
Phường Đức Phổ|Thị xã Đức Phổ, Quảng Ngãi: Phường Nguyễn Nghiêm; Phường Phổ Ninh; Phường Phổ Minh; Phường Phổ Vinh; Phường Phổ Hòa
''',
    'Quảng Ninh': '''
Phường An Sinh|Thành phố Đông Triều, Quảng Ninh: Xã An Sinh; Xã Việt Dân; Phường Bình Dương; Phường Đức Chính*
Xã Ba Chẽ|Huyện Tiên Yên, Quảng Ninh: Xã Hải Lạng*|Huyện Ba Chẽ, Quảng Ninh: Thị trấn Ba Chẽ; Xã Thanh Sơn; Xã Nam Sơn; Xã Đồn Đạc
Phường Bãi Cháy|Thành phố Hạ Long, Quảng Ninh: Phường Bãi Cháy; Phường Hùng Thắng
Phường Bình Khê|Thành phố Đông Triều, Quảng Ninh: Xã Tràng Lương; Phường Bình Khê; Phường Tràng An
Xã Bình Liêu|Huyện Bình Liêu, Quảng Ninh: Thị trấn Bình Liêu; Xã Vô Ngại*; Xã Húc Động
Phường Cao Xanh|Thành phố Hạ Long, Quảng Ninh: Phường Hà Khánh; Phường Cao Xanh
Xã Cái Chiên|Huyện Hải Hà, Quảng Ninh: Xã Cái Chiên
Đặc khu Cô Tô|Huyện Cô Tô, Quảng Ninh: Thị trấn Cô Tô; Xã Đồng Tiến; Xã Thanh Lân
Phường Cẩm Phả|Thành phố Cẩm Phả, Quảng Ninh: Phường Cẩm Đông; Phường Cẩm Tây; Phường Cẩm Thành; Phường Cẩm Trung; Phường Cẩm Bình
Phường Cửa Ông|Thành phố Cẩm Phả, Quảng Ninh: Phường Cửa Ông; Phường Cẩm Sơn; Phường Cẩm Phú; Phường Cẩm Thịnh
Phường Hiệp Hòa|Thị xã Quảng Yên, Quảng Ninh: Xã Sông Khoai; Xã Hiệp Hòa; Phường Cộng Hòa
Phường Hoàng Quế|Thành phố Đông Triều, Quảng Ninh: Xã Hồng Thái Tây; Xã Hồng Thái Đông; Phường Hoàng Quế; Phường Yên Đức
Phường Hoành Bồ|Thành phố Hạ Long, Quảng Ninh: Phường Hoành Bồ; Xã Đồng Lâm*; Xã Sơn Dương; Xã Lê Lợi
Xã Hoành Mô|Huyện Bình Liêu, Quảng Ninh: Xã Hoành Mô; Xã Đồng Văn
Phường Hà An|Thị xã Quảng Yên, Quảng Ninh: Xã Hoàng Tân; Phường Tân An; Phường Hà An; Xã Liên Hòa*
Phường Hà Lầm|Thành phố Hạ Long, Quảng Ninh: Phường Hà Trung; Phường Hà Lầm; Phường Cao Thắng
Phường Hà Tu|Thành phố Hạ Long, Quảng Ninh: Phường Hà Phong; Phường Hà Tu
Phường Hạ Long|Thành phố Hạ Long, Quảng Ninh: Phường Hồng Hải; Phường Hồng Hà
Xã Hải Hòa|Thành phố Cẩm Phả, Quảng Ninh: Xã Hải Hòa*|Huyện Tiên Yên, Quảng Ninh: Xã Hải Lạng*
Xã Hải Lạng|Thành phố Cẩm Phả, Quảng Ninh: Xã Hải Hòa*|Huyện Tiên Yên, Quảng Ninh: Xã Hải Lạng*; Xã Đồng Rui
Xã Hải Ninh|Thành phố Móng Cái, Quảng Ninh: Xã Hải Tiến; Xã Quảng Nghĩa
Xã Hải Sơn|Thành phố Móng Cái, Quảng Ninh: Xã Hải Sơn; Xã Bắc Sơn
Phường Hồng Gai|Thành phố Hạ Long, Quảng Ninh: Phường Trần Hưng Đạo; Phường Hồng Gai; Phường Bạch Đằng
Xã Kỳ Thượng|Thành phố Hạ Long, Quảng Ninh: Xã Kỳ Thượng|Huyện Ba Chẽ, Quảng Ninh: Xã Thanh Lâm; Xã Đạp Thanh
Phường Liên Hòa|Thị xã Quảng Yên, Quảng Ninh: Phường Phong Hải; Xã Liên Hòa*; Xã Liên Vị; Xã Tiền Phong
Xã Lương Minh|Thành phố Hạ Long, Quảng Ninh: Xã Đồng Sơn|Huyện Ba Chẽ, Quảng Ninh: Xã Lương Minh
Xã Lục Hồn|Huyện Bình Liêu, Quảng Ninh: Xã Đồng Tâm; Xã Lục Hồn
Phường Móng Cái 1|Thành phố Móng Cái, Quảng Ninh: Phường Trần Phú; Phường Trà Cổ; Phường Hải Hòa; Xã Hải Xuân; Phường Bình Ngọc
Phường Móng Cái 2|Thành phố Móng Cái, Quảng Ninh: Phường Ka Long; Phường Ninh Dương; Xã Vạn Ninh
Phường Móng Cái 3|Thành phố Móng Cái, Quảng Ninh: Xã Hải Đông; Phường Hải Yên
Phường Mông Dương|Thành phố Cẩm Phả, Quảng Ninh: Phường Mông Dương; Xã Dương Huy
Phường Mạo Khê|Thành phố Đông Triều, Quảng Ninh: Phường Mạo Khê; Phường Xuân Sơn; Phường Yên Thọ; Phường Kim Sơn
Phường Phong Cốc|Thị xã Quảng Yên, Quảng Ninh: Phường Nam Hòa; Xã Cẩm La; Phường Yên Hải; Phường Phong Cốc
Phường Quang Hanh|Thành phố Cẩm Phả, Quảng Ninh: Phường Quang Hanh; Phường Cẩm Thủy; Phường Cẩm Thạch
Xã Quảng Hà|Huyện Hải Hà, Quảng Ninh: Thị trấn Quảng Hà; Xã Quảng Minh; Xã Quảng Chính; Xã Quảng Long*; Xã Quảng Phong
Xã Quảng La|Thành phố Hạ Long, Quảng Ninh: Xã Tân Dân; Xã Dân Chủ; Xã Quảng La; Xã Bằng Cả
Xã Quảng Tân|Huyện Đầm Hà, Quảng Ninh: Xã Quảng Lâm; Xã Quảng An; Xã Dực Yên; Xã Quảng Tân
Phường Quảng Yên|Thị xã Quảng Yên, Quảng Ninh: Phường Quảng Yên; Xã Tiền An; Phường Yên Giang
Xã Quảng Đức|Huyện Hải Hà, Quảng Ninh: Xã Quảng Đức; Xã Quảng Thành; Xã Quảng Thịnh
Xã Thống Nhất|Thành phố Hạ Long, Quảng Ninh: Xã Đồng Lâm*; Xã Hòa Bình; Xã Vũ Oai; Xã Thống Nhất
Xã Tiên Yên|Huyện Bình Liêu, Quảng Ninh: Xã Vô Ngại*|Huyện Tiên Yên, Quảng Ninh: Thị trấn Tiên Yên; Xã Đại Dực*; Xã Phong Dụ; Xã Đông Ngũ*; Xã Yên Than*; Xã Tiên Lãng
Phường Tuần Châu|Thành phố Hạ Long, Quảng Ninh: Phường Hà Khẩu*; Phường Tuần Châu; Phường Đại Yên
Phường Uông Bí|Thành phố Uông Bí, Quảng Ninh: Phường Thanh Sơn; Phường Quang Trung; Phường Trưng Vương*; Phường Yên Thanh
Phường Việt Hưng|Thành phố Hạ Long, Quảng Ninh: Phường Hà Khẩu*; Phường Giếng Đáy; Phường Việt Hưng
Phường Vàng Danh|Thành phố Uông Bí, Quảng Ninh: Phường Vàng Danh; Phường Bắc Sơn; Phường Trưng Vương*; Phường Nam Khê
Đặc khu Vân Đồn|Huyện Vân Đồn, Quảng Ninh: Thị trấn Cái Rồng; Xã Đài Xuyên; Xã Bình Dân; Xã Vạn Yên; Xã Minh Châu; Xã Đoàn Kết; Xã Hạ Long; Xã Đông Xá; Xã Bản Sen; Xã Thắng Lợi; Xã Quan Lạn; Xã Ngọc Vừng
Xã Vĩnh Thực|Thành phố Móng Cái, Quảng Ninh: Xã Vĩnh Trung; Xã Vĩnh Thực
Phường Yên Tử|Thành phố Uông Bí, Quảng Ninh: Xã Thượng Yên Công; Phường Phương Đông; Phường Phương Nam
Xã Điền Xá|Huyện Tiên Yên, Quảng Ninh: Xã Hà Lâu; Xã Điền Xá; Xã Yên Than*
Phường Đông Mai|Thị xã Quảng Yên, Quảng Ninh: Phường Đông Mai; Phường Minh Thành
Xã Đông Ngũ|Huyện Tiên Yên, Quảng Ninh: Xã Đại Dực*; Xã Đông Ngũ*; Xã Đông Hải
Phường Đông Triều|Thành phố Đông Triều, Quảng Ninh: Phường Đức Chính*; Xã Nguyễn Huệ; Phường Thủy An; Phường Hồng Phong; Phường Hưng Đạo
Xã Đường Hoa|Huyện Hải Hà, Quảng Ninh: Xã Quảng Sơn; Xã Quảng Long*; Xã Đường Hoa
Xã Đầm Hà|Huyện Đầm Hà, Quảng Ninh: Thị trấn Đầm Hà; Xã Tân Bình; Xã Đầm Hà; Xã Tân Lập; Xã Đại Bình
''',
    'Quảng Trị': '''
Xã A Dơi|Huyện Hướng Hóa, Quảng Trị: Xã Ba Tầng; Xã A Dơi; Xã Xy
Xã Ba Lòng|Huyện Đa Krông, Quảng Trị: Xã Triệu Nguyên; Xã Ba Lòng
Phường Ba Đồn|Thị xã Ba Đồn, Quảng Bình: Phường Ba Đồn; Phường Quảng Long; Phường Quảng Phong; Xã Quảng Hải
Phường Bắc Gianh|Thị xã Ba Đồn, Quảng Bình: Phường Quảng Thọ; Phường Quảng Thuận; Phường Quảng Phúc
Xã Bắc Trạch|Huyện Bố Trạch, Quảng Bình: Xã Hạ Mỹ; Xã Bắc Trạch; Xã Thanh Trạch; Xã Liên Trạch
Xã Bến Hải|Huyện Gio Linh, Quảng Trị: Xã Trung Giang; Xã Trung Hải; Xã Trung Sơn
Xã Bến Quan|Huyện Vĩnh Linh, Quảng Trị: Thị trấn Bến Quan; Xã Vĩnh Khê; Xã Vĩnh Hà; Xã Vĩnh Ô
Xã Bố Trạch|Huyện Bố Trạch, Quảng Bình: Xã Cự Nẫm; Xã Hưng Trạch; Xã Vạn Trạch; Xã Phú Định
Xã Cam Hồng|Huyện Lệ Thủy, Quảng Bình: Xã Hồng Thủy; Xã Ngư Thủy Bắc; Xã Thanh Thủy; Xã Cam Thủy
Xã Cam Lộ|Huyện Cam Lộ, Quảng Trị: Thị trấn Cam Lộ; Xã Cam Thành; Xã Cam Chính; Xã Cam Nghĩa
Đặc khu Cồn Cỏ|Huyện Cồn Cỏ, Quảng Trị: Huyện Cồn Cỏ
Xã Cồn Tiên|Huyện Gio Linh, Quảng Trị: Xã Gio An; Xã Linh Trường; Xã Gio Sơn; Xã Hải Thái
Xã Cửa Tùng|Huyện Vĩnh Linh, Quảng Trị: Xã Kim Thạch; Xã Hiền Thành; Thị trấn Cửa Tùng; Xã Vĩnh Giang
Xã Cửa Việt|Huyện Gio Linh, Quảng Trị: Thị trấn Cửa Việt; Xã Gio Hải; Xã Gio Mai
Xã Diên Sanh|Huyện Hải Lăng, Quảng Trị: Thị trấn Diên Sanh; Xã Hải Định; Xã Hải Trường
Xã Dân Hóa|Huyện Minh Hóa, Quảng Bình: Xã Dân Hóa; Xã Trọng Hóa
Xã Gio Linh|Huyện Gio Linh, Quảng Trị: Thị trấn Gio Linh; Xã Phong Bình; Xã Gio Mỹ; Xã Gio Quang
Xã Hiếu Giang|Huyện Cam Lộ, Quảng Trị: Xã Cam Tuyền; Xã Thanh An; Xã Cam Thủy; Xã Cam Hiếu
Xã Hoàn Lão|Huyện Bố Trạch, Quảng Bình: Thị trấn Hoàn Lão; Xã Trung Trạch; Xã Tây Trạch; Xã Hòa Trạch; Xã Đại Trạch
Xã Hòa Trạch|Huyện Quảng Trạch, Quảng Bình: Xã Quảng Châu; Xã Quảng Tùng; Xã Cảnh Dương
Xã Hướng Hiệp|Huyện Đa Krông, Quảng Trị: Thị trấn Krông Klang; Xã Mò Ó; Xã Hướng Hiệp
Xã Hướng Lập|Huyện Hướng Hóa, Quảng Trị: Xã Hướng Lập; Xã Hướng Việt
Xã Hướng Phùng|Huyện Hướng Hóa, Quảng Trị: Xã Hướng Phùng; Xã Hướng Sơn; Xã Hướng Linh
Xã Hải Lăng|Huyện Hải Lăng, Quảng Trị: Xã Hải Phú; Xã Hải Thượng; Xã Hải Lâm
Xã Khe Sanh|Huyện Hướng Hóa, Quảng Trị: Thị trấn Khe Sanh; Xã Tân Hợp; Xã Hướng Tân; Xã Húc
Xã Kim Ngân|Huyện Lệ Thủy, Quảng Bình: Xã Ngân Thủy; Xã Kim Thủy; Xã Lâm Thủy
Xã Kim Phú|Huyện Minh Hóa, Quảng Bình: Xã Minh Hóa; Xã Tân Hóa; Xã Trung Hóa; Xã Thượng Hóa
Xã Kim Điền|Huyện Minh Hóa, Quảng Bình: Xã Hóa Hợp; Xã Hóa Sơn
Xã La Lay|Huyện Đa Krông, Quảng Trị: Xã A Bung; Xã A Ngo
Xã Lao Bảo|Huyện Hướng Hóa, Quảng Trị: Thị trấn Lao Bảo; Xã Tân Thành; Xã Tân Long
Xã Lìa|Huyện Hướng Hóa, Quảng Trị: Xã Thuận; Xã Thanh; Xã Lìa
Xã Lệ Ninh|Huyện Lệ Thủy, Quảng Bình: Thị trấn Nông trường Lệ Ninh; Xã Hoa Thủy; Xã Sơn Thủy
Xã Lệ Thủy|Huyện Lệ Thủy, Quảng Bình: Thị trấn Kiến Giang; Xã An Thủy; Xã Phong Thủy; Xã Lộc Thủy; Xã Liên Thủy; Xã Xuân Thủy
Xã Minh Hóa|Huyện Minh Hóa, Quảng Bình: Thị trấn Quy Đạt; Xã Hồng Hóa; Xã Xuân Hóa; Xã Yên Hóa
Xã Mỹ Thủy|Huyện Hải Lăng, Quảng Trị: Xã Hải An; Xã Hải Dương; Xã Hải Khê
Xã Nam Ba Đồn|Thị xã Ba Đồn, Quảng Bình: Xã Quảng Tiên; Xã Quảng Trung; Xã Quảng Tân; Xã Quảng Sơn; Xã Quảng Thủy
Xã Nam Cửa Việt|Huyện Triệu Phong, Quảng Trị: Xã Triệu Tân; Xã Triệu Phước; Xã Triệu Trạch
Xã Nam Gianh|Thị xã Ba Đồn, Quảng Bình: Xã Quảng Lộc; Xã Quảng Văn; Xã Quảng Hòa; Xã Quảng Minh
Xã Nam Hải Lăng|Huyện Hải Lăng, Quảng Trị: Xã Hải Phong; Xã Hải Sơn; Xã Hải Chánh
Xã Nam Trạch|Huyện Bố Trạch, Quảng Bình: Thị trấn Nông trường Việt Trung; Xã Nhân Trạch; Xã Lý Nam
Phường Nam Đông Hà|Thành phố Đông Hà, Quảng Trị: Phường Đông Lễ; Phường 2; Phường 5; Phường Đông Lương
Xã Ninh Châu|Huyện Quảng Ninh, Quảng Bình: Xã Hải Ninh; Xã Duy Ninh; Xã Gia Ninh; Xã Tân Ninh
Xã Phong Nha|Huyện Bố Trạch, Quảng Bình: Xã Xuân Trạch; Xã Lâm Trạch; Xã Phúc Trạch; Thị trấn Phong Nha
Xã Phú Trạch|Huyện Quảng Trạch, Quảng Bình: Xã Quảng Hợp; Xã Quảng Kim; Xã Quảng Đông; Xã Quảng Phú
Xã Quảng Ninh|Huyện Quảng Ninh, Quảng Bình: Thị trấn Quán Hàu; Xã Vĩnh Ninh; Xã Võ Ninh; Xã Hàm Ninh
Xã Quảng Trạch|Huyện Quảng Trạch, Quảng Bình: Xã Quảng Hưng; Xã Quảng Xuân; Xã Quảng Phương
Phường Quảng Trị|Thị xã Quảng Trị, Quảng Trị: Phường 1; Phường An Đôn; Phường 2; Phường 3; Xã Hải Lệ
Xã Sen Ngư|Huyện Lệ Thủy, Quảng Bình: Xã Hưng Thủy; Xã Ngư Thủy; Xã Sen Thủy
Xã Thượng Trạch|Huyện Bố Trạch, Quảng Bình: Xã Thượng Trạch; Xã Tân Trạch
Xã Triệu Bình|Huyện Triệu Phong, Quảng Trị: Xã Triệu Độ; Xã Triệu Thuận; Xã Triệu Đại; Xã Triệu Hòa
Xã Triệu Cơ|Huyện Triệu Phong, Quảng Trị: Xã Triệu Cơ; Xã Triệu Tài; Xã Triệu Trung
Xã Triệu Phong|Huyện Triệu Phong, Quảng Trị: Thị Trấn Ái Tử; Xã Triệu Thượng; Xã Triệu Thành
Xã Trung Thuần|Huyện Quảng Trạch, Quảng Bình: Xã Quảng Thạch; Xã Quảng Lưu; Xã Quảng Tiến
Xã Trường Ninh|Huyện Quảng Ninh, Quảng Bình: Xã Hiền Ninh; Xã Xuân Ninh; Xã An Ninh; Xã Vạn Ninh
Xã Trường Phú|Huyện Lệ Thủy, Quảng Bình: Xã Phú Thủy; Xã Mai Thủy; Xã Trường Thủy
Xã Trường Sơn|Huyện Quảng Ninh, Quảng Bình: Xã Trường Sơn; Xã Trường Xuân
Xã Tuyên Bình|Huyện Tuyên Hóa, Quảng Bình: Xã Ngư Hóa; Xã Phong Hóa; Xã Mai Hóa
Xã Tuyên Hóa|Huyện Tuyên Hóa, Quảng Bình: Xã Tiến Hóa; Xã Châu Hóa; Xã Cao Quảng; Xã Văn Hóa
Xã Tuyên Lâm|Huyện Tuyên Hóa, Quảng Bình: Xã Thanh Hóa; Xã Lâm Hóa
Xã Tuyên Phú|Huyện Tuyên Hóa, Quảng Bình: Xã Đồng Hóa; Xã Thạch Hóa; Xã Đức Hóa
Xã Tuyên Sơn|Huyện Tuyên Hóa, Quảng Bình: Xã Hương Hóa; Xã Thanh Thạch
Xã Tà Rụt|Huyện Đa Krông, Quảng Trị: Xã Húc Nghì; Xã A Vao; Xã Tà Rụt
Xã Tân Gianh|Huyện Quảng Trạch, Quảng Bình: Xã Liên Trường; Xã Phù Cảnh; Xã Quảng Thanh
Xã Tân Lập|Huyện Hướng Hóa, Quảng Trị: Xã Tân Lập; Xã Tân Liên; Xã Hướng Lộc
Xã Tân Mỹ|Huyện Lệ Thủy, Quảng Bình: Xã Dương Thủy; Xã Tân Thủy; Xã Mỹ Thủy; Xã Thái Thủy
Xã Tân Thành|Huyện Minh Hóa, Quảng Bình: Xã Tân Thành
Xã Vĩnh Hoàng|Huyện Vĩnh Linh, Quảng Trị: Xã Vĩnh Thái; Xã Vĩnh Tú; Xã Trung Nam; Xã Vĩnh Hòa
Xã Vĩnh Linh|Huyện Vĩnh Linh, Quảng Trị: Thị trấn Hồ Xá; Xã Vĩnh Chấp; Xã Vĩnh Long
Xã Vĩnh Thủy|Huyện Vĩnh Linh, Quảng Trị: Xã Vĩnh Thủy; Xã Vĩnh Lâm; Xã Vĩnh Sơn
Xã Vĩnh Định|Huyện Hải Lăng, Quảng Trị: Xã Hải Bình; Xã Hải Quy; Xã Hải Hưng
Xã Ái Tử|Huyện Triệu Phong, Quảng Trị: Xã Triệu Long; Xã Triệu Ái; Xã Triệu Giang
Xã Đakrông|Huyện Đa Krông, Quảng Trị: Xã Đakrông; Xã Ba Nang; Xã Tà Long
Phường Đông Hà|Thành phố Đông Hà, Quảng Trị: Phường Đông Giang; Phường 1; Phường Đông Thanh; Phường 4; Phường 3
Xã Đông Trạch|Huyện Bố Trạch, Quảng Bình: Xã Hải Phú; Xã Sơn Lộc; Xã Đồng Trạch; Xã Đức Trạch
Phường Đồng Hới|Thành Phố Đồng Hới, Quảng Bình: Phường Hải Thành; Phường Đồng Phú; Phường Nam Lý; Phường Đồng Hải; Phường Phú Hải; Phường Đức Ninh Đông; Xã Bảo Ninh; Xã Đức Ninh
Xã Đồng Lê|Huyện Tuyên Hóa, Quảng Bình: Thị trấn Đồng Lê; Xã Kim Hóa; Xã Thuận Hóa; Xã Lê Hóa; Xã Sơn Hóa
Phường Đồng Sơn|Thành Phố Đồng Hới, Quảng Bình: Phường Đồng Sơn; Phường Bắc Nghĩa; Xã Nghĩa Ninh; Xã Thuận Đức
Phường Đồng Thuận|Thành Phố Đồng Hới, Quảng Bình: Phường Bắc Lý; Xã Quang Phú; Xã Lộc Ninh
''',
    'Sơn La': '''
Xã Bình Thuận|Huyện Thuận Châu, Sơn La: Xã Phổng Lái; Xã Chiềng Pha
Xã Bó Sinh|Huyện Sông Mã, Sơn La: Xã Bó Sinh; Xã Pú Bẩu; Xã Chiềng En
Xã Bắc Yên|Huyện Bắc Yên, Sơn La: Thị trấn Bắc Yên; Xã Phiêng Ban; Xã Song Pe; Xã Hồng Ngài
Phường Chiềng An|Thành phố Sơn La, Sơn La: Xã Chiềng Đen; Xã Chiềng Xôm; Phường Chiềng An
Phường Chiềng Cơi|Thành phố Sơn La, Sơn La: Xã Chiềng Cọ; Phường Chiềng Cơi; Xã Hua La
Xã Chiềng Hoa|Huyện Mường La, Sơn La: Xã Chiềng Ân; Xã Chiềng Công; Xã Chiềng Hoa
Xã Chiềng Hặc|Huyện Yên Châu, Sơn La: Xã Chiềng Hặc; Xã Mường Lựm; Xã Tú Nang
Xã Chiềng Khoong|Huyện Sông Mã, Sơn La: Xã Chiềng Khoong; Xã Mường Cai
Xã Chiềng Khương|Huyện Sông Mã, Sơn La: Xã Mường Sai; Xã Chiềng Khương
Xã Chiềng La|Huyện Thuận Châu, Sơn La: Xã Chiềng La; Xã Chiềng Ngàm; Xã Nong Lay; Xã Tông Cọ
Xã Chiềng Lao|Huyện Mường La, Sơn La: Xã Nậm Giôn; Xã Chiềng Lao; Xã Hua Trai
Xã Chiềng Mai|Huyện Mai Sơn, Sơn La: Xã Chiềng Ban; Xã Chiềng Mai; Xã Chiềng Dong; Xã Chiềng Kheo; Xã Chiềng Ve
Xã Chiềng Mung|Huyện Mai Sơn, Sơn La: Xã Mường Bằng; Xã Chiềng Mung; Xã Mường Bon
Phường Chiềng Sinh|Thành phố Sơn La, Sơn La: Xã Chiềng Ngần; Phường Chiềng Sinh
Xã Chiềng Sung|Huyện Mai Sơn, Sơn La: Xã Chiềng Sung; Xã Chiềng Chăn
Xã Chiềng Sơ|Huyện Sông Mã, Sơn La: Xã Yên Hưng; Xã Chiềng Sơ
Xã Chiềng Sơn|Thị xã Mộc Châu, Sơn La: Xã Chiềng Sơn|Huyện Vân Hồ, Sơn La: Xã Chiềng Xuân
Xã Chiềng Sại|Huyện Bắc Yên, Sơn La: Xã Phiêng Côn; Xã Chiềng Sại
Xã Co Mạ|Huyện Thuận Châu, Sơn La: Xã Co Mạ; Xã Co Tòng; Xã Pá Lông
Xã Gia Phù|Huyện Phù Yên, Sơn La: Xã Gia Phù; Xã Tường Phù; Xã Suối Bau; Xã Sập Xa
Xã Huổi Một|Huyện Sông Mã, Sơn La: Xã Nậm Mằn; Xã Huổi Một
Xã Kim Bon|Huyện Phù Yên, Sơn La: Xã Kim Bon; Xã Đá Đỏ
Xã Long Hẹ|Huyện Thuận Châu, Sơn La: Xã é Tòng; Xã Long Hẹ
Xã Lóng Phiêng|Huyện Yên Châu, Sơn La: Xã Lóng Phiêng; Xã Chiềng Tương
Xã Lóng Sập|Thị xã Mộc Châu, Sơn La: Xã Chiềng Khừa; Xã Lóng Sập
Xã Mai Sơn|Huyện Mai Sơn, Sơn La: Thị trấn Hát Lót; Xã Hát Lót; Xã Cò Nòi
Xã Muổi Nọi|Huyện Thuận Châu, Sơn La: Xã Bon Phặng; Xã Muổi Nọi; Xã Bản Lầm
Xã Mường Bang|Huyện Phù Yên, Sơn La: Xã Mường Lang; Xã Mường Do; Xã Mường Bang
Xã Mường Bám|Huyện Thuận Châu, Sơn La: Xã Mường Bám
Xã Mường Bú|Huyện Mường La, Sơn La: Xã Tạ Bú; Xã Mường Bú; Xã Mường Chùm
Xã Mường Chanh|Huyện Mai Sơn, Sơn La: Xã Mường Chanh; Xã Chiềng Chung
Xã Mường Chiên|Huyện Quỳnh Nhai, Sơn La: Xã Mường Chiên; Xã Cà Nàng; Xã Chiềng Khay
Xã Mường Cơi|Huyện Phù Yên, Sơn La: Xã Mường Thải; Xã Mường Cơi; Xã Tân Lang
Xã Mường Giôn|Huyện Quỳnh Nhai, Sơn La: Xã Mường Giôn; Xã Pá Ma Pha Khinh
Xã Mường Hung|Huyện Sông Mã, Sơn La: Xã Chiềng Cang; Xã Mường Hung
Xã Mường Khiêng|Huyện Thuận Châu, Sơn La: Xã Liệp Tè; Xã Mường Khiêng; Xã Bó Mười
Xã Mường La|Huyện Mường La, Sơn La: Thị trấn Ít Ong; Xã Mường Trai; Xã Nậm Păm; Xã Chiềng Muôn; Xã Pi Toong; Xã Chiềng San
Xã Mường Lèo|Huyện Sốp Cộp, Sơn La: Xã Mường Lèo
Xã Mường Lạn|Huyện Sốp Cộp, Sơn La: Xã Mường Lạn
Xã Mường Lầm|Huyện Sông Mã, Sơn La: Xã Mường Lầm; Xã Đứa Mòn
Xã Mường Sại|Huyện Quỳnh Nhai, Sơn La: Xã Mường Sại; Xã Nặm Ét
Xã Mường É|Huyện Thuận Châu, Sơn La: Xã Mường é; Xã Phổng Lập
Phường Mộc Châu|Thị xã Mộc Châu, Sơn La: Phường Mộc Lỵ; Xã Chiềng Hắc; Phường Mường Sang
Phường Mộc Sơn|Thị xã Mộc Châu, Sơn La: Phường Mộc Sơn; Phường Đông Sang
Xã Ngọc Chiến|Huyện Mường La, Sơn La: Xã Ngọc Chiến
Xã Nậm Lầu|Huyện Thuận Châu, Sơn La: Xã Chiềng Bôm; Xã Púng Tra; Xã Nậm Lầu
Xã Nậm Ty|Huyện Sông Mã, Sơn La: Xã Chiềng Phung; Xã Nậm Ty
Xã Phiêng Cằm|Huyện Mai Sơn, Sơn La: Xã Chiềng Nơi; Xã Phiêng Cằm
Xã Phiêng Khoài|Huyện Yên Châu, Sơn La: Xã Phiêng Khoài
Xã Phiêng Pằn|Huyện Mai Sơn, Sơn La: Xã Chiềng Lương; Xã Phiêng Pằn; Xã Nà Ớt
Xã Phù Yên|Huyện Phù Yên, Sơn La: Thị trấn Quang Huy; Xã Huy Thượng; Xã Huy Hạ; Xã Huy Tân; Xã Huy Tường
Xã Púng Bánh|Huyện Sốp Cộp, Sơn La: Xã Sam Kha; Xã Púng Bánh; Xã Dồm Cang
Xã Pắc Ngà|Huyện Bắc Yên, Sơn La: Xã Pắc Ngà; Xã Chim Vàn
Xã Quỳnh Nhai|Huyện Quỳnh Nhai, Sơn La: Xã Chiềng Ơn; Thị trấn Mường Giàng; Xã Chiềng Bằng; Xã Chiềng Khoang
Xã Song Khủa|Huyện Vân Hồ, Sơn La: Xã Song Khủa; Xã Liên Hòa; Xã Mường Tè; Xã Quang Minh
Xã Suối Tọ|Huyện Phù Yên, Sơn La: Xã Suối Tọ
Xã Sông Mã|Huyện Sông Mã, Sơn La: Thị trấn Sông Mã; Xã Nà Nghịu
Xã Sốp Cộp|Huyện Sốp Cộp, Sơn La: Xã Sốp Cộp; Xã Nậm Lạnh; Xã Mường Và
Xã Thuận Châu|Huyện Thuận Châu, Sơn La: Thị trấn Thuận Châu; Xã Phổng Ly; Xã Thôm Mòn; Xã Tông Lạnh; Xã Chiềng Pấc
Phường Thảo Nguyên|Thị xã Mộc Châu, Sơn La: Phường Thảo Nguyên; Phường Cờ Đỏ
Xã Tà Hộc|Huyện Mai Sơn, Sơn La: Xã Nà Bó; Xã Tà Hộc
Xã Tà Xùa|Huyện Bắc Yên, Sơn La: Xã Tà Xùa; Xã Háng Đồng; Xã Làng Chếu
Xã Tân Phong|Huyện Phù Yên, Sơn La: Xã Tân Phong; Xã Nam Phong; Xã Bắc Phong
Xã Tân Yên|Thị xã Mộc Châu, Sơn La: Xã Tân Yên
Phường Tô Hiệu|Thành phố Sơn La, Sơn La: Phường Chiềng Lề; Phường Tô Hiệu; Phường Quyết Thắng; Phường Quyết Tâm
Xã Tô Múa|Huyện Vân Hồ, Sơn La: Xã Suối Bàng; Xã Tô Múa; Xã Chiềng Khoa
Xã Tường Hạ|Huyện Phù Yên, Sơn La: Xã Tường Thượng; Xã Tường Tiến; Xã Tường Phong; Xã Tường Hạ
Xã Tạ Khoa|Huyện Bắc Yên, Sơn La: Xã Mường Khoa; Xã Tạ Khoa; Xã Hua Nhàn
Xã Vân Hồ|Huyện Vân Hồ, Sơn La: Xã Mường Men; Xã Vân Hồ; Xã Lóng Luông; Xã Chiềng Yên
Phường Vân Sơn|Thị xã Mộc Châu, Sơn La: Phường Bình Minh; Phường Vân Sơn
Xã Xuân Nha|Huyện Vân Hồ, Sơn La: Xã Xuân Nha; Xã Tân Xuân
Xã Xím Vàng|Huyện Bắc Yên, Sơn La: Xã Hang Chú; Xã Xím Vàng
Xã Yên Châu|Huyện Yên Châu, Sơn La: Xã Chiềng Đông; Xã Sặp Vạt; Xã Chiềng Sàng; Xã Chiềng Pằn; Thị trấn Yên Châu; Xã Chiềng Khoi
Xã Yên Sơn|Huyện Yên Châu, Sơn La: Xã Chiềng On; Xã Yên Sơn
Xã Đoàn Kết|Thị xã Mộc Châu, Sơn La: Xã Đoàn Kết; Xã Chiềng Chung
''',
    'Thanh Hóa': '''
Xã An Nông|Huyện Triệu Sơn, Thanh Hóa: Xã An Nông; Xã Tiến Nông; Xã Khuyến Nông; Xã Nông Trường
Xã Ba Đình|Huyện Nga Sơn, Thanh Hóa: Xã Ba Đình; Xã Nga Vịnh; Xã Nga Thiện; Xã Nga Trường
Xã Biện Thượng|Huyện Vĩnh Lộc, Thanh Hóa: Xã Vĩnh Hùng; Xã Minh Tân; Xã Vĩnh Thịnh; Xã Vĩnh An
Xã Bá Thước|Huyện Bá Thước, Thanh Hóa: Thị trấn Cành Nàng; Xã Hạ Trung; Xã Ban Công
Xã Bát Mọt|Huyện Thường Xuân, Thanh Hóa: Xã Bát Mọt
Phường Bỉm Sơn|Thị xã Bỉm Sơn, Thanh Hóa: Phường Ba Đình; Phường Lam Sơn; Phường Đông Sơn|Huyện Hà Trung, Thanh Hóa: Xã Hà Vinh
Xã Các Sơn|Thị xã Nghi Sơn, Thanh Hóa: Xã Anh Sơn; Xã Các Sơn
Xã Công Chính|Huyện Như Thanh, Thanh Hóa: Xã Thanh Tân*|Huyện Nông Cống, Thanh Hóa: Xã Công Liêm; Xã Công Chính; Xã Yên Mỹ
Xã Cẩm Thạch|Huyện Cẩm Thủy, Thanh Hóa: Xã Cẩm Thành; Xã Cẩm Thạch; Xã Cẩm Liên; Xã Cẩm Bình
Xã Cẩm Thủy|Huyện Cẩm Thủy, Thanh Hóa: Thị trấn Phong Sơn; Xã Cẩm Ngọc
Xã Cẩm Tân|Huyện Cẩm Thủy, Thanh Hóa: Xã Cẩm Long; Xã Cẩm Tân; Xã Cẩm Phú
Xã Cẩm Tú|Huyện Cẩm Thủy, Thanh Hóa: Xã Cẩm Quý; Xã Cẩm Lương; Xã Cẩm Giang; Xã Cẩm Tú
Xã Cẩm Vân|Huyện Cẩm Thủy, Thanh Hóa: Xã Cẩm Châu; Xã Cẩm Tâm; Xã Cẩm Yên; Xã Cẩm Vân
Xã Cổ Lũng|Huyện Bá Thước, Thanh Hóa: Xã Lũng Cao; Xã Cổ Lũng
Xã Giao An|Huyện Lang Chánh, Thanh Hóa: Xã Giao An; Xã Giao Thiện
Xã Hiền Kiệt|Huyện Quan Hóa, Thanh Hóa: Xã Hiền Chung; Xã Hiền Kiệt
Xã Hoa Lộc|Huyện Hậu Lộc, Thanh Hóa: Xã Xuân Lộc; Xã Hoa Lộc; Xã Liên Lộc; Xã Quang Lộc; Xã Phú Lộc; Xã Hòa Lộc
Xã Hoạt Giang|Huyện Hà Trung, Thanh Hóa: Thị trấn Hà Trung*; Xã Hoạt Giang; Xã Yên Dương; Xã Hà Bình*
Xã Hoằng Châu|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Thắng; Xã Hoằng Phong; Xã Hoằng Lưu; Xã Hoằng Châu
Xã Hoằng Giang|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Xuân; Xã Hoằng Giang; Xã Hoằng Quỳ; Xã Hoằng Hợp
Xã Hoằng Hóa|Huyện Hoằng Hóa, Thanh Hóa: Thị trấn Bút Sơn; Xã Hoằng Đức; Xã Hoằng Hà; Xã Hoằng Đạt; Xã Hoằng Đạo; Xã Hoằng Đồng
Xã Hoằng Lộc|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Thái; Xã Hoằng Thịnh; Xã Hoằng Thành; Xã Hoằng Lộc; Xã Hoằng Trạch; Xã Hoằng Tân
Xã Hoằng Phú|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Phú; Xã Hoằng Kim; Xã Hoằng Trung; Xã Hoằng Quý
Xã Hoằng Sơn|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Trinh; Xã Hoằng Sơn; Xã Hoằng Cát; Xã Hoằng Xuyên
Xã Hoằng Thanh|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Ngọc; Xã Hoằng Đông; Xã Hoằng Thanh; Xã Hoằng Phụ
Xã Hoằng Tiến|Huyện Hoằng Hóa, Thanh Hóa: Xã Hoằng Yến; Xã Hoằng Tiến; Xã Hoằng Hải; Xã Hoằng Trường
Xã Hà Long|Huyện Hà Trung, Thanh Hóa: Thị trấn Hà Long; Xã Hà Bắc; Xã Hà Giang
Xã Hà Trung|Huyện Hà Trung, Thanh Hóa: Thị trấn Hà Trung*; Xã Hà Ngọc; Xã Yến Sơn; Xã Hà Đông; Xã Hà Bình*
Phường Hàm Rồng|Thành phố Thanh Hóa, Thanh Hóa: Phường Hàm Rồng; Phường Đông Thọ*; Phường Nam Ngạn; Phường Đông Cương; Phường Thiệu Dương
Xã Hóa Quỳ|Huyện Như Xuân, Thanh Hóa: Xã Hóa Quỳ; Xã Bình Lương
Phường Hạc Thành|Thành phố Thanh Hóa, Thanh Hóa: Phường Đông Thọ*; Phường Trường Thi; Phường Điện Biên; Phường Phú Sơn; Phường Lam Sơn; Phường Ba Đình; Phường Ngọc Trạo; Phường Đông Vệ; Phường Đông Sơn; Phường Đông Hương; Phường Đông Hải; Phường An Hưng*
Phường Hải Bình|Thị xã Nghi Sơn, Thanh Hóa: Phường Hải Bình; Phường Tĩnh Hải; Phường Mai Lâm
Phường Hải Lĩnh|Thị xã Nghi Sơn, Thanh Hóa: Phường Hải Lĩnh; Xã Định Hải; Phường Ninh Hải
Xã Hậu Lộc|Huyện Hậu Lộc, Thanh Hóa: Thị trấn Hậu Lộc; Xã Lộc Sơn; Xã Mỹ Lộc; Xã Thuần Lộc
Xã Hồ Vương|Huyện Nga Sơn, Thanh Hóa: Xã Nga Giáp; Xã Nga Hải; Xã Nga Thành; Xã Nga Liên
Xã Hồi Xuân|Huyện Quan Hóa, Thanh Hóa: Thị trấn Hồi Xuân; Xã Phú Nghiêm
Xã Hợp Tiến|Huyện Triệu Sơn, Thanh Hóa: Xã Hợp Lý; Xã Hợp Tiến; Xã Hợp Thành; Xã Triệu Thành; Xã Hợp Thắng
Xã Kim Tân|Huyện Thạch Thành, Thanh Hóa: Thị trấn Kim Tân; Xã Thạch Định; Xã Thành Trực; Xã Thành Thọ; Xã Thành Tiến; Xã Thành Hưng
Xã Kiên Thọ|Huyện Ngọc Lặc, Thanh Hóa: Xã Phùng Minh; Xã Phúc Thịnh; Xã Kiên Thọ
Xã Lam Sơn|Huyện Thọ Xuân, Thanh Hóa: Xã Thọ Xương; Xã Xuân Bái; Thị trấn Lam Sơn
Xã Linh Sơn|Huyện Lang Chánh, Thanh Hóa: Xã Trí Nang; Thị trấn Lang Chánh
Xã Luận Thành|Huyện Thường Xuân, Thanh Hóa: Xã Xuân Cao; Xã Luận Thành; Xã Luận Khê*
Xã Lĩnh Toại|Huyện Hà Trung, Thanh Hóa: Xã Lĩnh Toại; Xã Thái Lai; Xã Hà Châu; Xã Hà Hải
Xã Lưu Vệ|Huyện Quảng Xương, Thanh Hóa: Thị trấn Tân Phong; Xã Quảng Đức; Xã Quảng Định
Xã Lương Sơn|Huyện Thường Xuân, Thanh Hóa: Xã Lương Sơn
Xã Minh Sơn|Huyện Ngọc Lặc, Thanh Hóa: Xã Lam Sơn; Xã Cao Ngọc; Xã Minh Tiến; Xã Minh Sơn
Xã Mường Chanh|Huyện Mường Lát, Thanh Hóa: Xã Mường Chanh
Xã Mường Lát|Huyện Mường Lát, Thanh Hóa: Thị trấn Mường Lát
Xã Mường Lý|Huyện Mường Lát, Thanh Hóa: Xã Mường Lý
Xã Mường Mìn|Huyện Quan Sơn, Thanh Hóa: Xã Mường Mìn
Xã Mậu Lâm|Huyện Như Thanh, Thanh Hóa: Xã Mậu Lâm; Xã Phú Nhuận
Xã Na Mèo|Huyện Quan Sơn, Thanh Hóa: Xã Na Mèo
Phường Nam Sầm Sơn|Thành phố Sầm Sơn, Thanh Hóa: Xã Quảng Minh; Xã Đại Hùng; Phường Quảng Vinh|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Giao
Xã Nam Xuân|Huyện Quan Hóa, Thanh Hóa: Xã Nam Tiến; Xã Nam Xuân
Xã Nga An|Huyện Nga Sơn, Thanh Hóa: Xã Nga An; Xã Nga Phú; Xã Nga Điền
Xã Nga Sơn|Huyện Nga Sơn, Thanh Hóa: Thị trấn Nga Sơn; Xã Nga Hiệp; Xã Nga Thanh; Xã Nga Yên; Xã Nga Thủy
Xã Nga Thắng|Huyện Nga Sơn, Thanh Hóa: Xã Nga Văn; Xã Nga Phượng; Xã Nga Thạch; Xã Nga Thắng
Phường Nghi Sơn|Thị xã Nghi Sơn, Thanh Hóa: Phường Hải Thượng; Xã Nghi Sơn; Xã Hải Hà
Phường Nguyệt Viên|Thành phố Thanh Hóa, Thanh Hóa: Phường Tào Xuyên; Phường Long Anh; Phường Hoằng Quang; Phường Hoằng Đại
Xã Nguyệt Ấn|Huyện Ngọc Lặc, Thanh Hóa: Xã Vân Am; Xã Phùng Giáo; Xã Nguyệt Ấn
Xã Ngọc Liên|Huyện Ngọc Lặc, Thanh Hóa: Xã Ngọc Liên; Xã Ngọc Sơn; Xã Lộc Thịnh; Xã Cao Thịnh; Xã Ngọc Trung
Xã Ngọc Lặc|Huyện Ngọc Lặc, Thanh Hóa: Thị trấn Ngọc Lặc; Xã Mỹ Tân; Xã Thúy Sơn
Phường Ngọc Sơn|Thị xã Nghi Sơn, Thanh Hóa: Phường Hải Châu; Xã Thanh Thủy; Xã Thanh Sơn; Phường Hải Ninh
Xã Ngọc Trạo|Huyện Thạch Thành, Thanh Hóa: Xã Thành Tâm; Xã Thành An; Xã Thành Long; Xã Ngọc Trạo
Xã Nhi Sơn|Huyện Mường Lát, Thanh Hóa: Xã Nhi Sơn
Xã Như Thanh|Huyện Như Thanh, Thanh Hóa: Thị trấn Bến Sung; Xã Xuân Khang; Xã Hải Long; Xã Yên Thọ*
Xã Như Xuân|Huyện Như Xuân, Thanh Hóa: Thị trấn Yên Cát; Xã Tân Bình
Xã Nông Cống|Huyện Nông Cống, Thanh Hóa: Thị trấn Nông Cống; Xã Minh Nghĩa; Xã Minh Khôi; Xã Vạn Hòa; Xã Vạn Thắng; Xã Vạn Thiện
Xã Phú Lệ|Huyện Quan Hóa, Thanh Hóa: Xã Phú Thanh; Xã Phú Lệ; Xã Phú Sơn
Xã Phú Xuân|Huyện Quan Hóa, Thanh Hóa: Xã Phú Xuân
Xã Pù Luông|Huyện Bá Thước, Thanh Hóa: Xã Thành Sơn; Xã Lũng Niêm; Xã Thành Lâm
Xã Pù Nhi|Huyện Mường Lát, Thanh Hóa: Xã Pù Nhi
Xã Quan Sơn|Huyện Quan Sơn, Thanh Hóa: Xã Trung Thượng; Thị trấn Sơn Lư*
Xã Quang Chiểu|Huyện Mường Lát, Thanh Hóa: Xã Quang Chiểu
Phường Quang Trung|Thị xã Bỉm Sơn, Thanh Hóa: Phường Bắc Sơn; Phường Ngọc Trạo; Phường Phú Sơn; Xã Quang Trung
Xã Quý Lương|Huyện Bá Thước, Thanh Hóa: Xã Lương Ngoại; Xã Lương Nội; Xã Lương Trung
Xã Quý Lộc|Huyện Yên Định, Thanh Hóa: Thị trấn Yên Lâm; Thị trấn Quý Lộc; Xã Yên Thọ
Xã Quảng Bình|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Bình; Xã Quảng Lưu; Xã Quảng Lộc; Xã Quảng Thái
Xã Quảng Chính|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Khê; Xã Quảng Trung; Xã Quảng Chính; Xã Quảng Trường
Xã Quảng Ngọc|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Hợp; Xã Quảng Văn; Xã Quảng Ngọc; Xã Quảng Phúc
Xã Quảng Ninh|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Nhân; Xã Quảng Ninh; Xã Quảng Hải
Phường Quảng Phú|Thành phố Thanh Hóa, Thanh Hóa: Phường Quảng Hưng; Phường Quảng Thành; Phường Quảng Thịnh; Phường Quảng Đông; Phường Quảng Cát; Phường Quảng Phú; Phường Quảng Tâm
Xã Quảng Yên|Huyện Quảng Xương, Thanh Hóa: Xã Quảng Trạch; Xã Quảng Long; Xã Quảng Yên; Xã Quảng Hòa
Xã Sao Vàng|Huyện Thọ Xuân, Thanh Hóa: Xã Xuân Sinh; Xã Thọ Lâm; Xã Xuân Phú; Thị trấn Sao Vàng
Xã Sơn Thủy|Huyện Quan Sơn, Thanh Hóa: Xã Sơn Thủy
Xã Sơn Điện|Huyện Quan Sơn, Thanh Hóa: Xã Sơn Điện
Phường Sầm Sơn|Thành phố Sầm Sơn, Thanh Hóa: Phường Trung Sơn; Phường Bắc Sơn; Phường Trường Sơn; Phường Quảng Cư; Phường Quảng Tiến; Phường Quảng Thọ; Phường Quảng Châu
Xã Tam Chung|Huyện Mường Lát, Thanh Hóa: Xã Tam Chung
Xã Tam Lư|Huyện Quan Sơn, Thanh Hóa: Xã Sơn Hà; Thị trấn Sơn Lư*; Xã Tam Lư
Xã Tam Thanh|Huyện Quan Sơn, Thanh Hóa: Xã Tam Thanh
Xã Thanh Kỳ|Huyện Như Thanh, Thanh Hóa: Xã Thanh Tân*; Xã Thanh Kỳ
Xã Thanh Phong|Huyện Như Xuân, Thanh Hóa: Xã Thanh Hòa; Xã Thanh Phong; Xã Thanh Lâm
Xã Thanh Quân|Huyện Như Xuân, Thanh Hóa: Xã Thanh Quân; Xã Thanh Xuân; Xã Thanh Sơn
Xã Thiên Phủ|Huyện Quan Hóa, Thanh Hóa: Xã Thiên Phủ; Xã Nam Động
Xã Thiết Ống|Huyện Bá Thước, Thanh Hóa: Xã Thiết Ống; Xã Thiết Kế
Xã Thiệu Hóa|Huyện Thiệu Hóa, Thanh Hóa: Thị trấn Thiệu Hóa*; Xã Thiệu Phúc; Xã Thiệu Công; Xã Thiệu Long*; Xã Thiệu Nguyên
Xã Thiệu Quang|Huyện Thiệu Hóa, Thanh Hóa: Thị trấn Thiệu Hóa*; Xã Thiệu Giang; Xã Thiệu Duy; Xã Thiệu Hợp; Xã Thiệu Thịnh; Xã Thiệu Quang
Xã Thiệu Tiến|Huyện Thiệu Hóa, Thanh Hóa: Xã Thiệu Ngọc; Xã Thiệu Vũ; Xã Thiệu Tiến; Xã Thiệu Thành
Xã Thiệu Toán|Huyện Thiệu Hóa, Thanh Hóa: Xã Thiệu Toán; Xã Thiệu Chính; Xã Thiệu Hòa; Thị trấn Hậu Hiền
Xã Thiệu Trung|Huyện Thiệu Hóa, Thanh Hóa: Thị trấn Thiệu Hóa*; Xã Thiệu Viên; Xã Thiệu Lý; Xã Thiệu Vận; Xã Thiệu Trung
Xã Thành Vinh|Huyện Thạch Thành, Thanh Hóa: Xã Thành Mỹ; Xã Thành Yên; Xã Thành Vinh; Xã Thành Minh
Xã Thăng Bình|Huyện Nông Cống, Thanh Hóa: Xã Thăng Long; Xã Thăng Bình; Xã Thăng Thọ
Xã Thường Xuân|Huyện Thường Xuân, Thanh Hóa: Thị trấn Thường Xuân; Xã Xuân Dương; Xã Thọ Thanh; Xã Ngọc Phụng
Xã Thượng Ninh|Huyện Như Xuân, Thanh Hóa: Xã Cát Vân; Xã Cát Tân; Xã Thượng Ninh
Xã Thạch Bình|Huyện Thạch Thành, Thanh Hóa: Xã Thạch Cẩm; Xã Thạch Sơn; Xã Thạch Bình; Xã Thạch Long
Xã Thạch Lập|Huyện Ngọc Lặc, Thanh Hóa: Xã Thạch Lập; Xã Quang Trung; Xã Đồng Thịnh
Xã Thạch Quảng|Huyện Thạch Thành, Thanh Hóa: Xã Thạch Lâm; Xã Thạch Quảng; Xã Thạch Tượng
Xã Thắng Lộc|Huyện Thường Xuân, Thanh Hóa: Xã Xuân Thắng; Xã Xuân Lộc
Xã Thắng Lợi|Huyện Nông Cống, Thanh Hóa: Xã Trung Thành; Xã Tế Thắng; Xã Tế Lợi; Xã Tế Nông
Xã Thọ Bình|Huyện Triệu Sơn, Thanh Hóa: Xã Thọ Sơn; Xã Thọ Bình; Xã Bình Sơn
Xã Thọ Long|Huyện Thọ Xuân, Thanh Hóa: Xã Bắc Lương; Xã Nam Giang; Xã Xuân Phong; Xã Thọ Lộc; Xã Tây Hồ
Xã Thọ Lập|Huyện Thọ Xuân, Thanh Hóa: Xã Xuân Thiên; Xã Thuận Minh; Xã Thọ Lập
Xã Thọ Ngọc|Huyện Triệu Sơn, Thanh Hóa: Xã Thọ Tiến; Xã Xuân Thọ; Xã Thọ Ngọc; Xã Thọ Cường
Xã Thọ Phú|Huyện Triệu Sơn, Thanh Hóa: Xã Xuân Lộc; Xã Thọ Dân; Xã Thọ Tân; Xã Thọ Phú; Xã Thọ Thế
Xã Thọ Xuân|Huyện Thọ Xuân, Thanh Hóa: Xã Xuân Hồng; Thị trấn Thọ Xuân; Xã Xuân Trường; Xã Xuân Giang
Xã Tiên Trang|Huyện Quảng Xương, Thanh Hóa: Xã Tiên Trang; Xã Quảng Nham; Xã Quảng Thạch
Xã Triệu Lộc|Huyện Hậu Lộc, Thanh Hóa: Xã Đại Lộc; Xã Triệu Lộc; Xã Tiến Lộc
Xã Triệu Sơn|Huyện Triệu Sơn, Thanh Hóa: Thị trấn Triệu Sơn; Xã Minh Sơn; Xã Dân Lực; Xã Dân Lý; Xã Dân Quyền
Xã Trung Chính|Huyện Nông Cống, Thanh Hóa: Xã Tân Phúc; Xã Tân Thọ; Xã Hoàng Sơn; Xã Tân Khang; Xã Hoàng Giang; Xã Trung Chính
Xã Trung Hạ|Huyện Quan Sơn, Thanh Hóa: Xã Trung Xuân; Xã Trung Tiến; Xã Trung Hạ
Xã Trung Lý|Huyện Mường Lát, Thanh Hóa: Xã Trung Lý
Xã Trung Sơn|Huyện Quan Hóa, Thanh Hóa: Xã Trung Sơn
Xã Trung Thành|Huyện Quan Hóa, Thanh Hóa: Xã Thành Sơn; Xã Trung Thành
Phường Trúc Lâm|Thị xã Nghi Sơn, Thanh Hóa: Xã Phú Sơn; Xã Phú Lâm; Phường Trúc Lâm; Xã Tùng Lâm
Xã Trường Lâm|Thị xã Nghi Sơn, Thanh Hóa: Xã Tân Trường; Xã Trường Lâm
Xã Trường Văn|Huyện Nông Cống, Thanh Hóa: Xã Trường Trung; Xã Trường Giang; Xã Trường Minh; Xã Trường Sơn
Phường Tân Dân|Thị xã Nghi Sơn, Thanh Hóa: Xã Ngọc Lĩnh; Phường Hải An; Phường Tân Dân
Xã Tân Ninh|Huyện Triệu Sơn, Thanh Hóa: Xã Vân Sơn; Xã Thái Hòa; Thị trấn Nưa
Xã Tân Thành|Huyện Thường Xuân, Thanh Hóa: Xã Luận Khê*; Xã Tân Thành
Xã Tân Tiến|Huyện Nga Sơn, Thanh Hóa: Xã Nga Tiến; Xã Nga Tân; Xã Nga Thái
Xã Tây Đô|Huyện Vĩnh Lộc, Thanh Hóa: Xã Vĩnh Quang; Xã Vĩnh Yên; Xã Vĩnh Tiến; Xã Vĩnh Long
Phường Tĩnh Gia|Thị xã Nghi Sơn, Thanh Hóa: Phường Hải Hòa; Xã Hải Nhân; Phường Bình Minh; Phường Hải Thanh
Xã Tượng Lĩnh|Huyện Nông Cống, Thanh Hóa: Xã Tượng Văn; Xã Tượng Lĩnh; Xã Tượng Sơn
Xã Tống Sơn|Huyện Hà Trung, Thanh Hóa: Xã Hà Sơn; Thị trấn Hà Lĩnh; Xã Hà Tân; Xã Hà Tiến
Xã Vân Du|Huyện Thạch Thành, Thanh Hóa: Thị trấn Vân Du; Xã Thành Công; Xã Thành Tân
Xã Văn Nho|Huyện Bá Thước, Thanh Hóa: Xã Kỳ Tân; Xã Văn Nho
Xã Văn Phú|Huyện Lang Chánh, Thanh Hóa: Xã Tam Văn; Xã Lâm Phú
Xã Vĩnh Lộc|Huyện Vĩnh Lộc, Thanh Hóa: Thị trấn Vĩnh Lộc; Xã Vĩnh Phúc; Xã Vĩnh Hưng; Xã Vĩnh Hòa; Xã Ninh Khang
Xã Vạn Lộc|Huyện Hậu Lộc, Thanh Hóa: Xã Minh Lộc; Xã Hưng Lộc; Xã Hải Lộc; Xã Đa Lộc; Xã Ngư Lộc
Xã Vạn Xuân|Huyện Thường Xuân, Thanh Hóa: Xã Vạn Xuân
Xã Xuân Bình|Huyện Như Xuân, Thanh Hóa: Xã Bãi Trành; Xã Xuân Hòa; Xã Xuân Bình
Xã Xuân Chinh|Huyện Thường Xuân, Thanh Hóa: Xã Xuân Lẹ; Xã Xuân Chinh
Xã Xuân Du|Huyện Như Thanh, Thanh Hóa: Xã Cán Khê; Xã Xuân Du; Xã Phượng Nghi
Xã Xuân Hòa|Huyện Thọ Xuân, Thanh Hóa: Xã Xuân Hòa; Xã Thọ Hải; Xã Xuân Hưng; Xã Thọ Diên
Xã Xuân Lập|Huyện Thọ Xuân, Thanh Hóa: Xã Xuân Lai; Xã Xuân Lập; Xã Xuân Minh; Xã Trường Xuân
Xã Xuân Thái|Huyện Như Thanh, Thanh Hóa: Xã Xuân Thái
Xã Xuân Tín|Huyện Thọ Xuân, Thanh Hóa: Xã Quảng Phú; Xã Xuân Tín; Xã Phú Xuân
Xã Yên Khương|Huyện Lang Chánh, Thanh Hóa: Xã Yên Khương
Xã Yên Nhân|Huyện Thường Xuân, Thanh Hóa: Xã Yên Nhân
Xã Yên Ninh|Huyện Yên Định, Thanh Hóa: Xã Yên Hùng; Xã Yên Thịnh; Xã Yên Ninh
Xã Yên Phú|Huyện Yên Định, Thanh Hóa: Thị trấn Thống Nhất; Xã Yên Tâm; Xã Yên Phú
Xã Yên Thắng|Huyện Lang Chánh, Thanh Hóa: Xã Yên Thắng
Xã Yên Thọ|Huyện Như Thanh, Thanh Hóa: Xã Xuân Phúc; Xã Yên Thọ*; Xã Yên Lạc
Xã Yên Trường|Huyện Yên Định, Thanh Hóa: Xã Yên Trung; Xã Yên Trường; Xã Yên Phong; Xã Yên Thái
Xã Yên Định|Huyện Yên Định, Thanh Hóa: Xã Định Tăng; Xã Định Long; Xã Định Liên; Thị trấn Quán Lào
Xã Điền Lư|Huyện Bá Thước, Thanh Hóa: Xã Điền Trung; Xã Ái Thượng; Xã Điền Lư
Xã Điền Quang|Huyện Bá Thước, Thanh Hóa: Xã Điền Thượng; Xã Điền Hạ; Xã Điền Quang
Phường Đào Duy Từ|Thị xã Nghi Sơn, Thanh Hóa: Phường Nguyên Bình; Phường Xuân Lâm
Phường Đông Quang|Thành phố Thanh Hóa, Thanh Hóa: Phường Quảng Thắng; Xã Đông Yên; Xã Đông Văn; Xã Đông Phú; Xã Đông Nam; Xã Đông Quang; Xã Đông Vinh; Phường An Hưng*
Phường Đông Sơn|Thành phố Thanh Hóa, Thanh Hóa: Phường Rừng Thông; Xã Đông Hoàng; Xã Đông Ninh; Xã Đông Hòa; Xã Đông Minh; Xã Đông Khê; Phường Đông Thịnh; Phường Đông Tân
Xã Đông Thành|Huyện Hậu Lộc, Thanh Hóa: Xã Đồng Lộc; Xã Cầu Lộc; Xã Thành Lộc; Xã Tuy Lộc
Phường Đông Tiến|Thành phố Thanh Hóa, Thanh Hóa: Xã Thiệu Vân; Phường Thiệu Khánh; Phường Đông Lĩnh; Xã Đông Thanh; Xã Đông Tiến|Huyện Thiệu Hóa, Thanh Hóa: Xã Tân Châu; Xã Thiệu Giao
Xã Định Hòa|Huyện Yên Định, Thanh Hóa: Xã Định Hòa; Xã Định Thành; Xã Định Công; Xã Định Bình|Huyện Thiệu Hóa, Thanh Hóa: Xã Thiệu Long*
Xã Định Tân|Huyện Yên Định, Thanh Hóa: Xã Định Tân; Xã Định Tiến; Xã Định Hưng; Xã Định Hải
Xã Đồng Lương|Huyện Lang Chánh, Thanh Hóa: Xã Tân Phúc; Xã Đồng Lương
Xã Đồng Tiến|Huyện Triệu Sơn, Thanh Hóa: Xã Đồng Lợi; Xã Đồng Tiến; Xã Đồng Thắng
''',
    'Thái Nguyên': '''
Xã An Khánh|Huyện Đại Từ, Thái Nguyên: Xã Cù Vân; Xã Hà Thượng; Xã An Khánh
Xã Ba Bể|Huyện Ba Bể, Bắc Kạn: Xã Cao Thượng; Xã Khang Ninh; Xã Nam Mẫu
Phường Bá Xuyên|Thành phố Sông Công, Thái Nguyên: Phường Châu Sơn; Phường Mỏ Chè; Xã Bá Xuyên
Phường Bách Quang|Thành phố Sông Công, Thái Nguyên: Phường Lương Sơn; Xã Tân Quang; Phường Bách Quang
Xã Bình Thành|Huyện Định Hóa, Thái Nguyên: Xã Sơn Phú; Xã Bình Thành
Xã Bình Yên|Huyện Định Hóa, Thái Nguyên: Xã Định Biên; Xã Thanh Định; Xã Trung Lương; Xã Bình Yên
Xã Bạch Thông|Huyện Bạch Thông, Bắc Kạn: Xã Dương Phong; Xã Quang Thuận|Huyện Chợ Đồn, Bắc Kạn: Xã Đồng Thắng
Phường Bắc Kạn|Thành Phố Bắc Kạn, Bắc Kạn: Phường Sông Cầu; Phường Phùng Chí Kiên; Xã Nông Thượng; Phường Xuất Hóa
Xã Bằng Thành|Huyện Pác Nặm, Bắc Kạn: Xã Bằng Thành; Xã Nhạn Môn; Xã Bộc Bố; Xã Giáo Hiệu
Xã Bằng Vân|Huyện Ngân Sơn, Bắc Kạn: Xã Thượng Ân; Xã Bằng Vân
Xã Cao Minh|Huyện Pác Nặm, Bắc Kạn: Xã Công Bằng; Xã Cổ Linh; Xã Cao Tân
Xã Chợ Mới|Huyện Chợ Mới, Bắc Kạn: Thị trấn Đồng Tâm; Xã Như Cố; Xã Quảng Chu
Xã Chợ Rã|Huyện Ba Bể, Bắc Kạn: Thị trấn Chợ Rã; Xã Thượng Giáo; Xã Địa Linh
Xã Chợ Đồn|Huyện Chợ Đồn, Bắc Kạn: Thị trấn Bằng Lũng; Xã Phương Viên; Xã Ngọc Phái; Xã Bằng Lãng
Xã Côn Minh|Huyện Na Rì, Bắc Kạn: Xã Côn Minh; Xã Quang Phong; Xã Dương Sơn
Xã Cường Lợi|Huyện Na Rì, Bắc Kạn: Xã Văn Vũ; Xã Cường Lợi
Xã Cẩm Giàng|Huyện Bạch Thông, Bắc Kạn: Xã Nguyên Phúc; Xã Quân Hà; Xã Cẩm Giàng; Xã Mỹ Thanh
Xã Dân Tiến|Huyện Võ Nhai, Thái Nguyên: Xã Phương Giao; Xã Dân Tiến; Xã Bình Long
Phường Gia Sàng|Thành phố Thái Nguyên, Thái Nguyên: Phường Gia Sàng*; Phường Cam Giá*; Phường Hương Sơn; Xã Đồng Liên
Xã Hiệp Lực|Huyện Ngân Sơn, Bắc Kạn: Xã Hiệp Lực; Xã Thuần Mang
Xã Hợp Thành|Huyện Phú Lương, Thái Nguyên: Xã Ôn Lương; Xã Phủ Lý; Xã Hợp Thành
Xã Kha Sơn|Huyện Phú Bình, Thái Nguyên: Xã Tân Đức; Xã Lương Phú; Xã Kha Sơn; Xã Thanh Ninh; Xã Dương Thành
Xã Kim Phượng|Huyện Định Hóa, Thái Nguyên: Xã Quy Kỳ; Xã Kim Phượng
Xã La Bằng|Huyện Đại Từ, Thái Nguyên: Xã Tiên Hội; Xã La Bằng; Xã Hoàng Nông
Xã La Hiên|Huyện Võ Nhai, Thái Nguyên: Xã Cúc Đường; Xã La Hiên
Xã Lam Vỹ|Huyện Định Hóa, Thái Nguyên: Xã Linh Thông; Xã Lam Vỹ
Phường Linh Sơn|Thành phố Thái Nguyên, Thái Nguyên: Phường Chùa Hang; Xã Cao Ngạn; Xã Linh Sơn; Phường Đồng Bẩm; Xã Huống Thượng
Xã Na Rì|Huyện Na Rì, Bắc Kạn: Thị trấn Yến Lạc; Xã Kim Lư; Xã Sơn Thành
Xã Nam Cường|Huyện Chợ Đồn, Bắc Kạn: Xã Xuân Lạc; Xã Nam Cường; Xã Đồng Lạc
Xã Nam Hòa|Huyện Đồng Hỷ, Thái Nguyên: Xã Cây Thị; Xã Nam Hòa
Xã Nghinh Tường|Huyện Võ Nhai, Thái Nguyên: Xã Nghinh Tường; Xã Vũ Chấn
Xã Nghiên Loan|Huyện Pác Nặm, Bắc Kạn: Xã Xuân La; Xã An Thắng; Xã Nghiên Loan
Xã Nghĩa Tá|Huyện Chợ Đồn, Bắc Kạn: Xã Lương Bằng; Xã Nghĩa Tá; Xã Bình Trung
Xã Ngân Sơn|Huyện Ngân Sơn, Bắc Kạn: Xã Cốc Đán; Xã Đức Vân; Thị trấn Vân Tùng
Xã Nà Phặc|Huyện Ngân Sơn, Bắc Kạn: Thị trấn Nà Phặc; Xã Trung Hòa
Phường Phan Đình Phùng|Thành phố Thái Nguyên, Thái Nguyên: Phường Túc Duyên; Phường Hoàng Văn Thụ; Phường Trưng Vương; Phường Quang Trung; Phường Phan Đình Phùng; Phường Tân Thịnh; Phường Đồng Quang; Phường Gia Sàng*
Xã Phong Quang|Thành Phố Bắc Kạn, Bắc Kạn: Xã Dương Quang|Huyện Bạch Thông, Bắc Kạn: Xã Đôn Phong
Xã Phú Bình|Huyện Phú Bình, Thái Nguyên: Thị trấn Hương Sơn; Xã Bảo Lý; Xã Thượng Đình*; Xã Nhã Lộng; Xã Xuân Phương; Xã Úc Kỳ
Xã Phú Lương|Huyện Phú Lương, Thái Nguyên: Thị trấn Đu; Xã Yên Lạc; Xã Động Đạt; Thị trấn Giang Tiên
Xã Phú Lạc|Huyện Đại Từ, Thái Nguyên: Xã Phú Lạc; Xã Tân Linh; Xã Phục Linh
Xã Phú Thịnh|Huyện Đại Từ, Thái Nguyên: Xã Phú Cường; Xã Phú Thịnh; Xã Bản Ngoại
Xã Phú Xuyên|Huyện Đại Từ, Thái Nguyên: Xã Yên Lãng; Xã Phú Xuyên
Xã Phú Đình|Huyện Định Hóa, Thái Nguyên: Xã Điềm Mặc; Xã Phú Đình
Xã Phúc Lộc|Huyện Ba Bể, Bắc Kạn: Xã Bành Trạch; Xã Phúc Lộc; Xã Hà Hiệu
Phường Phúc Thuận|Thành phố Phổ Yên, Thái Nguyên: Phường Bắc Sơn; Xã Phúc Thuận; Xã Minh Đức
Xã Phượng Tiến|Huyện Định Hóa, Thái Nguyên: Xã Tân Thịnh; Xã Tân Dương; Xã Phượng Tiến
Phường Phổ Yên|Thành phố Phổ Yên, Thái Nguyên: Phường Bãi Bông; Phường Ba Hàng; Phường Hồng Tiến; Phường Đắc Sơn
Xã Phủ Thông|Huyện Bạch Thông, Bắc Kạn: Thị trấn Phủ Thông; Xã Vi Hương; Xã Lục Bình; Xã Tân Tú
Phường Quan Triều|Thành phố Thái Nguyên, Thái Nguyên: Phường Quan Triều; Phường Quang Vinh; Phường Tân Long; Xã Sơn Cẩm
Xã Quang Sơn|Huyện Đồng Hỷ, Thái Nguyên: Xã Tân Long; Xã Quang Sơn
Phường Quyết Thắng|Thành phố Thái Nguyên, Thái Nguyên: Phường Thịnh Đán; Xã Phúc Hà; Xã Quyết Thắng
Xã Quân Chu|Huyện Đại Từ, Thái Nguyên: Xã Cát Nê; Thị trấn Quân Chu
Xã Quảng Bạch|Huyện Chợ Đồn, Bắc Kạn: Xã Tân Lập; Xã Quảng Bạch
Phường Sông Công|Thành phố Sông Công, Thái Nguyên: Phường Cải Đan; Phường Thắng Lợi; Phường Phố Cò
Xã Sảng Mộc|Huyện Võ Nhai, Thái Nguyên: Xã Sảng Mộc
Xã Thanh Mai|Huyện Chợ Mới, Bắc Kạn: Xã Thanh Vận; Xã Mai Lạp; Xã Thanh Mai
Xã Thanh Thịnh|Huyện Chợ Mới, Bắc Kạn: Xã Nông Hạ; Xã Thanh Thịnh
Xã Thành Công|Thành phố Phổ Yên, Thái Nguyên: Xã Thành Công; Xã Vạn Phái
Xã Thượng Minh|Huyện Ba Bể, Bắc Kạn: Xã Yến Dương; Xã Chu Hương; Xã Mỹ Phương
Xã Thượng Quan|Huyện Ngân Sơn, Bắc Kạn: Xã Thượng Quan
Xã Thần Sa|Huyện Võ Nhai, Thái Nguyên: Xã Thần Xa; Xã Thượng Nung
Xã Trung Hội|Huyện Định Hóa, Thái Nguyên: Xã Trung Hội; Xã Phú Tiến; Xã Bộc Nhiêu
Phường Trung Thành|Thành phố Phổ Yên, Thái Nguyên: Phường Đông Cao; Phường Trung Thành; Phường Tân Phú; Phường Thuận Thành
Xã Tràng Xá|Huyện Võ Nhai, Thái Nguyên: Xã Tràng Xá; Xã Liên Minh
Xã Trại Cau|Huyện Đồng Hỷ, Thái Nguyên: Thị trấn Trại Cau; Xã Hợp Tiến
Xã Trần Phú|Huyện Na Rì, Bắc Kạn: Xã Văn Minh; Xã Cư Lễ; Xã Trần Phú
Xã Tân Cương|Thành phố Thái Nguyên, Thái Nguyên: Xã Thịnh Đức; Xã Tân Cương|Thành phố Sông Công, Thái Nguyên: Xã Bình Sơn
Xã Tân Khánh|Huyện Phú Bình, Thái Nguyên: Xã Bàn Đạt; Xã Tân Khánh; Xã Đào Xá
Xã Tân Kỳ|Huyện Chợ Mới, Bắc Kạn: Xã Tân Sơn; Xã Hòa Mục; Xã Cao Kỳ
Xã Tân Thành|Huyện Phú Bình, Thái Nguyên: Xã Tân Kim; Xã Tân Thành; Xã Tân Hòa
Phường Tích Lương|Thành phố Thái Nguyên, Thái Nguyên: Phường Tân Lập; Phường Cam Giá*; Phường Phú Xá; Phường Trung Thành; Phường Tân Thành; Phường Tích Lương
Xã Vô Tranh|Huyện Phú Lương, Thái Nguyên: Xã Phú Đô; Xã Tức Tranh; Xã Vô Tranh; Xã Cổ Lũng
Xã Võ Nhai|Huyện Võ Nhai, Thái Nguyên: Thị trấn Đình Cả; Xã Phú Thượng; Xã Lâu Thượng
Xã Văn Hán|Huyện Đồng Hỷ, Thái Nguyên: Xã Văn Hán; Xã Khe Mo
Xã Văn Lang|Huyện Na Rì, Bắc Kạn: Xã Văn Lang; Xã Lương Thượng; Xã Kim Hỷ
Xã Văn Lăng|Huyện Đồng Hỷ, Thái Nguyên: Xã Văn Lăng; Xã Hòa Bình
Xã Vĩnh Thông|Huyện Bạch Thông, Bắc Kạn: Xã Sỹ Bình; Xã Vũ Muộn; Xã Cao Sơn
Xã Vạn Phú|Huyện Đại Từ, Thái Nguyên: Xã Văn Yên; Xã Vạn Phú
Phường Vạn Xuân|Thành phố Phổ Yên, Thái Nguyên: Phường Đồng Tiến; Phường Tiên Phong; Phường Nam Tiến; Phường Tân Hương
Xã Xuân Dương|Huyện Na Rì, Bắc Kạn: Xã Xuân Dương; Xã Đổng Xá; Xã Liêm Thủy
Xã Yên Bình|Huyện Chợ Mới, Bắc Kạn: Xã Yên Cư; Xã Yên Hân; Xã Bình Văn
Xã Yên Phong|Huyện Chợ Đồn, Bắc Kạn: Xã Đại Sảo; Xã Yên Mỹ; Xã Yên Phong
Xã Yên Thịnh|Huyện Chợ Đồn, Bắc Kạn: Xã Bản Thi; Xã Yên Thịnh; Xã Yên Thượng
Xã Yên Trạch|Huyện Phú Lương, Thái Nguyên: Xã Yên Ninh; Xã Yên Trạch; Xã Yên Đổ
Xã Điềm Thụy|Huyện Phú Bình, Thái Nguyên: Xã Thượng Đình*; Xã Điềm Thụy; Xã Nga My; Xã Hà Châu
Xã Đại Phúc|Thành phố Thái Nguyên, Thái Nguyên: Xã Phúc Xuân; Xã Phúc Trìu|Huyện Đại Từ, Thái Nguyên: Thị trấn Hùng Sơn; Xã Tân Thái|Thành phố Phổ Yên, Thái Nguyên: Xã Phúc Tân
Xã Đại Từ|Huyện Đại Từ, Thái Nguyên: Xã Khôi Kỳ; Xã Bình Thuận; Xã Lục Ba; Xã Mỹ Yên
Xã Định Hóa|Huyện Định Hóa, Thái Nguyên: Xã Bảo Linh; Xã Phúc Chu; Thị trấn Chợ Chu; Xã Đồng Thịnh
Xã Đồng Hỷ|Huyện Đồng Hỷ, Thái Nguyên: Thị trấn Sông Cầu; Xã Minh Lập; Xã Hóa Trung; Thị trấn Hóa Thượng
Xã Đồng Phúc|Huyện Ba Bể, Bắc Kạn: Xã Quảng Khê; Xã Hoàng Trĩ; Xã Đồng Phúc|Huyện Chợ Đồn, Bắc Kạn: Xã Bằng Phúc
Xã Đức Lương|Huyện Đại Từ, Thái Nguyên: Xã Phúc Lương; Xã Minh Tiến; Xã Đức Lương
Phường Đức Xuân|Thành Phố Bắc Kạn, Bắc Kạn: Phường Nguyễn Thị Minh Khai; Phường Đức Xuân; Phường Huyền Tụng
''',
    'Tuyên Quang': '''
Phường An Tường|Thành phố Tuyên Quang, Tuyên Quang: Phường Hưng Thành; Xã An Khang; Phường An Tường; Xã Lưỡng Vượng|Huyện Yên Sơn, Tuyên Quang: Xã Hoàng Khai
Xã Bình An|Huyện Lâm Bình, Tuyên Quang: Xã Bình An; Xã Thổ Bình
Xã Bình Ca|Huyện Sơn Dương, Tuyên Quang: Xã Vĩnh Lợi; Xã Thượng Ấm; Xã Cấp Tiến
Phường Bình Thuận|Thành phố Tuyên Quang, Tuyên Quang: Xã Thái Long; Phường Đội Cấn
Xã Bình Xa|Huyện Hàm Yên, Tuyên Quang: Xã Minh Hương; Xã Bình Xa
Xã Bạch Ngọc|Huyện Vị Xuyên, Hà Giang: Xã Ngọc Minh; Xã Bạch Ngọc
Xã Bạch Xa|Huyện Hàm Yên, Tuyên Quang: Xã Yên Thuận; Xã Bạch Xa; Xã Minh Khương
Xã Bạch Đích|Huyện Yên Minh, Hà Giang: Xã Phú Lũng; Xã Bạch Đích; Xã Na Khê
Xã Bản Máy|Huyện Hoàng Su Phì, Hà Giang: Xã Bản Máy; Xã Bản Phùng; Xã Chiến Phố
Xã Bắc Mê|Huyện Bắc Mê, Hà Giang: Thị trấn Yên Phú; Xã Yên Phong; Xã Lạc Nông
Xã Bắc Quang|Huyện Bắc Quang, Hà Giang: Thị trấn Việt Quang; Xã Việt Vinh; Xã Quang Minh
Xã Bằng Hành|Huyện Bắc Quang, Hà Giang: Xã Kim Ngọc; Xã Bằng Hành; Xã Vô Điếm
Xã Bằng Lang|Huyện Quang Bình, Hà Giang: Xã Bằng Lang; Xã Yên Hà
Xã Cao Bồ|Huyện Vị Xuyên, Hà Giang: Xã Cao Bồ
Xã Chiêm Hóa|Huyện Chiêm Hóa, Tuyên Quang: Thị trấn Vĩnh Lộc; Xã Xuân Quang; Xã Ngọc Hội; Xã Phúc Thịnh; Xã Trung Hòa
Xã Cán Tỷ|Huyện Quản Bạ, Hà Giang: Xã Bát Đại Sơn; Xã Cán Tỷ
Xã Côn Lôn|Huyện Na Hang, Tuyên Quang: Xã Sinh Long; Xã Côn Lôn
Xã Du Già|Huyện Yên Minh, Hà Giang: Xã Du Tiến; Xã Du Già
Xã Giáp Trung|Huyện Bắc Mê, Hà Giang: Xã Giáp Trung
Xã Hoàng Su Phì|Huyện Hoàng Su Phì, Hà Giang: Thị trấn Vinh Quang; Xã Đản Ván; Xã Tụ Nhân; Xã Bản Luốc; Xã Ngàm Đăng Vài
Phường Hà Giang 1|Thành phố Hà Giang, Hà Giang: Phường Quang Trung*; Phường Nguyễn Trãi; Xã Phương Độ; Xã Phương Thiện
Phường Hà Giang 2|Thành phố Hà Giang, Hà Giang: Phường Quang Trung*; Phường Trần Phú; Phường Ngọc Hà; Phường Minh Khai|Huyện Vị Xuyên, Hà Giang: Xã Phong Quang
Xã Hàm Yên|Huyện Hàm Yên, Tuyên Quang: Thị trấn Tân Yên; Xã Tân Thành; Xã Nhân Mục; Xã Bằng Cốc
Xã Hòa An|Huyện Chiêm Hóa, Tuyên Quang: Xã Tân Thịnh; Xã Hòa An; Xã Nhân Lý
Xã Hùng An|Huyện Bắc Quang, Hà Giang: Xã Việt Hồng; Xã Hùng An; Xã Tiên Kiều
Xã Hùng Lợi|Huyện Yên Sơn, Tuyên Quang: Xã Trung Minh; Xã Hùng Lợi
Xã Hùng Đức|Huyện Hàm Yên, Tuyên Quang: Xã Hùng Đức
Xã Hồ Thầu|Huyện Hoàng Su Phì, Hà Giang: Xã Hồ Thầu; Xã Nam Sơn; Xã Nậm Khòa
Xã Hồng Sơn|Huyện Sơn Dương, Tuyên Quang: Xã Văn Phú; Xã Chi Thiết; Xã Hồng Sơn
Xã Hồng Thái|Huyện Na Hang, Tuyên Quang: Xã Hồng Thái; Xã Đà Vị; Xã Sơn Phú
Xã Khuôn Lùng|Huyện Xín Mần, Hà Giang: Xã Nà Chì; Xã Khuôn Lùng
Xã Khâu Vai|Huyện Mèo Vạc, Hà Giang: Xã Cán Chu Phìn; Xã Lũng Pù; Xã Khâu Vai
Xã Kim Bình|Huyện Chiêm Hóa, Tuyên Quang: Xã Kim Bình; Xã Vinh Quang; Xã Bình Nhân
Xã Kiên Đài|Huyện Chiêm Hóa, Tuyên Quang: Xã Phú Bình; Xã Kiên Đài
Xã Kiến Thiết|Huyện Yên Sơn, Tuyên Quang: Xã Kiến Thiết
Xã Lao Chải|Huyện Vị Xuyên, Hà Giang: Xã Thanh Đức; Xã Xín Chải; Xã Lao Chải
Xã Linh Hồ|Huyện Vị Xuyên, Hà Giang: Xã Linh Hồ; Xã Ngọc Linh; Xã Trung Thành
Xã Liên Hiệp|Huyện Bắc Quang, Hà Giang: Xã Hữu Sản; Xã Liên Hiệp; Xã Đức Xuân
Xã Lâm Bình|Huyện Lâm Bình, Tuyên Quang: Xã Phúc Yên; Xã Xuân Lập; Thị trấn Lăng Can
Xã Lùng Tám|Huyện Quản Bạ, Hà Giang: Xã Đông Hà; Xã Lùng Tám; Xã Thái An
Xã Lũng Cú|Huyện Đồng Văn, Hà Giang: Xã Lũng Cú; Xã Má Lé; Xã Lũng Táo
Xã Lũng Phìn|Huyện Đồng Văn, Hà Giang: Xã Hố Quáng Phìn; Xã Lũng Phìn; Xã Sủng Trái
Xã Lực Hành|Huyện Yên Sơn, Tuyên Quang: Xã Quý Quân; Xã Lực Hành; Xã Chiêu Yên
Xã Minh Ngọc|Huyện Bắc Mê, Hà Giang: Xã Yên Định*; Xã Minh Ngọc; Xã Thượng Tân
Xã Minh Quang|Huyện Lâm Bình, Tuyên Quang: Xã Hồng Quang; Xã Phúc Sơn; Xã Minh Quang
Xã Minh Sơn|Huyện Bắc Mê, Hà Giang: Xã Minh Sơn
Xã Minh Thanh|Huyện Sơn Dương, Tuyên Quang: Xã Minh Thanh; Xã Bình Yên; Xã Lương Thiện
Xã Minh Tân|Huyện Vị Xuyên, Hà Giang: Xã Minh Tân
Phường Minh Xuân|Thành phố Tuyên Quang, Tuyên Quang: Phường Phan Thiết; Phường Minh Xuân; Phường Tân Quang; Phường Ỷ La; Phường Tân Hà; Xã Kim Phú*|Huyện Yên Sơn, Tuyên Quang: Xã Trung Môn
Xã Mèo Vạc|Huyện Mèo Vạc, Hà Giang: Thị trấn Mèo Vạc; Xã Pả Vi; Xã Giàng Chu Phìn; Xã Tả Lủng
Xã Mậu Duệ|Huyện Yên Minh, Hà Giang: Xã Mậu Duệ; Xã Mậu Long; Xã Ngam La
Phường Mỹ Lâm|Thành phố Tuyên Quang, Tuyên Quang: Xã Kim Phú*; Phường Mỹ Lâm|Huyện Yên Sơn, Tuyên Quang: Xã Mỹ Bằng
Xã Nghĩa Thuận|Huyện Quản Bạ, Hà Giang: Xã Nghĩa Thuận; Xã Thanh Vân
Xã Ngọc Long|Huyện Yên Minh, Hà Giang: Xã Ngọc Long
Xã Ngọc Đường|Thành phố Hà Giang, Hà Giang: Xã Ngọc Đường|Huyện Bắc Mê, Hà Giang: Xã Yên Định*
Xã Nhữ Khê|Huyện Yên Sơn, Tuyên Quang: Xã Nhữ Hán; Xã Nhữ Khê; Xã Đội Bình
Xã Niêm Sơn|Huyện Mèo Vạc, Hà Giang: Xã Niêm Tòng; Xã Niêm Sơn
Xã Nà Hang|Huyện Na Hang, Tuyên Quang: Thị trấn Na Hang; Xã Năng Khả; Xã Thanh Tương
Phường Nông Tiến|Thành phố Tuyên Quang, Tuyên Quang: Xã Tràng Đà; Phường Nông Tiến|Huyện Yên Sơn, Tuyên Quang: Xã Thái Bình*
Xã Nấm Dẩn|Huyện Xín Mần, Hà Giang: Xã Tả Nhìu; Xã Chế Là; Xã Nấm Dẩn
Xã Nậm Dịch|Huyện Hoàng Su Phì, Hà Giang: Xã Tả Sử Choóng; Xã Nậm Dịch; Xã Nậm Ty
Xã Phù Lưu|Huyện Hàm Yên, Tuyên Quang: Xã Minh Dân; Xã Phù Lưu
Xã Phú Linh|Huyện Vị Xuyên, Hà Giang: Xã Kim Thạch; Xã Phú Linh; Xã Kim Linh
Xã Phú Lương|Huyện Sơn Dương, Tuyên Quang: Xã Phú Lương; Xã Đại Phú; Xã Tam Đa
Xã Phố Bảng|Huyện Đồng Văn, Hà Giang: Thị trấn Phố Bảng; Xã Phố Là; Xã Phố Cáo; Xã Lũng Thầu
Xã Pà Vầy Sủ|Huyện Xín Mần, Hà Giang: Thị trấn Cốc Pài; Xã Pà Vầy Sủ; Xã Nàn Ma; Xã Bản Ngò
Xã Pờ Ly Ngài|Huyện Hoàng Su Phì, Hà Giang: Xã Nàng Đôn; Xã Pờ Ly Ngài; Xã Sán Sả Hồ
Xã Quang Bình|Huyện Quang Bình, Hà Giang: Xã Tân Nam; Thị trấn Yên Bình
Xã Quản Bạ|Huyện Quản Bạ, Hà Giang: Thị trấn Tam Sơn; Xã Quản Bạ; Xã Quyết Tiến
Xã Quảng Nguyên|Huyện Xín Mần, Hà Giang: Xã Quảng Nguyên
Xã Sà Phìn|Huyện Đồng Văn, Hà Giang: Xã Sủng Là; Xã Sà Phìn; Xã Sính Lủng; Xã Sảng Tủng
Xã Sơn Dương|Huyện Sơn Dương, Tuyên Quang: Thị trấn Sơn Dương; Xã Tú Thịnh; Xã Hợp Thành; Xã Phúc Ứng
Xã Sơn Thủy|Huyện Sơn Dương, Tuyên Quang: Xã Thiện Kế; Xã Ninh Lai; Xã Sơn Nam
Xã Sơn Vĩ|Huyện Mèo Vạc, Hà Giang: Xã Thượng Phùng; Xã Xín Cái; Xã Sơn Vĩ
Xã Sủng Máng|Huyện Mèo Vạc, Hà Giang: Xã Sủng Trà; Xã Sủng Máng; Xã Lũng Chinh
Xã Thanh Thủy|Huyện Vị Xuyên, Hà Giang: Xã Thanh Thủy; Xã Phương Tiến
Xã Thuận Hòa|Huyện Vị Xuyên, Hà Giang: Xã Thuận Hòa
Xã Thàng Tín|Huyện Hoàng Su Phì, Hà Giang: Xã Thàng Tín; Xã Thèn Chu Phìn; Xã Pố Lồ
Xã Thái Bình|Huyện Yên Sơn, Tuyên Quang: Xã Phú Thịnh; Xã Thái Bình*; Xã Tiến Bộ
Xã Thái Hòa|Huyện Hàm Yên, Tuyên Quang: Xã Thái Hòa; Xã Đức Ninh
Xã Thái Sơn|Huyện Hàm Yên, Tuyên Quang: Xã Thái Sơn; Xã Thành Long
Xã Thông Nguyên|Huyện Hoàng Su Phì, Hà Giang: Xã Thông Nguyên|Huyện Quang Bình, Hà Giang: Xã Xuân Minh
Xã Thượng Lâm|Huyện Lâm Bình, Tuyên Quang: Xã Khuôn Hà; Xã Thượng Lâm
Xã Thượng Nông|Huyện Na Hang, Tuyên Quang: Xã Thượng Giáp; Xã Thượng Nông
Xã Thượng Sơn|Huyện Vị Xuyên, Hà Giang: Xã Thượng Sơn
Xã Thắng Mố|Huyện Yên Minh, Hà Giang: Xã Thắng Mố; Xã Sủng Cháng; Xã Sủng Thài
Xã Tiên Nguyên|Huyện Quang Bình, Hà Giang: Xã Tiên Nguyên
Xã Tiên Yên|Huyện Quang Bình, Hà Giang: Xã Hương Sơn; Xã Tiên Yên; Xã Vĩ Thượng
Xã Tri Phú|Huyện Chiêm Hóa, Tuyên Quang: Xã Tri Phú; Xã Linh Phú
Xã Trung Hà|Huyện Chiêm Hóa, Tuyên Quang: Xã Trung Hà
Xã Trung Sơn|Huyện Yên Sơn, Tuyên Quang: Xã Trung Sơn; Xã Đạo Viện; Xã Công Đa
Xã Trung Thịnh|Huyện Xín Mần, Hà Giang: Xã Trung Thịnh; Xã Cốc Rế; Xã Thu Tà
Xã Trường Sinh|Huyện Sơn Dương, Tuyên Quang: Xã Đông Lợi; Xã Hào Phú; Xã Trường Sinh
Xã Tát Ngà|Huyện Mèo Vạc, Hà Giang: Xã Tát Ngà; Xã Nậm Ban
Xã Tân An|Huyện Chiêm Hóa, Tuyên Quang: Xã Hà Lang; Xã Tân An
Xã Tân Long|Huyện Yên Sơn, Tuyên Quang: Xã Tân Tiến; Xã Tân Long
Xã Tân Mỹ|Huyện Chiêm Hóa, Tuyên Quang: Xã Tân Mỹ; Xã Hùng Mỹ
Xã Tân Quang|Huyện Bắc Quang, Hà Giang: Xã Tân Lập; Xã Tân Thành; Xã Tân Quang
Xã Tân Thanh|Huyện Sơn Dương, Tuyên Quang: Xã Kháng Nhật; Xã Hợp Hòa; Xã Tân Thanh
Xã Tân Tiến|Huyện Hoàng Su Phì, Hà Giang: Xã Túng Sán; Xã Tân Tiến; Xã Bản Nhùng
Xã Tân Trào|Huyện Yên Sơn, Tuyên Quang: Xã Kim Quan|Huyện Sơn Dương, Tuyên Quang: Xã Trung Yên; Xã Tân Trào
Xã Tân Trịnh|Huyện Quang Bình, Hà Giang: Xã Tân Trịnh; Xã Tân Bắc
Xã Tùng Bá|Huyện Vị Xuyên, Hà Giang: Xã Tùng Bá
Xã Tùng Vài|Huyện Quản Bạ, Hà Giang: Xã Cao Mã Pờ; Xã Tùng Vài; Xã Tả Ván
Xã Việt Lâm|Huyện Vị Xuyên, Hà Giang: Xã Quảng Ngần; Xã Việt Lâm*
Xã Vĩnh Tuy|Huyện Bắc Quang, Hà Giang: Thị trấn Vĩnh Tuy; Xã Vĩnh Hảo; Xã Đông Thành
Xã Vị Xuyên|Huyện Vị Xuyên, Hà Giang: Thị trấn Vị Xuyên; Thị trấn Nông trường Việt Lâm; Xã Đạo Đức; Xã Việt Lâm*
Xã Xuân Giang|Huyện Quang Bình, Hà Giang: Xã Xuân Giang; Xã Nà Khương
Xã Xuân Vân|Huyện Yên Sơn, Tuyên Quang: Xã Trung Trực; Xã Xuân Vân; Xã Phúc Ninh
Xã Xín Mần|Huyện Xín Mần, Hà Giang: Xã Nàn Xỉn; Xã Bản Díu; Xã Chí Cà; Xã Xín Mần; Xã Thèn Phàng
Xã Yên Cường|Huyện Bắc Mê, Hà Giang: Xã Yên Cường; Xã Phiêng Luông
Xã Yên Hoa|Huyện Na Hang, Tuyên Quang: Xã Yên Hoa; Xã Khâu Tinh
Xã Yên Lập|Huyện Chiêm Hóa, Tuyên Quang: Xã Yên Lập; Xã Bình Phú
Xã Yên Minh|Huyện Đồng Văn, Hà Giang: Xã Vần Chải|Huyện Yên Minh, Hà Giang: Thị trấn Yên Minh; Xã Hữu Vinh; Xã Lao Và Chải; Xã Đông Minh
Xã Yên Nguyên|Huyện Chiêm Hóa, Tuyên Quang: Xã Hòa Phú; Xã Yên Nguyên
Xã Yên Phú|Huyện Hàm Yên, Tuyên Quang: Xã Yên Lâm; Xã Yên Phú
Xã Yên Sơn|Huyện Yên Sơn, Tuyên Quang: Xã Tứ Quận; Thị trấn Yên Sơn; Xã Lang Quán; Xã Chân Sơn
Xã Yên Thành|Huyện Quang Bình, Hà Giang: Xã Bản Rịa; Xã Yên Thành
Xã Đông Thọ|Huyện Sơn Dương, Tuyên Quang: Xã Đông Thọ; Xã Quyết Thắng; Xã Đồng Quý
Xã Đường Hồng|Huyện Bắc Mê, Hà Giang: Xã Phú Nam; Xã Đường Âm; Xã Đường Hồng
Xã Đường Thượng|Huyện Yên Minh, Hà Giang: Xã Đường Thượng; Xã Lũng Hồ
Xã Đồng Tâm|Huyện Bắc Quang, Hà Giang: Xã Đồng Tiến; Xã Đồng Tâm; Xã Thượng Bình
Xã Đồng Văn|Huyện Đồng Văn, Hà Giang: Thị trấn Đồng Văn; Xã Thài Phìn Tủng; Xã Tả Phìn; Xã Tả Lủng|Huyện Mèo Vạc, Hà Giang: Xã Pải Lủng
Xã Đồng Yên|Huyện Bắc Quang, Hà Giang: Xã Vĩnh Phúc; Xã Đồng Yên
''',
    'Tây Ninh': '''
Xã An Lục Long|Huyện Châu Thành, Long An: Xã Dương Xuân Hội; Xã An Lục Long; Xã Long Trì
Xã An Ninh|Huyện Đức Hòa, Long An: Xã Lộc Giang; Xã An Ninh Đông; Xã An Ninh Tây
Phường An Tịnh|Thị xã Trảng Bàng, Tây Ninh: Phường Lộc Hưng; Phường An Tịnh
Xã Bình Hiệp|Thị xã Kiến Tường, Long An: Xã Thạnh Trị; Xã Bình Hiệp; Xã Bình Tân|Huyện Mộc Hóa, Long An: Xã Bình Hòa Tây
Xã Bình Hòa|Huyện Mộc Hóa, Long An: Xã Bình Thạnh; Xã Bình Hòa Trung; Xã Bình Hòa Đông
Phường Bình Minh|Thành phố Tây Ninh, Tây Ninh: Xã Thạnh Tân; Xã Tân Bình; Xã Bình Minh; Phường Ninh Sơn|Huyện Dương Minh Châu, Tây Ninh: Xã Suối Đá*; Xã Phan*
Xã Bình Thành|Huyện Thạnh Hóa, Long An: Xã Tân Hiệp; Xã Thuận Bình|Huyện Đức Huệ, Long An: Xã Bình Hòa Hưng
Xã Bình Đức|Huyện Bến Lức, Long An: Xã Bình Đức; Xã Thạnh Đức; Xã Nhựt Chánh
Xã Bến Cầu|Huyện Bến Cầu, Tây Ninh: Thị trấn Bến Cầu; Xã Tiên Thuận; Xã Lợi Thuận; Xã An Thạnh
Xã Bến Lức|Huyện Bến Lức, Long An: Thị trấn Bến Lức; Xã An Thạnh; Xã Thanh Phú
Xã Châu Thành|Huyện Châu Thành, Tây Ninh: Thị trấn Châu Thành; Xã Đồng Khởi; Xã Thái Bình*; Xã An Bình
Xã Cần Giuộc|Huyện Cần Giuộc, Long An: Thị trấn Cần Giuộc; Xã Long Hậu; Xã Phước Lại
Xã Cần Đước|Huyện Cần Đước, Long An: Thị trấn Cần Đước; Xã Phước Tuy; Xã Tân Ân; Xã Tân Chánh
Xã Cầu Khởi|Huyện Dương Minh Châu, Tây Ninh: Xã Phước Ninh; Xã Chà Là*; Xã Cầu Khởi
Xã Dương Minh Châu|Huyện Dương Minh Châu, Tây Ninh: Thị trấn Dương Minh Châu; Xã Suối Đá*; Xã Phan*; Xã Phước Minh*
Phường Gia Lộc|Huyện Gò Dầu, Tây Ninh: Xã Phước Đông|Thị xã Trảng Bàng, Tây Ninh: Phường Gia Lộc
Phường Gò Dầu|Huyện Gò Dầu, Tây Ninh: Thị trấn Gò Dầu; Xã Thanh Phước|Thị xã Trảng Bàng, Tây Ninh: Phường Gia Bình
Xã Hiệp Hòa|Huyện Đức Hòa, Long An: Thị trấn Hiệp Hòa; Xã Hiệp Hòa; Xã Tân Phú
Xã Hòa Hội|Huyện Châu Thành, Tây Ninh: Xã Biên Giới; Xã Hòa Thạnh; Xã Hòa Hội
Xã Hòa Khánh|Huyện Đức Hòa, Long An: Xã Hòa Khánh Tây; Xã Hòa Khánh Đông; Xã Hòa Khánh Nam
Phường Hòa Thành|Thị xã Hòa Thành, Tây Ninh: Phường Long Thành Trung; Xã Long Thành Nam
Xã Hưng Thuận|Thị xã Trảng Bàng, Tây Ninh: Xã Đôn Thuận; Xã Hưng Thuận
Xã Hưng Điền|Huyện Tân Hưng, Long An: Xã Hưng Hà; Xã Hưng Điền B; Xã Hưng Điền
Xã Hảo Đước|Huyện Châu Thành, Tây Ninh: Xã Hảo Đước; Xã An Cơ; Xã Trí Bình
Xã Hậu Nghĩa|Huyện Đức Hòa, Long An: Thị trấn Hậu Nghĩa; Xã Tân Mỹ; Xã Đức Lập Thượng
Xã Hậu Thạnh|Huyện Tân Thạnh, Long An: Xã Bắc Hòa*; Xã Hậu Thạnh Tây; Xã Hậu Thạnh Đông
Xã Khánh Hưng|Huyện Vĩnh Hưng, Long An: Xã Hưng Điền A; Xã Khánh Hưng*; Xã Thái Trị*; Xã Vĩnh Trị*; Xã Thái Bình Trung*
Phường Khánh Hậu|Thành phố Tân An, Long An: Phường Tân Khánh; Xã Lợi Bình Nhơn; Phường Khánh Hậu
Phường Kiến Tường|Thị xã Kiến Tường, Long An: Phường 1; Phường 2; Phường 3
Phường Long An|Thành phố Tân An, Long An: Phường 5; Phường 4; Phường 1; Phường 3; Phường 6; Xã Hướng Thọ Phú|Huyện Thủ Thừa, Long An: Xã Bình Thạnh*
Xã Long Cang|Huyện Cần Đước, Long An: Xã Long Định; Xã Phước Vân; Xã Long Cang
Xã Long Chữ|Huyện Châu Thành, Tây Ninh: Xã Long Vĩnh|Huyện Bến Cầu, Tây Ninh: Xã Long Chữ; Xã Long Phước
Phường Long Hoa|Thị xã Hòa Thành, Tây Ninh: Phường Long Hoa; Phường Long Thành Bắc; Xã Trường Hòa; Xã Trường Đông; Xã Trường Tây
Xã Long Hựu|Huyện Cần Đước, Long An: Xã Long Hựu Đông; Xã Long Hựu Tây
Xã Long Thuận|Huyện Bến Cầu, Tây Ninh: Xã Long Giang; Xã Long Khánh; Xã Long Thuận
Xã Lương Hòa|Huyện Bến Lức, Long An: Xã Lương Hòa; Xã Tân Bửu
Xã Lộc Ninh|Huyện Dương Minh Châu, Tây Ninh: Xã Phước Minh*; Xã Bến Củi; Xã Lộc Ninh
Xã Mộc Hóa|Huyện Mộc Hóa, Long An: Thị trấn Bình Phong Thạnh; Xã Tân Lập; Xã Tân Thành
Xã Mỹ An|Huyện Thủ Thừa, Long An: Xã Mỹ An; Xã Mỹ Phú
Xã Mỹ Hạnh|Huyện Đức Hòa, Long An: Xã Đức Hòa Thượng*; Xã Mỹ Hạnh Nam; Xã Đức Hòa Đông
Xã Mỹ Lệ|Huyện Cần Đước, Long An: Xã Long Sơn; Xã Tân Trạch; Xã Mỹ Lệ
Xã Mỹ Lộc|Huyện Cần Giuộc, Long An: Xã Mỹ Lộc; Xã Phước Lâm; Xã Thuận Thành
Xã Mỹ Quý|Huyện Đức Huệ, Long An: Xã Mỹ Quý Đông; Xã Mỹ Thạnh Bắc; Xã Mỹ Quý Tây
Xã Mỹ Thạnh|Huyện Thủ Thừa, Long An: Xã Tân Thành*; Xã Mỹ Lạc; Xã Mỹ Thạnh; Xã Bình An
Xã Mỹ Yên|Huyện Bến Lức, Long An: Xã Mỹ Yên; Xã Long Hiệp; Xã Phước Lợi
Xã Nhơn Hòa Lập|Huyện Tân Thạnh, Long An: Xã Nhơn Hòa Lập; Xã Tân Lập; Xã Nhơn Hòa
Xã Nhơn Ninh|Huyện Tân Thạnh, Long An: Xã Tân Thành; Xã Tân Ninh; Xã Nhơn Ninh
Xã Nhựt Tảo|Huyện Thủ Thừa, Long An: Thị trấn Thủ Thừa*; Xã Nhị Thành*|Huyện Tân Trụ, Long An: Xã Tân Bình; Xã Quê Mỹ Thạnh; Xã Lạc Tấn
Phường Ninh Thạnh|Thành phố Tây Ninh, Tây Ninh: Phường Ninh Thạnh|Huyện Dương Minh Châu, Tây Ninh: Xã Bàu Năng; Xã Chà Là*
Xã Ninh Điền|Huyện Châu Thành, Tây Ninh: Xã Thành Long; Xã Ninh Điền
Xã Phước Chỉ|Thị xã Trảng Bàng, Tây Ninh: Xã Phước Bình; Xã Phước Chỉ
Xã Phước Lý|Huyện Cần Giuộc, Long An: Xã Phước Lý; Xã Long Thượng; Xã Phước Hậu
Xã Phước Thạnh|Huyện Gò Dầu, Tây Ninh: Xã Hiệp Thạnh; Xã Phước Thạnh; Xã Phước Trạch
Xã Phước Vinh|Huyện Tân Biên, Tây Ninh: Xã Hòa Hiệp|Huyện Châu Thành, Tây Ninh: Xã Phước Vinh
Xã Phước Vĩnh Tây|Huyện Cần Giuộc, Long An: Xã Phước Vĩnh Tây; Xã Long An; Xã Long Phụng
Xã Rạch Kiến|Huyện Cần Đước, Long An: Xã Long Trạch; Xã Long Khê; Xã Long Hòa
Phường Thanh Điền|Huyện Châu Thành, Tây Ninh: Xã Thanh Điền|Thị xã Hòa Thành, Tây Ninh: Phường Hiệp Tân
Xã Thuận Mỹ|Huyện Châu Thành, Long An: Xã Thuận Mỹ; Xã Thanh Phú Long; Xã Thanh Vĩnh Đông
Xã Thạnh Bình|Huyện Tân Biên, Tây Ninh: Xã Thạnh Bình; Xã Tân Phong*
Xã Thạnh Hóa|Huyện Thạnh Hóa, Long An: Thị trấn Thạnh Hóa; Xã Thủy Tây; Xã Thạnh An
Xã Thạnh Lợi|Huyện Bến Lức, Long An: Xã Thạnh Lợi; Xã Lương Bình; Xã Thạnh Hòa
Xã Thạnh Phước|Huyện Thạnh Hóa, Long An: Xã Thạnh Phước; Xã Thạnh Phú; Xã Thuận Nghĩa Hòa
Xã Thạnh Đức|Huyện Gò Dầu, Tây Ninh: Xã Thạnh Đức; Xã Cẩm Giang
Xã Thủ Thừa|Huyện Thủ Thừa, Long An: Thị trấn Thủ Thừa*; Xã Tân Thành*; Xã Nhị Thành*; Xã Bình Thạnh*
Xã Truông Mít|Huyện Dương Minh Châu, Tây Ninh: Xã Truông Mít|Huyện Gò Dầu, Tây Ninh: Xã Bàu Đồn
Xã Trà Vong|Huyện Tân Biên, Tây Ninh: Xã Mỏ Công*; Xã Trà Vong*
Phường Trảng Bàng|Thị xã Trảng Bàng, Tây Ninh: Phường Trảng Bàng; Phường An Hòa
Xã Tuyên Bình|Huyện Vĩnh Hưng, Long An: Xã Thái Bình Trung*; Xã Vĩnh Bình*; Xã Vĩnh Thuận*; Xã Tuyên Bình; Xã Tuyên Bình Tây
Xã Tuyên Thạnh|Thị xã Kiến Tường, Long An: Xã Tuyên Thạnh; Xã Thạnh Hưng|Huyện Tân Thạnh, Long An: Xã Bắc Hòa*
Phường Tân An|Thành phố Tân An, Long An: Phường 7; Xã Nhơn Thạnh Trung; Xã Bình Tâm; Xã An Vĩnh Ngãi
Xã Tân Biên|Huyện Tân Biên, Tây Ninh: Thị trấn Tân Biên; Xã Tân Bình; Xã Thạnh Tây
Xã Tân Châu|Huyện Tân Châu, Tây Ninh: Thị trấn Tân Châu; Xã Suối Dây*; Xã Thạnh Đông; Xã Tân Phú*
Xã Tân Hòa|Huyện Tân Châu, Tây Ninh: Xã Tân Hòa; Xã Suối Ngô
Xã Tân Hưng|Huyện Tân Hưng, Long An: Thị trấn Tân Hưng; Xã Vĩnh Thạnh; Xã Vĩnh Lợi
Xã Tân Hội|Huyện Tân Châu, Tây Ninh: Xã Tân Hội; Xã Tân Hiệp
Xã Tân Long|Huyện Thủ Thừa, Long An: Xã Long Thạnh; Xã Long Thuận; Xã Tân Long
Xã Tân Lân|Huyện Cần Đước, Long An: Xã Tân Lân; Xã Phước Đông
Xã Tân Lập|Huyện Tân Biên, Tây Ninh: Xã Tân Lập; Xã Thạnh Bắc
Phường Tân Ninh|Thành phố Tây Ninh, Tây Ninh: Phường 1; Phường 3; Phường 4; Phường Hiệp Ninh; Phường 2|Huyện Châu Thành, Tây Ninh: Xã Thái Bình*
Xã Tân Phú|Huyện Tân Biên, Tây Ninh: Xã Tân Phong*; Xã Mỏ Công*; Xã Trà Vong*|Huyện Tân Châu, Tây Ninh: Xã Tân Phú*; Xã Tân Hưng
Xã Tân Thành|Huyện Tân Châu, Tây Ninh: Xã Suối Dây*; Xã Tân Thành
Xã Tân Thạnh|Huyện Tân Thạnh, Long An: Thị trấn Tân Thạnh; Xã Kiến Bình; Xã Tân Bình; Xã Tân Hòa
Xã Tân Trụ|Huyện Tân Trụ, Long An: Thị trấn Tân Trụ; Xã Bình Trinh Đông; Xã Bình Lãng; Xã Bình Tịnh
Xã Tân Tây|Huyện Thạnh Hóa, Long An: Xã Thủy Đông; Xã Tân Tây; Xã Tân Đông
Xã Tân Tập|Huyện Cần Giuộc, Long An: Xã Phước Vĩnh Đông; Xã Đông Thạnh; Xã Tân Tập
Xã Tân Đông|Huyện Tân Châu, Tây Ninh: Xã Tân Hà; Xã Tân Đông
Xã Tầm Vu|Huyện Châu Thành, Long An: Thị trấn Tầm Vu; Xã Phú Ngãi Trị; Xã Hiệp Thạnh; Xã Phước Tân Hưng
Xã Vàm Cỏ|Huyện Tân Trụ, Long An: Xã Tân Phước Tây; Xã Đức Tân; Xã Nhựt Ninh
Xã Vĩnh Châu|Huyện Tân Hưng, Long An: Xã Vĩnh Đại; Xã Vĩnh Châu A; Xã Vĩnh Bửu
Xã Vĩnh Công|Huyện Châu Thành, Long An: Xã Bình Quới; Xã Hòa Phú; Xã Vĩnh Công
Xã Vĩnh Hưng|Huyện Vĩnh Hưng, Long An: Thị trấn Vĩnh Hưng; Xã Khánh Hưng*; Xã Thái Trị*; Xã Vĩnh Trị*; Xã Thái Bình Trung*; Xã Vĩnh Bình*; Xã Vĩnh Thuận*
Xã Vĩnh Thạnh|Huyện Tân Hưng, Long An: Xã Thạnh Hưng; Xã Hưng Thạnh; Xã Vĩnh Châu B
Xã Đông Thành|Huyện Đức Huệ, Long An: Thị trấn Đông Thành; Xã Mỹ Thạnh Tây; Xã Mỹ Thạnh Đông; Xã Mỹ Bình
Xã Đức Huệ|Huyện Đức Huệ, Long An: Xã Bình Thành; Xã Bình Hòa Bắc; Xã Bình Hòa Nam
Xã Đức Hòa|Huyện Đức Hòa, Long An: Thị trấn Đức Hòa; Xã Đức Hòa Hạ; Xã Hựu Thạnh
Xã Đức Lập|Huyện Đức Hòa, Long An: Xã Đức Lập Hạ; Xã Mỹ Hạnh Bắc; Xã Đức Hòa Thượng*
''',
    'Vĩnh Long': '''
Xã An Bình|Huyện Long Hồ, Vĩnh Long: Xã Đồng Phú; Xã Bình Hòa Phước; Xã Hòa Ninh; Xã An Bình
Xã An Hiệp|Huyện Ba Tri, Bến Tre: Xã Tân Hưng; Xã An Ngãi Tây; Xã An Hiệp
Phường An Hội|Thành phố Bến Tre, Bến Tre: Phường An Hội; Xã Mỹ Thạnh An; Xã Phú Nhuận|Huyện Giồng Trôm, Bến Tre: Xã Sơn Phú
Xã An Ngãi Trung|Huyện Ba Tri, Bến Tre: Xã An Phú Trung; Xã Mỹ Thạnh; Xã An Ngãi Trung
Xã An Phú Tân|Huyện Cầu Kè, Trà Vinh: Xã An Phú Tân; Xã Hòa Tân
Xã An Qui|Huyện Thạnh Phú, Bến Tre: Xã An Thuận; Xã An Qui; Xã An Nhơn
Xã An Trường|Huyện Càng Long, Trà Vinh: Xã An Trường A; Xã An Trường; Xã Tân Bình
Xã An Định|Huyện Mỏ Cày Nam, Bến Tre: Xã An Định; Xã Tân Trung; Xã Minh Đức
Xã Ba Tri|Huyện Ba Tri, Bến Tre: Thị trấn Ba Tri; Xã An Bình Tây; Xã Vĩnh Hòa; Xã Vĩnh An; Xã An Đức
Phường Bình Minh|Thị xã Bình Minh, Vĩnh Long: Phường Cái Vồn*; Phường Thành Phước*; Xã Thuận An
Xã Bình Phú|Huyện Càng Long, Trà Vinh: Xã Bình Phú; Xã Phương Thạnh; Xã Đại Phúc
Xã Bình Phước|Huyện Mang Thít, Vĩnh Long: Xã Long Mỹ; Xã Hòa Tịnh; Xã Bình Phước
Xã Bình Đại|Huyện Bình Đại, Bến Tre: Thị trấn Bình Đại; Xã Bình Thới; Xã Bình Thắng
Xã Bảo Thạnh|Huyện Ba Tri, Bến Tre: Xã Bảo Thạnh; Xã Bảo Thuận
Phường Bến Tre|Thành phố Bến Tre, Bến Tre: Phường 7; Xã Bình Phú|Huyện Mỏ Cày Bắc, Bến Tre: Xã Thanh Tân
Xã Châu Hòa|Huyện Giồng Trôm, Bến Tre: Xã Châu Hòa; Xã Lương Quới; Xã Châu Bình
Xã Châu Hưng|Huyện Bình Đại, Bến Tre: Xã Long Hòa; Xã Châu Hưng; Xã Thới Lai
Xã Châu Thành|Huyện Châu Thành, Trà Vinh: Thị trấn Châu Thành; Xã Đa Lộc; Xã Mỹ Chánh; Xã Thanh Mỹ
Xã Chợ Lách|Huyện Chợ Lách, Bến Tre: Thị trấn Chợ Lách; Xã Hòa Nghĩa; Xã Long Thới
Xã Càng Long|Huyện Càng Long, Trà Vinh: Thị trấn Càng Long; Xã Mỹ Cẩm; Xã Nhị Long Phú
Xã Cái Ngang|Huyện Tam Bình, Vĩnh Long: Xã Tân Lộc; Xã Hậu Lộc; Xã Phú Lộc; Xã Mỹ Lộc
Xã Cái Nhum|Huyện Mang Thít, Vĩnh Long: Xã An Phước; Thị trấn Cái Nhum; Xã Chánh An
Phường Cái Vồn|Huyện Tam Bình, Vĩnh Long: Xã Ngãi Tứ*|Thị xã Bình Minh, Vĩnh Long: Phường Cái Vồn*; Phường Thành Phước*; Xã Mỹ Hòa
Xã Cầu Kè|Huyện Cầu Kè, Trà Vinh: Thị trấn Cầu Kè; Xã Hòa Ân; Xã Châu Điền
Xã Cầu Ngang|Huyện Cầu Ngang, Trà Vinh: Thị trấn Cầu Ngang; Xã Mỹ Hòa; Xã Thuận Hòa
Phường Duyên Hải|Thị xã Duyên Hải, Trà Vinh: Phường 1; Xã Long Toàn; Xã Dân Thành
Xã Giao Long|Huyện Châu Thành, Bến Tre: Xã Quới Sơn; Xã Giao Long; Xã An Phước
Xã Giồng Trôm|Huyện Giồng Trôm, Bến Tre: Thị trấn Giồng Trôm; Xã Bình Hòa; Xã Bình Thành
Xã Hiếu Phụng|Huyện Vũng Liêm, Vĩnh Long: Xã Hiếu Phụng; Xã Hiếu Thuận; Xã Trung An
Xã Hiếu Thành|Huyện Vũng Liêm, Vĩnh Long: Xã Hiếu Nhơn; Xã Hiếu Thành; Xã Hiếu Nghĩa
Xã Hiệp Mỹ|Huyện Cầu Ngang, Trà Vinh: Xã Long Sơn; Xã Hiệp Mỹ Đông; Xã Hiệp Mỹ Tây
Xã Hàm Giang|Huyện Trà Cú, Trà Vinh: Xã Kim Sơn; Xã Hàm Giang; Xã Hàm Tân
Xã Hòa Bình|Huyện Trà Ôn, Vĩnh Long: Xã Xuân Hiệp; Xã Hòa Bình; Xã Thới Hòa
Xã Hòa Hiệp|Huyện Tam Bình, Vĩnh Long: Xã Hòa Thạnh; Xã Hòa Lộc; Xã Hòa Hiệp
Xã Hòa Minh|Huyện Châu Thành, Trà Vinh: Xã Hòa Minh
Phường Hòa Thuận|Thành phố Trà Vinh, Trà Vinh: Phường 5|Huyện Châu Thành, Trà Vinh: Xã Hòa Thuận
Xã Hùng Hòa|Huyện Tiểu Cần, Trà Vinh: Xã Hùng Hòa; Xã Tân Hùng; Xã Ngãi Hùng
Xã Hưng Khánh Trung|Huyện Chợ Lách, Bến Tre: Xã Vĩnh Hòa; Xã Hưng Khánh Trung B|Huyện Mỏ Cày Bắc, Bến Tre: Xã Hưng Khánh Trung A
Xã Hưng Mỹ|Huyện Châu Thành, Trà Vinh: Xã Hòa Lợi; Xã Phước Hảo; Xã Hưng Mỹ
Xã Hưng Nhượng|Huyện Giồng Trôm, Bến Tre: Xã Tân Thanh; Xã Hưng Nhượng; Xã Hưng Lễ
Xã Hương Mỹ|Huyện Mỏ Cày Nam, Bến Tre: Xã Ngãi Đăng; Xã Cẩm Sơn; Xã Hương Mỹ
Phường Long Châu|Thành phố Vĩnh Long, Vĩnh Long: Phường 9; Phường 1; Phường Trường An
Xã Long Hiệp|Huyện Trà Cú, Trà Vinh: Xã Ngọc Biên; Xã Long Hiệp; Xã Tân Hiệp
Xã Long Hòa|Huyện Châu Thành, Trà Vinh: Xã Long Hòa
Xã Long Hồ|Huyện Long Hồ, Vĩnh Long: Xã Long Phước; Thị trấn Long Hồ; Xã Long An
Xã Long Hữu|Thị xã Duyên Hải, Trà Vinh: Xã Long Hữu; Xã Hiệp Thạnh
Xã Long Thành|Huyện Duyên Hải, Trà Vinh: Thị trấn Long Thành; Xã Long Khánh
Xã Long Vĩnh|Huyện Duyên Hải, Trà Vinh: Xã Long Vĩnh
Phường Long Đức|Thành phố Trà Vinh, Trà Vinh: Phường 4; Xã Long Đức
Xã Lưu Nghiệp Anh|Huyện Trà Cú, Trà Vinh: Xã An Quảng Hữu; Xã Lưu Nghiệp Anh
Xã Lương Hòa|Huyện Giồng Trôm, Bến Tre: Xã Phong Nẫm; Xã Lương Hòa
Xã Lương Phú|Huyện Giồng Trôm, Bến Tre: Xã Mỹ Thạnh; Xã Lương Phú; Xã Thuận Điền
Xã Lộc Thuận|Huyện Bình Đại, Bến Tre: Xã Vang Quới Tây; Xã Vang Quới Đông; Xã Lộc Thuận
Xã Lục Sĩ Thành|Huyện Trà Ôn, Vĩnh Long: Xã Phú Thành; Xã Lục Sĩ Thành
Xã Mỏ Cày|Huyện Mỏ Cày Nam, Bến Tre: Thị trấn Mỏ Cày; Xã Đa Phước Hội; Xã Tân Hội; Xã An Thạnh
Xã Mỹ Chánh Hòa|Huyện Ba Tri, Bến Tre: Xã Mỹ Hòa; Xã Mỹ Chánh; Xã Mỹ Nhơn
Xã Mỹ Long|Huyện Cầu Ngang, Trà Vinh: Thị trấn Mỹ Long; Xã Mỹ Long Bắc; Xã Mỹ Long Nam
Xã Mỹ Thuận|Huyện Bình Tân, Vĩnh Long: Xã Thành Trung; Xã Nguyễn Văn Thảnh; Xã Mỹ Thuận
Phường Nguyệt Hóa|Thành phố Trà Vinh, Trà Vinh: Phường 7; Phường 8|Huyện Châu Thành, Trà Vinh: Xã Nguyệt Hóa
Xã Ngãi Tứ|Huyện Tam Bình, Vĩnh Long: Xã Loan Mỹ; Xã Ngãi Tứ*; Xã Bình Ninh|Huyện Trà Ôn, Vĩnh Long: Thị trấn Trà Ôn*
Xã Ngũ Lạc|Huyện Cầu Ngang, Trà Vinh: Xã Thạnh Hòa Sơn|Huyện Duyên Hải, Trà Vinh: Xã Ngũ Lạc
Xã Nhuận Phú Tân|Huyện Mỏ Cày Bắc, Bến Tre: Xã Tân Thanh Tây; Xã Nhuận Phú Tân; Xã Khánh Thạnh Tân
Xã Nhơn Phú|Huyện Mang Thít, Vĩnh Long: Xã Mỹ An; Xã Mỹ Phước; Xã Nhơn Phú
Xã Nhị Long|Huyện Càng Long, Trà Vinh: Xã Đại Phước; Xã Nhị Long; Xã Đức Mỹ
Xã Nhị Trường|Huyện Cầu Ngang, Trà Vinh: Xã Hiệp Hòa; Xã Nhị Trường; Xã Trường Thọ
Xã Phong Thạnh|Huyện Cầu Kè, Trà Vinh: Xã Ninh Thới; Xã Phong Phú; Xã Phong Thạnh
Phường Phú Khương|Thành phố Bến Tre, Bến Tre: Phường Phú Khương; Phường 8; Xã Phú Hưng; Xã Nhơn Thạnh
Xã Phú Phụng|Huyện Chợ Lách, Bến Tre: Xã Phú Phụng; Xã Sơn Định; Xã Vĩnh Bình
Xã Phú Quới|Huyện Long Hồ, Vĩnh Long: Xã Lộc Hòa; Xã Phú Quới; Xã Thạnh Quới; Xã Hòa Phú
Xã Phú Thuận|Huyện Bình Đại, Bến Tre: Xã Tam Hiệp; Xã Long Định; Xã Phú Thuận
Phường Phú Tân|Thành phố Bến Tre, Bến Tre: Phường Phú Tân|Huyện Châu Thành, Bến Tre: Xã Phước Thạnh; Xã Hữu Định
Xã Phú Túc|Huyện Châu Thành, Bến Tre: Xã Tân Thạch; Thị trấn Châu Thành; Xã Phú Túc; Xã Tường Đa
Phường Phước Hậu|Thành phố Vĩnh Long, Vĩnh Long: Phường 4; Phường 3|Huyện Long Hồ, Vĩnh Long: Xã Phước Hậu
Xã Phước Long|Huyện Giồng Trôm, Bến Tre: Xã Phước Long; Xã Hưng Phong; Xã Long Mỹ
Xã Phước Mỹ Trung|Huyện Mỏ Cày Bắc, Bến Tre: Xã Phú Mỹ; Xã Thạnh Ngãi; Xã Tân Phú Tây; Thị trấn Phước Mỹ Trung
Xã Quới An|Huyện Vũng Liêm, Vĩnh Long: Xã Tân Quới Trung; Xã Quới An; Xã Trung Thành Tây
Xã Quới Thiện|Huyện Vũng Liêm, Vĩnh Long: Xã Quới Thiện; Xã Thanh Bình
Xã Quới Điền|Huyện Thạnh Phú, Bến Tre: Xã Quới Điền; Xã Mỹ Hưng; Xã Hòa Lợi
Xã Song Lộc|Huyện Châu Thành, Trà Vinh: Xã Lương Hòa A; Xã Lương Hòa; Xã Song Lộc
Xã Song Phú|Huyện Tam Bình, Vĩnh Long: Xã Phú Thịnh; Xã Song Phú; Xã Tân Phú; Xã Long Phú
Phường Sơn Đông|Thành phố Bến Tre, Bến Tre: Phường 6; Xã Sơn Đông|Huyện Châu Thành, Bến Tre: Xã Tam Phước
Xã Tam Bình|Huyện Tam Bình, Vĩnh Long: Thị trấn Tam Bình*; Xã Mỹ Thạnh Trung
Xã Tam Ngãi|Huyện Cầu Kè, Trà Vinh: Xã Tam Ngãi; Xã Thông Hòa; Xã Thạnh Phú
Phường Thanh Đức|Thành phố Vĩnh Long, Vĩnh Long: Phường 5|Huyện Long Hồ, Vĩnh Long: Xã Thanh Đức
Xã Thành Thới|Huyện Mỏ Cày Nam, Bến Tre: Xã Thành Thới B; Xã An Thới; Xã Thành Thới A
Xã Thạnh Hải|Huyện Thạnh Phú, Bến Tre: Xã An Điền; Xã Thạnh Hải
Xã Thạnh Phong|Huyện Thạnh Phú, Bến Tre: Xã Giao Thạnh; Xã Thạnh Phong
Xã Thạnh Phú|Huyện Thạnh Phú, Bến Tre: Thị trấn Thạnh Phú; Xã An Thạnh; Xã Bình Thạnh; Xã Mỹ An
Xã Thạnh Phước|Huyện Bình Đại, Bến Tre: Xã Đại Hòa Lộc; Xã Thạnh Phước
Xã Thạnh Trị|Huyện Bình Đại, Bến Tre: Xã Định Trung; Xã Phú Long; Xã Thạnh Trị
Xã Thới Thuận|Huyện Bình Đại, Bến Tre: Xã Thừa Đức; Xã Thới Thuận
Xã Tiên Thủy|Huyện Châu Thành, Bến Tre: Xã Thành Triệu; Xã Quới Thành; Thị trấn Tiên Thủy
Xã Tiểu Cần|Huyện Tiểu Cần, Trà Vinh: Thị trấn Tiểu Cần; Xã Phú Cần; Xã Hiếu Trung
Xã Trung Hiệp|Huyện Vũng Liêm, Vĩnh Long: Xã Trung Chánh; Xã Tân An Luông; Xã Trung Hiệp
Xã Trung Ngãi|Huyện Vũng Liêm, Vĩnh Long: Xã Trung Thành Đông; Xã Trung Ngãi; Xã Trung Nghĩa
Xã Trung Thành|Huyện Vũng Liêm, Vĩnh Long: Thị trấn Vũng Liêm; Xã Trung Thành; Xã Trung Hiếu
Xã Trà Côn|Huyện Tam Bình, Vĩnh Long: Thị trấn Tam Bình*|Huyện Trà Ôn, Vĩnh Long: Xã Nhơn Bình; Xã Trà Côn; Xã Tân Mỹ
Xã Trà Cú|Huyện Trà Cú, Trà Vinh: Thị trấn Trà Cú; Xã Ngãi Xuyên; Xã Thanh Sơn
Phường Trà Vinh|Thành phố Trà Vinh, Trà Vinh: Phường 1; Phường 3; Phường 9
Xã Trà Ôn|Huyện Trà Ôn, Vĩnh Long: Thị trấn Trà Ôn*; Xã Tích Thiện
Phường Trường Long Hòa|Thị xã Duyên Hải, Trà Vinh: Phường 2; Xã Trường Long Hòa
Xã Tân An|Huyện Càng Long, Trà Vinh: Xã Huyền Hội; Xã Tân An
Xã Tân Hào|Huyện Giồng Trôm, Bến Tre: Xã Tân Hào; Xã Tân Lợi Thạnh; Xã Thạnh Phú Đông
Xã Tân Hòa|Huyện Tiểu Cần, Trà Vinh: Thị trấn Cầu Quan; Xã Long Thới; Xã Tân Hòa
Phường Tân Hạnh|Thành phố Vĩnh Long, Vĩnh Long: Phường 8|Huyện Long Hồ, Vĩnh Long: Xã Tân Hạnh
Xã Tân Long Hội|Huyện Mang Thít, Vĩnh Long: Xã Tân An Hội; Xã Tân Long; Xã Tân Long Hội
Xã Tân Lược|Huyện Bình Tân, Vĩnh Long: Xã Tân Thành; Xã Tân An Thạnh; Xã Tân Lược
Phường Tân Ngãi|Thành phố Vĩnh Long, Vĩnh Long: Phường Tân Ngãi; Phường Tân Hòa; Phường Tân Hội
Xã Tân Phú|Huyện Châu Thành, Bến Tre: Xã Phú Đức; Xã Tân Phú; Xã Tiên Long
Xã Tân Quới|Huyện Bình Tân, Vĩnh Long: Xã Thành Lợi; Xã Tân Bình; Thị trấn Tân Quới
Xã Tân Thành Bình|Huyện Mỏ Cày Bắc, Bến Tre: Xã Tân Thành Bình; Xã Thành An; Xã Hòa Lộc; Xã Tân Bình
Xã Tân Thủy|Huyện Ba Tri, Bến Tre: Xã Tân Thủy; Xã An Hòa Tây; Thị trấn Tiệm Tôm
Xã Tân Xuân|Huyện Ba Tri, Bến Tre: Xã Tân Xuân; Xã Phước Ngãi; Xã Phú Lễ
Xã Tập Ngãi|Huyện Tiểu Cần, Trà Vinh: Xã Hiếu Tử; Xã Tập Ngãi
Xã Tập Sơn|Huyện Trà Cú, Trà Vinh: Xã Phước Hưng; Xã Tập Sơn; Xã Tân Sơn
Xã Vinh Kim|Huyện Cầu Ngang, Trà Vinh: Xã Vinh Kim; Xã Kim Hòa
Xã Vĩnh Thành|Huyện Chợ Lách, Bến Tre: Xã Phú Sơn; Xã Tân Thiềng; Xã Vĩnh Thành
Xã Vĩnh Xuân|Huyện Trà Ôn, Vĩnh Long: Xã Hựu Thành; Xã Vĩnh Xuân; Xã Thuận Thới
Xã Đôn Châu|Huyện Duyên Hải, Trà Vinh: Xã Đôn Xuân; Xã Đôn Châu
Xã Đông Hải|Huyện Duyên Hải, Trà Vinh: Xã Đông Hải
Phường Đông Thành|Thị xã Bình Minh, Vĩnh Long: Xã Đông Thạnh; Xã Đông Bình; Phường Đông Thuận; Xã Đông Thành
Xã Đại An|Huyện Trà Cú, Trà Vinh: Thị trấn Định An; Xã Đại An; Xã Định An
Xã Đại Điền|Huyện Thạnh Phú, Bến Tre: Xã Phú Khánh; Xã Đại Điền; Xã Tân Phong; Xã Thới Thạnh
Xã Đồng Khởi|Huyện Mỏ Cày Nam, Bến Tre: Xã Định Thủy; Xã Phước Hiệp; Xã Bình Khánh
''',
    'Điện Biên': '''
Xã Búng Lao|Huyện Tuần Giáo, Điện Biên: Xã Chiềng Đông|Huyện Mường Ảng, Điện Biên: Xã Ẳng Tở; Xã Búng Lao
Xã Chiềng Sinh|Huyện Tuần Giáo, Điện Biên: Xã Mường Thín; Xã Nà Sáy; Xã Mường Khong; Xã Chiềng Sinh
Xã Chà Tở|Huyện Nậm Pồ, Điện Biên: Xã Nậm Khăn; Xã Chà Tở
Xã Mường Chà|Huyện Nậm Pồ, Điện Biên: Xã Nậm Tin; Xã Pa Tần; Xã Chà Cang; Xã Chà Nưa
Phường Mường Lay|Thị Xã Mường Lay, Điện Biên: Phường Sông Đà; Phường Na Lay; Xã Lay Nưa|Huyện Mường Chà, Điện Biên: Xã Sá Tổng
Xã Mường Luân|Huyện Điện Biên Đông, Điện Biên: Xã Chiềng Sơ; Xã Mường Luân; Xã Luân Giói
Xã Mường Lạn|Huyện Mường Ảng, Điện Biên: Xã Xuân Lao; Xã Nặm Lịch; Xã Mường Lạn
Xã Mường Mùn|Huyện Tuần Giáo, Điện Biên: Xã Mùn Chung; Xã Mường Mùn; Xã Pú Xi
Xã Mường Nhà|Huyện Điện Biên, Điện Biên: Xã Mường Nhà; Xã Mường Lói; Xã Phu Luông
Xã Mường Nhé|Huyện Mường Nhé, Điện Biên: Xã Chung Chải; Xã Mường Nhé; Xã Nậm Vì
Xã Mường Phăng|Thành phố Điện Biên Phủ, Điện Biên: Xã Nà Nhạn; Xã Mường Phăng; Xã Pá Khoang
Xã Mường Pồn|Huyện Mường Chà, Điện Biên: Xã Mường Mươn|Huyện Điện Biên, Điện Biên: Xã Mường Pồn
Phường Mường Thanh|Thành phố Điện Biên Phủ, Điện Biên: Phường Noong Bua; Phường Nam Thanh|Huyện Điện Biên, Điện Biên: Xã Thanh Xương
Xã Mường Toong|Huyện Mường Nhé, Điện Biên: Xã Mường Toong; Xã Huổi Lếch
Xã Mường Tùng|Huyện Mường Chà, Điện Biên: Xã Mường Tùng; Xã Huổi Lèng
Xã Mường Ảng|Huyện Mường Ảng, Điện Biên: Thị trấn Mường Ảng; Xã Ẳng Nưa; Xã Ẳng Cang
Xã Na Sang|Huyện Mường Chà, Điện Biên: Thị trấn Mường Chà; Xã Sa Lông; Xã Ma Thì Hồ; Xã Na Sang
Xã Na Son|Huyện Điện Biên Đông, Điện Biên: Thị trấn Điện Biên Đông; Xã Na Son; Xã Keo Lôm
Xã Nà Bủng|Huyện Nậm Pồ, Điện Biên: Xã Nà Bủng; Xã Vàng Đán
Xã Nà Hỳ|Huyện Nậm Pồ, Điện Biên: Xã Nà Khoa; Xã Nà Hỳ; Xã Nậm Nhừ; Xã Nậm Chua
Xã Nà Tấu|Thành phố Điện Biên Phủ, Điện Biên: Xã Nà Tấu|Huyện Mường Ảng, Điện Biên: Xã Mường Đăng; Xã Ngối Cáy
Xã Núa Ngam|Huyện Điện Biên, Điện Biên: Xã Núa Ngam; Xã Hẹ Muông; Xã Na Tông
Xã Nậm Kè|Huyện Mường Nhé, Điện Biên: Xã Pá Mỳ; Xã Nậm Kè
Xã Nậm Nèn|Huyện Mường Chà, Điện Biên: Xã Huổi Mí; Xã Nậm Nèn
Xã Pa Ham|Huyện Mường Chà, Điện Biên: Xã Hừa Ngài; Xã Pa Ham
Xã Phình Giàng|Huyện Điện Biên Đông, Điện Biên: Xã Phình Giàng; Xã Pú Hồng
Xã Pu Nhi|Huyện Điện Biên Đông, Điện Biên: Xã Pu Nhi; Xã Nong U
Xã Pú Nhung|Huyện Tuần Giáo, Điện Biên: Xã Rạng Đông; Xã Ta Ma; Xã Pú Nhung
Xã Quài Tở|Huyện Tuần Giáo, Điện Biên: Xã Tỏa Tình; Xã Quài Tở; Xã Tênh Phông
Xã Quảng Lâm|Huyện Mường Nhé, Điện Biên: Xã Quảng Lâm|Huyện Nậm Pồ, Điện Biên: Xã Na Cô Sa
Xã Sam Mứn|Huyện Điện Biên, Điện Biên: Xã Pom Lót; Xã Na Ư
Xã Si Pa Phìn|Huyện Nậm Pồ, Điện Biên: Xã Phìn Hồ; Xã Si Pa Phìn
Xã Sáng Nhè|Huyện Tủa Chùa, Điện Biên: Xã Xá Nhè; Xã Mường Đun|Huyện Tuần Giáo, Điện Biên: Xã Phình Sáng
Xã Sín Chải|Huyện Tủa Chùa, Điện Biên: Xã Sín Chải; Xã Tả Sìn Thàng; Xã Lao Xả Phình
Xã Sín Thầu|Huyện Mường Nhé, Điện Biên: Xã Sín Thầu; Xã Sen Thượng; Xã Leng Su Sìn
Xã Sính Phình|Huyện Tủa Chùa, Điện Biên: Xã Tả Phìn; Xã Trung Thu; Xã Sính Phình
Xã Thanh An|Huyện Điện Biên, Điện Biên: Xã Thanh An; Xã Noong Hẹt; Xã Sam Mứn
Xã Thanh Nưa|Huyện Điện Biên, Điện Biên: Xã Thanh Nưa; Xã Hua Thanh; Xã Thanh Luông; Xã Thanh Hưng; Xã Thanh Chăn
Xã Thanh Yên|Huyện Điện Biên, Điện Biên: Xã Pa Thơm; Xã Thanh Yên; Xã Noong Luống
Xã Tuần Giáo|Huyện Tuần Giáo, Điện Biên: Thị trấn Tuần Giáo; Xã Quài Nưa; Xã Quài Cang
Xã Tìa Dình|Huyện Điện Biên Đông, Điện Biên: Xã Tìa Dình; Xã Háng Lìa
Xã Tủa Chùa|Huyện Tủa Chùa, Điện Biên: Thị trấn Tủa Chùa; Xã Mường Báng|Huyện Tuần Giáo, Điện Biên: Xã Nà Tòng
Xã Tủa Thàng|Huyện Tủa Chùa, Điện Biên: Xã Huổi Só; Xã Tủa Thàng
Xã Xa Dung|Huyện Điện Biên Đông, Điện Biên: Xã Phì Nhừ; Xã Xa Dung
Phường Điện Biên Phủ|Thành phố Điện Biên Phủ, Điện Biên: Phường Him Lam; Phường Thanh Bình; Phường Tân Thanh; Phường Mường Thanh; Phường Thanh Trường; Xã Thanh Minh
''',
    'Đà Nẵng': '''
Phường An Hải|Quận Sơn Trà, Đà Nẵng: Phường An Hải Bắc; Phường Phước Mỹ; Phường An Hải Nam
Phường An Khê|Quận Thanh Khê, Đà Nẵng: Phường An Khê|Quận Cẩm Lệ, Đà Nẵng: Phường Hòa Phát; Phường Hòa An
Phường An Thắng|Thị xã Điện Bàn, Quảng Nam: Phường Điện Thắng Trung; Phường Điện Thắng Nam; Phường Điện An
Xã Avương|Huyện Tây Giang, Quảng Nam: Xã Bha Lêê; Xã A Vương
Xã Bà Nà|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Ninh; Xã Hòa Nhơn
Phường Bàn Thạch|Thành phố Tam Kỳ, Quảng Nam: Phường Tân Thạnh; Xã Tam Thăng; Phường Hòa Thuận
Xã Bến Giằng|Huyện Nam Giang, Quảng Nam: Xã Tà Pơơ; Xã Tà Bhing; Xã Cà Dy
Xã Bến Hiên|Huyện Đông Giang, Quảng Nam: Xã Mà Cooih; Xã Kà Dăng
Xã Chiên Đàn|Huyện Phú Ninh, Quảng Nam: Thị trấn Phú Thịnh; Xã Tam Đàn; Xã Tam Thái
Phường Cẩm Lệ|Quận Cẩm Lệ, Đà Nẵng: Phường Khuê Trung; Phường Hòa Thọ Tây; Phường Hòa Thọ Đông
Xã Duy Nghĩa|Huyện Duy Xuyên, Quảng Nam: Xã Duy Thành; Xã Duy Nghĩa; Xã Duy Hải
Xã Duy Xuyên|Huyện Duy Xuyên, Quảng Nam: Xã Duy Trinh; Xã Duy Sơn; Xã Duy Trung
Xã Gò Nổi|Thị xã Điện Bàn, Quảng Nam: Xã Điện Quang; Xã Điện Trung; Xã Điện Phong
Xã Hiệp Đức|Huyện Hiệp Đức, Quảng Nam: Xã Quế Tân; Thị trấn Tân Bình; Xã Quế Lưu
Đặc khu Hoàng Sa|Huyện Hoàng Sa, Đà Nẵng: Huyện Hoàng Sa
Xã Hà Nha|Huyện Đại Lộc, Quảng Nam: Xã Đại Hồng; Xã Đại Đồng; Xã Đại Quang
Phường Hòa Cường|Quận Hải Châu, Đà Nẵng: Phường Hòa Thuận Tây; Phường Bình Thuận; Phường Hòa Cường Bắc; Phường Hòa Cường Nam
Phường Hòa Khánh|Quận Liên Chiểu, Đà Nẵng: Phường Hòa Khánh Nam; Phường Hòa Minh|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Sơn
Xã Hòa Tiến|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Tiến; Xã Hòa Khương
Xã Hòa Vang|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Phú; Xã Hòa Phong
Phường Hòa Xuân|Quận Cẩm Lệ, Đà Nẵng: Phường Hòa Xuân|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Châu; Xã Hòa Phước
Xã Hùng Sơn|Huyện Tây Giang, Quảng Nam: Xã Ch'ơm; Xã Ga Ri; Xã A Xan; Xã Tr'Hy
Phường Hương Trà|Thành phố Tam Kỳ, Quảng Nam: Phường Hòa Hương; Phường An Sơn; Xã Tam Ngọc
Phường Hải Châu|Quận Hải Châu, Đà Nẵng: Phường Thanh Bình; Phường Thuận Phước; Phường Thạch Thang; Phường Hải Châu; Phường Phước Ninh
Phường Hải Vân|Quận Liên Chiểu, Đà Nẵng: Phường Hòa Hiệp Bắc; Phường Hòa Hiệp Nam|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Bắc; Xã Hòa Liên*
Phường Hội An|Thành phố Hội An, Quảng Nam: Phường Minh An; Phường Cẩm Phô; Phường Sơn Phong; Xã Cẩm Kim; Phường Cẩm Nam
Phường Hội An Tây|Thành phố Hội An, Quảng Nam: Phường Tân An; Phường Thanh Hà; Phường Cẩm An; Xã Cẩm Hà
Phường Hội An Đông|Thành phố Hội An, Quảng Nam: Phường Cẩm Châu; Phường Cửa Đại; Xã Cẩm Thanh
Xã Khâm Đức|Huyện Phước Sơn, Quảng Nam: Thị trấn Khâm Đức; Xã Phước Xuân
Xã La Dêê|Huyện Nam Giang, Quảng Nam: Xã La Dêê; Xã Đắc Tôi
Xã La Êê|Huyện Nam Giang, Quảng Nam: Xã La Êê; Xã Chơ Chun
Phường Liên Chiểu|Quận Liên Chiểu, Đà Nẵng: Phường Hòa Khánh Bắc|Huyện Hòa Vang, Đà Nẵng: Xã Hòa Liên*
Xã Lãnh Ngọc|Huyện Tiên Phước, Quảng Nam: Xã Tiên Lãnh; Xã Tiên Ngọc; Xã Tiên Hiệp
Xã Nam Giang|Huyện Nam Giang, Quảng Nam: Xã Zuôih; Xã Chà Vàl
Xã Nam Phước|Huyện Duy Xuyên, Quảng Nam: Thị trấn Nam Phước; Xã Duy Phước; Xã Duy Vinh
Xã Nam Trà My|Huyện Nam Trà My, Quảng Nam: Xã Trà Mai; Xã Trà Don
Phường Ngũ Hành Sơn|Quận Ngũ Hành Sơn, Đà Nẵng: Phường Mỹ An; Phường Khuê Mỹ; Phường Hòa Quý; Phường Hòa Hải
Xã Nông Sơn|Huyện Quế Sơn, Quảng Nam: Thị trấn Trung Phước; Xã Quế Lộc
Xã Núi Thành|Huyện Núi Thành, Quảng Nam: Thị trấn Núi Thành; Xã Tam Hiệp; Xã Tam Giang; Xã Tam Quang; Xã Tam Nghĩa
Xã Phú Ninh|Huyện Phú Ninh, Quảng Nam: Xã Tam Đại; Xã Tam Dân; Xã Tam Lãnh
Xã Phú Thuận|Huyện Đại Lộc, Quảng Nam: Xã Đại Thạnh; Xã Đại Chánh; Xã Đại Tân; Xã Đại Thắng
Xã Phước Chánh|Huyện Phước Sơn, Quảng Nam: Xã Phước Chánh; Xã Phước Công
Xã Phước Hiệp|Huyện Phước Sơn, Quảng Nam: Xã Phước Hiệp; Xã Phước Hòa
Xã Phước Năng|Huyện Phước Sơn, Quảng Nam: Xã Phước Đức; Xã Phước Năng; Xã Phước Mỹ
Xã Phước Thành|Huyện Phước Sơn, Quảng Nam: Xã Phước Kim; Xã Phước Lộc; Xã Phước Thành
Xã Phước Trà|Huyện Hiệp Đức, Quảng Nam: Xã Sông Trà; Xã Phước Trà; Xã Phước Gia
Phường Quảng Phú|Thành phố Tam Kỳ, Quảng Nam: Phường An Phú; Xã Tam Thanh; Xã Tam Phú
Xã Quế Phước|Huyện Quế Sơn, Quảng Nam: Xã Ninh Phước; Xã Phước Ninh; Xã Quế Lâm
Xã Quế Sơn|Huyện Quế Sơn, Quảng Nam: Thị trấn Đông Phú; Xã Quế Long; Xã Quế Phong; Xã Quế An; Xã Quế Minh
Xã Quế Sơn Trung|Huyện Quế Sơn, Quảng Nam: Xã Quế Hiệp; Xã Quế Thuận; Xã Quế Mỹ; Xã Quế Châu
Xã Sông Kôn|Huyện Đông Giang, Quảng Nam: Xã Sông Kôn; Xã Jơ Ngây; Xã A Ting
Xã Sông Vàng|Huyện Đông Giang, Quảng Nam: Xã Tư; Xã Ba
Xã Sơn Cẩm Hà|Huyện Tiên Phước, Quảng Nam: Xã Tiên Sơn; Xã Tiên Hà; Xã Tiên Châu
Phường Sơn Trà|Quận Sơn Trà, Đà Nẵng: Phường Thọ Quang; Phường Nại Hiên Đông; Phường Mân Thái
Xã Tam Anh|Huyện Núi Thành, Quảng Nam: Xã Tam Anh Bắc; Xã Tam Anh Nam; Xã Tam Hòa
Xã Tam Hải|Huyện Núi Thành, Quảng Nam: Xã Tam Hải
Phường Tam Kỳ|Thành phố Tam Kỳ, Quảng Nam: Phường An Mỹ; Phường An Xuân; Phường Trường Xuân
Xã Tam Mỹ|Huyện Núi Thành, Quảng Nam: Xã Tam Mỹ Tây; Xã Tam Mỹ Đông; Xã Tam Trà
Xã Tam Xuân|Huyện Núi Thành, Quảng Nam: Xã Tam Xuân I; Xã Tam Xuân II; Xã Tam Tiến
Phường Thanh Khê|Quận Thanh Khê, Đà Nẵng: Phường Thanh Khê Tây; Phường Thanh Khê Đông; Phường Xuân Hà; Phường Chính Gián; Phường Thạc Gián
Xã Thu Bồn|Huyện Duy Xuyên, Quảng Nam: Xã Duy Phú; Xã Duy Tân; Xã Duy Hòa; Xã Duy Châu
Xã Thăng An|Huyện Thăng Bình, Quảng Nam: Xã Bình Dương; Xã Bình Giang; Xã Bình Triều; Xã Bình Đào; Xã Bình Minh
Xã Thăng Bình|Huyện Thăng Bình, Quảng Nam: Thị trấn Hà Lam; Xã Bình Nguyên; Xã Bình Phục; Xã Bình Quý
Xã Thăng Phú|Huyện Thăng Bình, Quảng Nam: Xã Bình Phú; Xã Bình Quế
Xã Thăng Trường|Huyện Thăng Bình, Quảng Nam: Xã Bình Sa; Xã Bình Hải; Xã Bình Nam
Xã Thăng Điền|Huyện Thăng Bình, Quảng Nam: Xã Bình Tú; Xã Bình An; Xã Bình Trung
Xã Thượng Đức|Huyện Đại Lộc, Quảng Nam: Xã Đại Sơn; Xã Đại Lãnh; Xã Đại Hưng
Xã Thạnh Bình|Huyện Tiên Phước, Quảng Nam: Xã Tiên Cảnh; Xã Tiên An; Xã Tiên Lộc; Xã Tiên Lập
Xã Thạnh Mỹ|Huyện Nam Giang, Quảng Nam: Thị trấn Thạnh Mỹ
Xã Tiên Phước|Huyện Tiên Phước, Quảng Nam: Thị trấn Tiên Kỳ; Xã Tiên Mỹ; Xã Tiên Phong; Xã Tiên Thọ
Xã Trà Giáp|Huyện Bắc Trà My, Quảng Nam: Xã Trà Giáp; Xã Trà Ka
Xã Trà Leng|Huyện Nam Trà My, Quảng Nam: Xã Trà Leng; Xã Trà Dơn
Xã Trà Linh|Huyện Nam Trà My, Quảng Nam: Xã Trà Linh; Xã Trà Nam
Xã Trà Liên|Huyện Bắc Trà My, Quảng Nam: Xã Trà Kót; Xã Trà Nú; Xã Trà Đông
Xã Trà My|Huyện Bắc Trà My, Quảng Nam: Thị trấn Trà My; Xã Trà Sơn; Xã Trà Dương; Xã Trà Giang
Xã Trà Tân|Huyện Bắc Trà My, Quảng Nam: Xã Trà Tân; Xã Trà Giác
Xã Trà Tập|Huyện Nam Trà My, Quảng Nam: Xã Trà Tập; Xã Trà Cang
Xã Trà Vân|Huyện Nam Trà My, Quảng Nam: Xã Trà Vân; Xã Trà Vinh
Xã Trà Đốc|Huyện Bắc Trà My, Quảng Nam: Xã Trà Bui; Xã Trà Đốc
Xã Tân Hiệp|Thành phố Hội An, Quảng Nam: Xã Tân Hiệp
Xã Tây Giang|Huyện Tây Giang, Quảng Nam: Xã Lăng; Xã A Nông; Xã A Tiêng; Xã Dang
Xã Tây Hồ|Huyện Phú Ninh, Quảng Nam: Xã Tam Thành; Xã Tam An; Xã Tam Lộc; Xã Tam Phước
Xã Việt An|Huyện Hiệp Đức, Quảng Nam: Xã Quế Thọ; Xã Bình Lâm; Xã Thăng Phước; Xã Bình Sơn
Xã Vu Gia|Huyện Đại Lộc, Quảng Nam: Xã Đại Phong; Xã Đại Minh; Xã Đại Cường
Xã Xuân Phú|Huyện Quế Sơn, Quảng Nam: Xã Quế Xuân 1; Xã Quế Xuân 2; Xã Quế Phú; Thị trấn Hương An
Phường Điện Bàn|Thị xã Điện Bàn, Quảng Nam: Phường Vĩnh Điện; Phường Điện Minh; Phường Điện Phương
Phường Điện Bàn Bắc|Thị xã Điện Bàn, Quảng Nam: Xã Điện Tiến; Xã Điện Hòa; Phường Điện Thắng Bắc
Xã Điện Bàn Tây|Thị xã Điện Bàn, Quảng Nam: Xã Điện Hồng; Xã Điện Thọ; Xã Điện Phước
Phường Điện Bàn Đông|Thị xã Điện Bàn, Quảng Nam: Phường Điện Ngọc; Phường Điện Nam Bắc; Phường Điện Nam Trung; Phường Điện Nam Đông; Phường Điện Dương
Xã Đông Giang|Huyện Đông Giang, Quảng Nam: Thị Trấn Prao; Xã Tà Lu; Xã A Rooi; Xã Zà Hung
Xã Đại Lộc|Huyện Đại Lộc, Quảng Nam: Thị trấn Ái Nghĩa; Xã Đại Nghĩa; Xã Đại Hiệp; Xã Đại An; Xã Đại Hòa
Xã Đắc Pring|Huyện Nam Giang, Quảng Nam: Xã Đắc Pre; Xã Đắc Pring
Xã Đồng Dương|Huyện Thăng Bình, Quảng Nam: Xã Bình Lãnh; Xã Bình Trị; Xã Bình Định
Xã Đức Phú|Huyện Núi Thành, Quảng Nam: Xã Tam Sơn; Xã Tam Thạnh
''',
    'Đắk Lắk': '''
Phường Buôn Hồ|Thị Xã Buôn Hồ, Đắk Lắk: Phường An Lạc; Phường An Bình; Phường Thiện An; Phường Đạt Hiếu; Phường Đoàn Kết; Phường Thống Nhất
Phường Buôn Ma Thuột|Thành phố Buôn Ma Thuột, Đắk Lắk: Phường Thành Công; Phường Tân Lợi; Phường Tân Thành; Phường Tân Tiến; Phường Tự An; Xã Cư ÊBur
Xã Buôn Đôn|Huyện Buôn Đôn, Đắk Lắk: Xã Krông Na
Phường Bình Kiến|Thành phố Tuy Hòa, Phú Yên: Phường 9*; Xã Hòa Kiến; Xã Bình Kiến; Xã An Phú
Xã Cuôr Đăng|Huyện Cư M'gar, Đắk Lắk: Xã Ea Drơng; Xã Cuôr Đăng
Phường Cư Bao|Thị Xã Buôn Hồ, Đắk Lắk: Phường Bình Tân; Xã Bình Thuận; Xã Cư Bao
Xã Cư M'gar|Huyện Cư M'gar, Đắk Lắk: Xã Ea H'đing; Xã Ea KPam; Xã Cư M'gar
Xã Cư M'ta|Huyện M'Đrắk, Đắk Lắk: Xã Cư M'ta; Xã Cư Króa
Xã Cư Prao|Huyện M'Đrắk, Đắk Lắk: Xã Cư Prao; Xã Ea Pil
Xã Cư Pui|Huyện Krông Bông, Đắk Lắk: Xã Hòa Phong; Xã Cư Pui
Xã Cư Pơng|Huyện Krông Búk, Đắk Lắk: Xã Cư Pơng; Xã Ea Sin
Xã Cư Yang|Huyện Ea Kar, Đắk Lắk: Xã Cư Bông; Xã Cư Yang
Xã Dang Kang|Huyện Krông Bông, Đắk Lắk: Xã Dang Kang; Xã Cư KTy; Xã Hòa Thành
Xã Dliê Ya|Huyện Krông Năng, Đắk Lắk: Xã Dliê Ya; Xã Ea Tóh; Xã Ea Tân
Xã Dray Bhăng|Huyện Cư Kuin, Đắk Lắk: Xã Ea BHốk*; Xã Dray Bhăng; Xã Hòa Hiệp
Xã Dur Kmăl|Huyện Krông A Na, Đắk Lắk: Xã Băng A Drênh; Xã Dur KMăl
Xã Ea Bung|Huyện Ea Súp, Đắk Lắk: Xã Ya Tờ Mốt; Xã Ea Bung
Xã Ea Bá|Huyện Sông Hinh, Phú Yên: Xã Ea Bá; Xã Ea Bar*
Xã Ea Drông|Thị Xã Buôn Hồ, Đắk Lắk: Xã Ea Drông; Xã Ea Siên
Xã Ea Drăng|Huyện Ea H'leo, Đắk Lắk: Thị trấn Ea Drăng; Xã Ea Ral; Xã Dliê Yang
Xã Ea H'Leo|Huyện Ea H'leo, Đắk Lắk: Xã Ea H'leo
Xã Ea Hiao|Huyện Ea H'leo, Đắk Lắk: Xã Ea Sol; Xã Ea Hiao
Phường Ea Kao|Thành phố Buôn Ma Thuột, Đắk Lắk: Phường Ea Tam; Xã Ea Kao
Xã Ea Kar|Huyện Ea Kar, Đắk Lắk: Thị trấn Ea Kar; Xã Xuân Phú; Xã Cư Huê; Xã Ea Đar; Xã Ea Kmút; Xã Cư Ni
Xã Ea Khăl|Huyện Ea H'leo, Đắk Lắk: Xã Ea Khal; Xã Ea Tir; Xã Ea Nam
Xã Ea Kiết|Huyện Cư M'gar, Đắk Lắk: Xã Ea Kuêh; Xã Ea Kiết
Xã Ea Kly|Huyện Krông Pắc, Đắk Lắk: Xã KRông Búk; Xã Ea Kly
Xã Ea Knuếc|Huyện Krông Pắc, Đắk Lắk: Xã Ea Kênh; Xã Ea Knuếc; Xã Hòa Đông
Xã Ea Knốp|Huyện Ea Kar, Đắk Lắk: Thị trấn Ea Knốp; Xã Ea Sô; Xã Ea Sar; Xã Ea Tih
Xã Ea Ktur|Huyện Cư Kuin, Đắk Lắk: Xã Ea Ktur; Xã Ea Tiêu; Xã Ea BHốk*
Xã Ea Ly|Huyện Sông Hinh, Phú Yên: Xã Ea Lâm; Xã Ea Bar*; Xã Ea Ly
Xã Ea M'Droh|Huyện Cư M'gar, Đắk Lắk: Xã Ea M'Droh; Xã Quảng Hiệp; Xã Ea M'nang
Xã Ea Na|Huyện Krông A Na, Đắk Lắk: Xã Dray Sáp; Xã Ea Na; Xã Ea Bông
Xã Ea Ning|Huyện Cư Kuin, Đắk Lắk: Xã Ea Ning; Xã Cư Êwi; Xã Ea Hu
Xã Ea Nuôl|Huyện Buôn Đôn, Đắk Lắk: Xã Cuôr KNia; Xã Ea Bar; Xã Ea Nuôl
Xã Ea Phê|Huyện Krông Pắc, Đắk Lắk: Xã Ea Phê; Xã Ea Kuăng; Xã Ea Hiu
Xã Ea Păl|Huyện Ea Kar, Đắk Lắk: Xã Ea Păl; Xã Cư Prông
Xã Ea Riêng|Huyện M'Đrắk, Đắk Lắk: Xã Ea H'MLay; Xã Ea M'Doal; Xã Ea Riêng
Xã Ea Rốk|Huyện Ea Súp, Đắk Lắk: Xã Ia JLơi; Xã Ea Rốk; Xã Cư KBang
Xã Ea Súp|Huyện Ea Súp, Đắk Lắk: Thị trấn Ea Súp; Xã Ea Lê; Xã Cư M'Lan
Xã Ea Trang|Huyện M'Đrắk, Đắk Lắk: Xã Ea Trang
Xã Ea Tul|Huyện Cư M'gar, Đắk Lắk: Xã Ea Tar; Xã Cư Dliê M'nông; Xã Ea Tul
Xã Ea Wer|Huyện Buôn Đôn, Đắk Lắk: Xã Ea Huar; Xã Ea Wer; Xã Tân Hòa
Xã Ea Wy|Huyện Ea H'leo, Đắk Lắk: Xã Ea Wy; Xã Cư A Mung; Xã Cư Mốt
Xã Ea Ô|Huyện Ea Kar, Đắk Lắk: Xã Ea Ô; Xã Cư ELang
Phường Hòa Hiệp|Thị xã Đông Hòa, Phú Yên: Phường Hòa Hiệp Bắc*; Phường Hòa Hiệp Trung; Phường Hòa Hiệp Nam
Xã Hòa Mỹ|Huyện Tây Hòa, Phú Yên: Xã Hòa Mỹ Đông; Xã Hòa Mỹ Tây
Xã Hòa Phú|Thành phố Buôn Ma Thuột, Đắk Lắk: Xã Hòa Phú; Xã Hòa Khánh; Xã Hòa Xuân
Xã Hòa Sơn|Huyện Krông Bông, Đắk Lắk: Xã Yang Reh; Xã Ea Trul; Xã Hòa Sơn
Xã Hòa Thịnh|Huyện Tây Hòa, Phú Yên: Xã Hòa Đồng; Xã Hòa Thịnh
Xã Hòa Xuân|Thị xã Đông Hòa, Phú Yên: Xã Hòa Xuân Đông; Xã Hòa Tâm; Xã Hòa Xuân Nam
Xã Ia Lốp|Huyện Ea Súp, Đắk Lắk: Xã Ia Lốp
Xã Ia Rvê|Huyện Ea Súp, Đắk Lắk: Xã Ia RVê
Xã Krông Ana|Huyện Krông A Na, Đắk Lắk: Thị trấn Buôn Trấp; Xã Bình Hòa; Xã Quảng Điền
Xã Krông Bông|Huyện Krông Bông, Đắk Lắk: Thị trấn Krông Kmar; Xã Hòa Lễ; Xã Khuê Ngọc Điền
Xã Krông Búk|Huyện Krông Búk, Đắk Lắk: Xã Cư Né; Xã Chứ Kbô
Xã Krông Nô|Huyện Lắk, Đắk Lắk: Xã Krông Nô
Xã Krông Năng|Huyện Krông Năng, Đắk Lắk: Thị trấn Krông Năng; Xã Phú Lộc; Xã Ea Hồ
Xã Krông Pắc|Huyện Krông Pắc, Đắk Lắk: Thị trấn Phước An; Xã Ea Yông; Xã Hòa An; Xã Hòa Tiến
Xã Krông Á|Huyện M'Đrắk, Đắk Lắk: Xã Krông Á; Xã Cư San
Xã Liên Sơn Lắk|Huyện Lắk, Đắk Lắk: Thị trấn Liên Sơn; Xã Yang Tao; Xã Bông Krang
Xã M'Drắk|Huyện M'Đrắk, Đắk Lắk: Thị trấn M'Drắk; Xã Ea Lai; Xã Krông Jing
Xã Nam Ka|Huyện Lắk, Đắk Lắk: Xã Nam Ka; Xã Ea Rbin
Xã Phú Hòa 1|Huyện Phú Hòa, Phú Yên: Xã Hòa Hội; Xã Hòa An*; Xã Hòa Định Đông; Thị Trấn Phú Hòa; Xã Hòa Định Tây; Xã Hòa Thắng
Xã Phú Hòa 2|Huyện Phú Hòa, Phú Yên: Xã Hòa Quang Bắc; Xã Hòa Quang Nam; Xã Hòa Trị*
Xã Phú Mỡ|Huyện Đồng Xuân, Phú Yên: Xã Phú Mỡ; Xã Xuân Quang 1
Xã Phú Xuân|Huyện Krông Năng, Đắk Lắk: Xã Ea Púk; Xã Ea Dăh; Xã Phú Xuân
Phường Phú Yên|Thành phố Tuy Hòa, Phú Yên: Phường Phú Thạnh; Phường Phú Đông; Phường Phú Lâm|Huyện Tây Hòa, Phú Yên: Xã Hòa Bình 1*|Thị xã Đông Hòa, Phú Yên: Xã Hòa Thành; Phường Hòa Hiệp Bắc*
Xã Pơng Drang|Huyện Krông Búk, Đắk Lắk: Thị trấn Pơng Drang; Xã Tân Lập; Xã Ea Ngai
Xã Quảng Phú|Huyện Cư M'gar, Đắk Lắk: Thị trấn Ea Pốk; Thị trấn Quảng Phú; Xã Quảng Tiến; Xã Cư Suê
Xã Suối Trai|Huyện Sơn Hòa, Phú Yên: Xã Ea Chà Rang; Xã Krông Pa; Xã Suối Trai
Phường Sông Cầu|Thị xã Sông Cầu, Phú Yên: Phường Xuân Phú; Xã Xuân Thịnh; Xã Xuân Phương; Phường Xuân Yên
Xã Sông Hinh|Huyện Sông Hinh, Phú Yên: Thị trấn Hai Riêng; Xã Ea Bia*; Xã Ea Trol; Xã Sông Hinh
Xã Sơn Hòa|Huyện Sơn Hòa, Phú Yên: Thị trấn Củng Sơn; Xã Sơn Phước; Xã Sơn Nguyên; Xã Suối Bạc; Xã Sơn Hà
Xã Sơn Thành|Huyện Tây Hòa, Phú Yên: Xã Sơn Thành Tây; Xã Sơn Thành Đông; Xã Hòa Phú
Xã Tam Giang|Huyện Krông Năng, Đắk Lắk: Xã Ea Tam; Xã Tam Giang; Xã Cư Klông
Phường Thành Nhất|Thành phố Buôn Ma Thuột, Đắk Lắk: Phường Thành Nhất; Phường Khánh Xuân
Xã Tuy An Bắc|Huyện Tuy An, Phú Yên: Thị trấn Chí Thạnh; Xã An Dân; Xã An Định
Xã Tuy An Nam|Huyện Tuy An, Phú Yên: Xã An Mỹ; Xã An Chấn; Xã An Thọ
Xã Tuy An Tây|Huyện Tuy An, Phú Yên: Xã An Nghiệp; Xã An Xuân; Xã An Lĩnh
Xã Tuy An Đông|Huyện Tuy An, Phú Yên: Xã An Ninh Tây; Xã An Ninh Đông; Xã An Thạch
Phường Tuy Hòa|Thành phố Tuy Hòa, Phú Yên: Phường 1; Phường 2; Phường 9*; Phường 4; Phường 5; Phường 7|Huyện Phú Hòa, Phú Yên: Xã Hòa Trị*; Xã Hòa An*
Phường Tân An|Thành phố Buôn Ma Thuột, Đắk Lắk: Phường Tân An; Xã Hòa Thuận; Xã Ea Tu
Phường Tân Lập|Thành phố Buôn Ma Thuột, Đắk Lắk: Phường Tân Lập; Phường Tân Hòa; Xã Hòa Thắng
Xã Tân Tiến|Huyện Krông Pắc, Đắk Lắk: Xã Tân Tiến; Xã Ea Uy; Xã Ea Yiêng
Xã Tây Hòa|Huyện Tây Hòa, Phú Yên: Xã Hòa Bình 1*; Thị trấn Phú Thứ; Xã Hòa Phong; Xã Hòa Tân Tây
Xã Tây Sơn|Huyện Sơn Hòa, Phú Yên: Xã Phước Tân; Xã Sơn Hội; Xã Cà Lúi
Xã Vân Hòa|Huyện Sơn Hòa, Phú Yên: Xã Sơn Định; Xã Sơn Long; Xã Sơn Xuân
Xã Vụ Bổn|Huyện Krông Pắc, Đắk Lắk: Xã Vụ Bổn
Xã Xuân Cảnh|Thị xã Sông Cầu, Phú Yên: Xã Xuân Bình; Xã Xuân Cảnh
Xã Xuân Lãnh|Huyện Đồng Xuân, Phú Yên: Xã Đa Lộc; Xã Xuân Lãnh
Xã Xuân Lộc|Thị xã Sông Cầu, Phú Yên: Xã Xuân Hải; Xã Xuân Lộc
Xã Xuân Phước|Huyện Đồng Xuân, Phú Yên: Xã Xuân Quang 3; Xã Xuân Phước
Xã Xuân Thọ|Thị xã Sông Cầu, Phú Yên: Xã Xuân Lâm; Xã Xuân Thọ 1; Xã Xuân Thọ 2
Phường Xuân Đài|Thị xã Sông Cầu, Phú Yên: Phường Xuân Thành; Phường Xuân Đài
Xã Yang Mao|Huyện Krông Bông, Đắk Lắk: Xã Cư Drăm; Xã Yang Mao
Xã Ô Loan|Huyện Tuy An, Phú Yên: Xã An Cư; Xã An Hòa Hải; Xã An Hiệp
Phường Đông Hòa|Thị xã Đông Hòa, Phú Yên: Phường Hòa Vinh; Xã Hòa Tân Đông; Phường Hòa Xuân Tây
Xã Đắk Liêng|Huyện Lắk, Đắk Lắk: Xã Đắk Liêng; Xã Buôn Triết; Xã Buôn Tría
Xã Đắk Phơi|Huyện Lắk, Đắk Lắk: Xã Đắk Phơi; Xã Đắk Nuê
Xã Đồng Xuân|Huyện Đồng Xuân, Phú Yên: Thị trấn La Hai; Xã Xuân Long; Xã Xuân Sơn Bắc; Xã Xuân Quang 2; Xã Xuân Sơn Nam
Xã Đức Bình|Huyện Sông Hinh, Phú Yên: Xã Đức Bình Tây; Xã Sơn Giang; Xã Đức Bình Đông; Xã Ea Bia*
''',
    'Đồng Nai': '''
Phường An Lộc|Thị xã Bình Long, Bình Phước: Phường Phú Thịnh; Xã Thanh Lương; Xã Thanh Phú
Xã An Phước|Huyện Long Thành, Đồng Nai: Xã An Phước; Xã Tam An
Xã An Viễn|Huyện Trảng Bom, Đồng Nai: Xã Đồi 61; Xã An Viễn
Phường Biên Hòa|Thành phố Biên Hòa, Đồng Nai: Phường Bửu Hòa; Phường Tân Vạn; Phường Tân Hạnh; Phường Hóa An
Xã Bom Bo|Huyện Bù Đăng, Bình Phước: Xã Bình Minh; Xã Bom Bo
Xã Bàu Hàm|Huyện Trảng Bom, Đồng Nai: Xã Thanh Bình; Xã Cây Gáo; Xã Bàu Hàm; Xã Sông Thao
Xã Bình An|Huyện Long Thành, Đồng Nai: Xã Bình An; Xã Long Đức
Phường Bình Long|Thị xã Bình Long, Bình Phước: Phường Hưng Chiến; Phường An Lộc; Phường Phú Đức|Huyện Hớn Quản, Bình Phước: Xã Thanh Bình
Phường Bình Lộc|Thành phố Long Khánh, Đồng Nai: Xã Bình Lộc; Phường Suối Tre|Huyện Thống Nhất, Đồng Nai: Xã Xuân Thiện
Xã Bình Minh|Huyện Trảng Bom, Đồng Nai: Xã Bắc Sơn; Xã Bình Minh
Phường Bình Phước|Thành phố Đồng Xoài, Bình Phước: Phường Tân Phú; Phường Tân Đồng; Phường Tân Bình; Phường Tân Xuân; Phường Tân Thiện; Xã Tiến Hưng
Xã Bình Tân|Huyện Phú Riềng, Bình Phước: Xã Long Bình; Xã Bình Tân; Xã Long Hưng
Xã Bù Gia Mập|Huyện Bù Gia Mập, Bình Phước: Xã Bù Gia Mập
Xã Bù Đăng|Huyện Bù Đăng, Bình Phước: Thị trấn Đức Phong; Xã Minh Hưng; Xã Đoàn Kết
Phường Bảo Vinh|Thành phố Long Khánh, Đồng Nai: Xã Bảo Quang; Phường Bảo Vinh
Phường Chơn Thành|Thị xã Chơn Thành, Bình Phước: Phường Hưng Long; Phường Thành Tâm; Phường Minh Thành
Xã Cẩm Mỹ|Huyện Cẩm Mỹ, Đồng Nai: Xã Nhân Nghĩa; Thị trấn Long Giao; Xã Xuân Mỹ; Xã Bảo Bình
Phường Dầu Giây|Huyện Thống Nhất, Đồng Nai: Xã Bàu Hàm 2; Xã Hưng Lộc; Xã Lộ 25; Thị trấn Dầu Giây
Xã Gia Kiệm|Huyện Thống Nhất, Đồng Nai: Xã Gia Tân 3; Xã Gia Kiệm; Xã Quang Trung
Phường Hàng Gòn|Thành phố Long Khánh, Đồng Nai: Phường Xuân Tân; Xã Hàng Gòn
Xã Hưng Phước|Huyện Bù Đốp, Bình Phước: Xã Hưng Phước; Xã Phước Thiện
Xã Hưng Thịnh|Huyện Trảng Bom, Đồng Nai: Xã Đông Hòa; Xã Tây Hòa; Xã Trung Hòa; Xã Hưng Thịnh
Phường Hố Nai|Thành phố Biên Hòa, Đồng Nai: Phường Tân Hòa|Huyện Trảng Bom, Đồng Nai: Xã Hố Nai 3
Xã La Ngà|Huyện Định Quán, Đồng Nai: Xã La Ngà; Xã Túc Trưng
Phường Long Bình|Thành phố Biên Hòa, Đồng Nai: Phường Tân Biên; Phường Hố Nai; Phường Long Bình
Xã Long Hà|Huyện Phú Riềng, Bình Phước: Xã Long Hà; Xã Long Tân
Phường Long Hưng|Thành phố Biên Hòa, Đồng Nai: Phường Long Bình Tân; Phường An Hòa; Xã Long Hưng
Phường Long Khánh|Thành phố Long Khánh, Đồng Nai: Phường Xuân Bình; Phường Xuân An; Phường Xuân Hòa; Phường Phú Bình; Xã Bàu Trâm
Xã Long Phước|Huyện Long Thành, Đồng Nai: Xã Bàu Cạn; Xã Long Phước
Phường Long Thành|Huyện Long Thành, Đồng Nai: Thị trấn Long Thành; Xã Lộc An; Xã Bình Sơn; Xã Long An
Xã Lộc Hưng|Huyện Lộc Ninh, Bình Phước: Xã Lộc Điền; Xã Lộc Hưng; Xã Lộc Khánh
Phường Lộc Ninh|Huyện Lộc Ninh, Bình Phước: Thị trấn Lộc Ninh; Xã Lộc Thuận; Xã Lộc Thái
Xã Lộc Quang|Huyện Lộc Ninh, Bình Phước: Xã Lộc Hiệp; Xã Lộc Quang; Xã Lộc Phú
Xã Lộc Thành|Huyện Lộc Ninh, Bình Phước: Xã Lộc Thành; Xã Lộc Thịnh
Xã Lộc Thạnh|Huyện Lộc Ninh, Bình Phước: Xã Lộc Hòa; Xã Lộc Thạnh
Xã Lộc Tấn|Huyện Lộc Ninh, Bình Phước: Xã Lộc Tấn; Xã Lộc Thiện
Phường Minh Hưng|Thị xã Chơn Thành, Bình Phước: Phường Minh Hưng; Phường Minh Long
Xã Minh Đức|Huyện Hớn Quản, Bình Phước: Xã An Phú; Xã Minh Đức; Xã Minh Tâm
Xã Nam Cát Tiên|Huyện Tân Phú, Đồng Nai: Xã Nam Cát Tiên; Xã Phú An
Xã Nghĩa Trung|Huyện Bù Đăng, Bình Phước: Xã Đức Liễu; Xã Nghĩa Trung; Xã Nghĩa Bình
Xã Nha Bích|Thị xã Chơn Thành, Bình Phước: Xã Minh Lập; Xã Nha Bích; Xã Minh Thắng
Phường Nhơn Trạch|Huyện Nhơn Trạch, Đồng Nai: Xã Phước Thiền; Xã Long Tân; Thị trấn Hiệp Phước; Xã Phú Hội; Xã Phú Thạnh
Xã Phú Hòa|Huyện Tân Phú, Đồng Nai: Xã Phú Điền|Huyện Định Quán, Đồng Nai: Xã Phú Lợi; Xã Phú Hòa
Xã Phú Lâm|Huyện Tân Phú, Đồng Nai: Xã Thanh Sơn; Xã Phú Sơn; Xã Phú Lâm; Xã Phú Bình
Xã Phú Lý|Huyện Vĩnh Cửu, Đồng Nai: Xã Phú Lý
Xã Phú Nghĩa|Huyện Bù Gia Mập, Bình Phước: Xã Đức Hạnh; Xã Phú Văn; Xã Phú Nghĩa
Xã Phú Riềng|Huyện Phú Riềng, Bình Phước: Xã Bù Nho; Xã Phú Riềng
Xã Phú Trung|Huyện Phú Riềng, Bình Phước: Xã Phước Tân; Xã Phú Trung
Xã Phú Vinh|Huyện Định Quán, Đồng Nai: Xã Phú Tân; Xã Phú Vinh
Xã Phước An|Huyện Nhơn Trạch, Đồng Nai: Xã Long Thọ; Xã Vĩnh Thanh; Xã Phước An
Phường Phước Bình|Thị xã Phước Long, Bình Phước: Phường Phước Bình; Phường Long Phước; Xã Long Giang|Huyện Phú Riềng, Bình Phước: Xã Bình Sơn
Phường Phước Long|Thị xã Phước Long, Bình Phước: Phường Thác Mơ; Phường Long Thủy; Phường Sơn Giang; Xã Phước Tín
Xã Phước Sơn|Huyện Bù Đăng, Bình Phước: Xã Thống Nhất; Xã Đăng Hà; Xã Phước Sơn
Xã Phước Thái|Huyện Long Thành, Đồng Nai: Xã Phước Bình; Xã Tân Hiệp; Xã Phước Thái
Phường Phước Tân|Thành phố Biên Hòa, Đồng Nai: Phường Phước Tân
Xã Sông Ray|Huyện Cẩm Mỹ, Đồng Nai: Xã Sông Ray; Xã Lâm San
Phường Tam Hiệp|Thành phố Biên Hòa, Đồng Nai: Phường Tân Hiệp; Phường Tân Mai; Phường Tam Hiệp; Phường Bình Đa
Phường Tam Phước|Thành phố Biên Hòa, Đồng Nai: Phường Tam Phước
Xã Thanh Sơn|Huyện Định Quán, Đồng Nai: Xã Thanh Sơn
Xã Thiện Hưng|Huyện Bù Đốp, Bình Phước: Thị trấn Thanh Bình; Xã Thiện Hưng; Xã Thanh Hòa
Xã Thuận Lợi|Huyện Đồng Phú, Bình Phước: Xã Thuận Lợi; Xã Thuận Phú
Xã Thọ Sơn|Huyện Bù Đăng, Bình Phước: Xã Phú Sơn; Xã Thọ Sơn; Xã Đồng Nai
Xã Thống Nhất|Huyện Định Quán, Đồng Nai: Xã Phú Cường; Xã Phú Túc|Huyện Thống Nhất, Đồng Nai: Xã Gia Tân 1; Xã Gia Tân 2
Phường Trảng Bom|Huyện Trảng Bom, Đồng Nai: Thị trấn Trảng Bom; Xã Sông Trầu; Xã Quảng Tiến; Xã Giang Điền
Phường Trảng Dài|Thành phố Biên Hòa, Đồng Nai: Phường Trảng Dài|Huyện Vĩnh Cửu, Đồng Nai: Xã Thiện Tân
Phường Trấn Biên|Thành phố Biên Hòa, Đồng Nai: Phường Bửu Long; Phường Quang Vinh; Phường Thống Nhất; Phường Trung Dũng; Phường An Bình; Phường Hiệp Hòa
Phường Trị An|Huyện Vĩnh Cửu, Đồng Nai: Thị trấn Vĩnh An; Xã Trị An; Xã Mã Đà
Xã Tà Lài|Huyện Tân Phú, Đồng Nai: Xã Tà Lài; Xã Phú Lập; Xã Phú Thịnh
Xã Tân An|Huyện Vĩnh Cửu, Đồng Nai: Xã Tân An; Xã Vĩnh Tân
Xã Tân Hưng|Huyện Hớn Quản, Bình Phước: Xã Thanh An; Xã An Khương; Xã Tân Hưng
Phường Tân Khai|Huyện Hớn Quản, Bình Phước: Thị trấn Tân Khai; Xã Đồng Nơ; Xã Tân Hiệp
Xã Tân Lợi|Huyện Đồng Phú, Bình Phước: Xã Tân Hưng; Xã Tân Lợi; Xã Tân Hòa
Phường Tân Phú|Huyện Tân Phú, Đồng Nai: Thị trấn Tân Phú; Xã Phú Xuân; Xã Phú Lộc; Xã Phú Thanh; Xã Trà Cổ
Xã Tân Quan|Huyện Hớn Quản, Bình Phước: Xã Tân Lợi; Xã Phước An; Xã Tân Quan|Thị xã Chơn Thành, Bình Phước: Xã Quang Minh
Xã Tân Tiến|Huyện Lộc Ninh, Bình Phước: Xã Lộc An|Huyện Bù Đốp, Bình Phước: Xã Tân Thành; Xã Tân Tiến
Phường Tân Triều|Thành phố Biên Hòa, Đồng Nai: Phường Tân Phong|Huyện Vĩnh Cửu, Đồng Nai: Xã Bình Lợi; Xã Thạnh Phú; Xã Tân Bình
Xã Xuân Bắc|Huyện Định Quán, Đồng Nai: Xã Suối Nho|Huyện Xuân Lộc, Đồng Nai: Xã Xuân Bắc
Xã Xuân Hòa|Huyện Xuân Lộc, Đồng Nai: Xã Xuân Hòa; Xã Xuân Hưng; Xã Xuân Tâm*
Phường Xuân Lập|Thành phố Long Khánh, Đồng Nai: Phường Xuân Lập; Phường Bàu Sen
Phường Xuân Lộc|Huyện Xuân Lộc, Đồng Nai: Thị trấn Gia Ray; Xã Xuân Thọ; Xã Xuân Trường; Xã Suối Cát; Xã Xuân Hiệp
Xã Xuân Phú|Huyện Xuân Lộc, Đồng Nai: Xã Xuân Phú; Xã Lang Minh
Xã Xuân Quế|Huyện Cẩm Mỹ, Đồng Nai: Xã Sông Nhạn; Xã Xuân Quế
Xã Xuân Thành|Huyện Xuân Lộc, Đồng Nai: Xã Suối Cao; Xã Xuân Thành
Xã Xuân Đông|Huyện Cẩm Mỹ, Đồng Nai: Xã Xuân Tây; Xã Xuân Đông|Huyện Xuân Lộc, Đồng Nai: Xã Xuân Tâm*
Xã Xuân Đường|Huyện Cẩm Mỹ, Đồng Nai: Xã Xuân Đường; Xã Thừa Đức|Huyện Long Thành, Đồng Nai: Xã Cẩm Đường
Xã Xuân Định|Huyện Cẩm Mỹ, Đồng Nai: Xã Xuân Bảo|Huyện Xuân Lộc, Đồng Nai: Xã Xuân Định; Xã Bảo Hòa
Xã Đa Kia|Huyện Bù Gia Mập, Bình Phước: Xã Đa Kia; Xã Phước Minh; Xã Bình Thắng
Xã Đak Lua|Huyện Tân Phú, Đồng Nai: Xã Đắc Lua
Xã Đak Nhau|Huyện Bù Đăng, Bình Phước: Xã Đường 10; Xã Đak Nhau
Xã Đăk Ơ|Huyện Bù Gia Mập, Bình Phước: Xã Đak Ơ
Xã Đại Phước|Huyện Nhơn Trạch, Đồng Nai: Xã Đại Phước; Xã Phú Hữu; Xã Phú Đông; Xã Phước Khánh
Xã Định Quán|Huyện Định Quán, Đồng Nai: Thị trấn Định Quán; Xã Ngọc Định; Xã Gia Canh; Xã Phú Ngọc
Phường Đồng Phú|Huyện Đồng Phú, Bình Phước: Thị trấn Tân Phú; Xã Tân Lập; Xã Tân Tiến
Xã Đồng Tâm|Huyện Đồng Phú, Bình Phước: Xã Đồng Tâm; Xã Tân Phước; Xã Đồng Tiến
Phường Đồng Xoài|Thành phố Đồng Xoài, Bình Phước: Xã Tân Thành; Phường Tiến Thành
''',
    'Đồng Tháp': '''
Phường An Bình|Thành phố Hồng Ngự, Đồng Tháp: Phường An Lộc; Phường An Bình B; Phường An Bình A
Xã An Hòa|Huyện Tam Nông, Đồng Tháp: Xã Phú Thành B; Xã An Hòa
Xã An Hữu|Huyện Cái Bè, Tiền Giang: Xã Mỹ Lương; Xã An Hữu; Xã Hòa Hưng
Xã An Long|Huyện Tam Nông, Đồng Tháp: Xã An Long; Xã Phú Ninh|Huyện Thanh Bình, Đồng Tháp: Xã An Phong
Xã An Phước|Huyện Tân Hồng, Đồng Tháp: Xã Tân Phước; Xã An Phước
Xã An Thạnh Thủy|Huyện Chợ Gạo, Tiền Giang: Xã Bình Phục Nhứt; Xã Bình Phan; Xã An Thạnh Thủy
Xã Ba Sao|Huyện Cao Lãnh, Đồng Tháp: Xã Ba Sao; Xã Phương Trà
Xã Bình Hàng Trung|Huyện Cao Lãnh, Đồng Tháp: Xã Tân Hội Trung; Xã Bình Hàng Trung; Xã Bình Hàng Tây
Xã Bình Ninh|Huyện Chợ Gạo, Tiền Giang: Xã Xuân Đông; Xã Hòa Định; Xã Bình Ninh
Xã Bình Phú|Huyện Cai Lậy, Tiền Giang: Thị trấn Bình Phú; Xã Cẩm Sơn; Xã Phú An
Xã Bình Thành|Huyện Thanh Bình, Đồng Tháp: Xã Bình Tấn; Xã Bình Thành
Xã Bình Trưng|Huyện Châu Thành, Tiền Giang: Xã Điềm Hy; Xã Bình Trưng
Phường Bình Xuân|Thành phố Gò Công, Tiền Giang: Phường Long Chánh; Xã Bình Xuân
Phường Cai Lậy|Thị xã Cai Lậy, Tiền Giang: Phường 4; Phường 5; Xã Long Khánh
Phường Cao Lãnh|Thành phố Cao Lãnh, Đồng Tháp: Phường 1; Phường 4; Phường 3; Phường 6; Xã Tân Thuận Tây; Phường Hòa Thuận; Xã Hòa An; Xã Tân Thuận Đông; Xã Tịnh Thới
Xã Châu Thành|Huyện Châu Thành, Tiền Giang: Thị trấn Tân Hiệp; Xã Thân Cửu Nghĩa; Xã Long An
Xã Chợ Gạo|Huyện Chợ Gạo, Tiền Giang: Thị trấn Chợ Gạo; Xã Song Bình; Xã Long Bình Điền
Xã Cái Bè|Huyện Cái Bè, Tiền Giang: Thị trấn Cái Bè; Xã Hòa Khánh; Xã Đông Hòa Hiệp
Xã Gia Thuận|Huyện Gò Công Đông, Tiền Giang: Xã Gia Thuận; Thị trấn Vàm Láng; Xã Kiểng Phước
Phường Gò Công|Thành phố Gò Công, Tiền Giang: Phường 1; Phường 5; Phường Long Hòa
Xã Gò Công Đông|Huyện Gò Công Đông, Tiền Giang: Xã Tăng Hòa; Xã Tân Thành
Xã Hiệp Đức|Huyện Cai Lậy, Tiền Giang: Xã Hiệp Đức; Xã Hội Xuân; Xã Tân Phong
Xã Hòa Long|Huyện Lai Vung, Đồng Tháp: Thị trấn Lai Vung; Xã Long Hậu; Xã Hòa Long; Xã Long Thắng
Xã Hưng Thạnh|Huyện Tân Phước, Tiền Giang: Xã Phú Mỹ; Xã Tân Hòa Thành; Xã Hưng Thạnh
Xã Hậu Mỹ|Huyện Cái Bè, Tiền Giang: Xã Hậu Mỹ Bắc B; Xã Hậu Mỹ Bắc A; Xã Hậu Mỹ Trinh
Phường Hồng Ngự|Thành phố Hồng Ngự, Đồng Tháp: Phường An Thạnh; Xã Bình Thạnh; Xã Tân Hội
Xã Hội Cư|Huyện Cái Bè, Tiền Giang: Xã Hậu Mỹ Phú; Xã Mỹ Hội; Xã An Cư; Xã Hậu Thành
Xã Kim Sơn|Huyện Châu Thành, Tiền Giang: Xã Bình Đức; Xã Song Thuận; Xã Kim Sơn
Xã Lai Vung|Huyện Lấp Vò, Đồng Tháp: Xã Định An; Xã Định Yên|Huyện Lai Vung, Đồng Tháp: Xã Tân Phước; Xã Tân Thành
Xã Long Bình|Huyện Gò Công Tây, Tiền Giang: Xã Bình Tân; Xã Long Bình
Xã Long Hưng|Huyện Châu Thành, Tiền Giang: Xã Tam Hiệp; Xã Long Hưng; Xã Thạnh Phú
Xã Long Khánh|Huyện Hồng Ngự, Đồng Tháp: Xã Long Khánh A; Xã Long Khánh B
Xã Long Phú Thuận|Huyện Hồng Ngự, Đồng Tháp: Xã Long Thuận; Xã Phú Thuận B*; Xã Phú Thuận A
Phường Long Thuận|Thành phố Gò Công, Tiền Giang: Phường 2; Phường Long Thuận
Xã Long Tiên|Huyện Cai Lậy, Tiền Giang: Xã Mỹ Long; Xã Long Tiên; Xã Long Trung
Xã Long Định|Huyện Châu Thành, Tiền Giang: Xã Nhị Bình; Xã Đông Hòa; Xã Long Định
Xã Lương Hòa Lạc|Huyện Chợ Gạo, Tiền Giang: Xã Phú Kiết; Xã Lương Hòa Lạc; Xã Thanh Bình
Xã Lấp Vò|Huyện Lấp Vò, Đồng Tháp: Thị trấn Lấp Vò; Xã Vĩnh Thạnh; Xã Bình Thành; Xã Bình Thạnh Trung
Xã Mỹ An Hưng|Huyện Lấp Vò, Đồng Tháp: Xã Mỹ An Hưng A; Xã Tân Mỹ; Xã Mỹ An Hưng B; Xã Hội An Đông
Xã Mỹ Hiệp|Huyện Cao Lãnh, Đồng Tháp: Xã Mỹ Hiệp; Xã Mỹ Long; Xã Bình Thạnh
Xã Mỹ Lợi|Huyện Cái Bè, Tiền Giang: Xã Mỹ Lợi B; Xã Mỹ Lợi A; Xã An Thái Đông
Phường Mỹ Ngãi|Thành phố Cao Lãnh, Đồng Tháp: Phường Mỹ Ngãi; Xã Mỹ Tân|Huyện Cao Lãnh, Đồng Tháp: Xã Tân Nghĩa
Phường Mỹ Phong|Thành phố Mỹ Tho, Tiền Giang: Phường 9; Xã Mỹ Phong; Xã Tân Mỹ Chánh
Phường Mỹ Phước Tây|Thị xã Cai Lậy, Tiền Giang: Phường 1; Phường 3; Xã Mỹ Phước Tây; Xã Mỹ Hạnh Trung
Xã Mỹ Quí|Huyện Tháp Mười, Đồng Tháp: Xã Mỹ Quý; Xã Mỹ Đông; Xã Láng Biển
Xã Mỹ Thiện|Huyện Cái Bè, Tiền Giang: Xã Mỹ Trung; Xã Mỹ Tân; Xã Thiện Trung
Phường Mỹ Tho|Thành phố Mỹ Tho, Tiền Giang: Phường 1; Phường 2; Phường Tân Long
Xã Mỹ Thành|Huyện Cai Lậy, Tiền Giang: Xã Mỹ Thành Bắc; Xã Mỹ Thành Nam; Xã Phú Nhuận
Xã Mỹ Thọ|Huyện Cao Lãnh, Đồng Tháp: Thị trấn Mỹ Thọ; Xã Mỹ Thọ; Xã Mỹ Hội; Xã Mỹ Xương
Phường Mỹ Trà|Thành phố Cao Lãnh, Đồng Tháp: Xã Mỹ Trà; Phường Mỹ Phú|Huyện Cao Lãnh, Đồng Tháp: Xã Nhị Mỹ; Xã An Bình
Xã Mỹ Tịnh An|Huyện Chợ Gạo, Tiền Giang: Xã Trung Hòa; Xã Hòa Tịnh; Xã Mỹ Tịnh An; Xã Tân Bình Thạnh
Xã Mỹ Đức Tây|Huyện Cái Bè, Tiền Giang: Xã Thiện Trí; Xã Mỹ Đức Đông; Xã Mỹ Đức Tây
Xã Ngũ Hiệp|Huyện Cai Lậy, Tiền Giang: Xã Tam Bình; Xã Ngũ Hiệp
Phường Nhị Quý|Thị xã Cai Lậy, Tiền Giang: Phường Nhị Mỹ; Xã Nhị Quý; Xã Phú Quý
Xã Phong Hòa|Huyện Lai Vung, Đồng Tháp: Xã Vĩnh Thới; Xã Tân Hòa; Xã Định Hòa; Xã Phong Hòa
Xã Phong Mỹ|Huyện Cao Lãnh, Đồng Tháp: Xã Gáo Giồng*; Xã Phong Mỹ
Xã Phú Cường|Huyện Tam Nông, Đồng Tháp: Xã Hòa Bình; Xã Phú Cường|Huyện Cao Lãnh, Đồng Tháp: Xã Gáo Giồng*
Xã Phú Hựu|Huyện Châu Thành, Đồng Tháp: Thị trấn Cái Tàu Hạ; Xã An Hiệp; Xã An Nhơn; Xã An Phú Thuận; Xã Phú Hựu
Xã Phú Thành|Huyện Gò Công Tây, Tiền Giang: Xã Bình Phú; Xã Thành Công; Xã Yên Luông
Xã Phú Thọ|Huyện Tam Nông, Đồng Tháp: Xã Phú Thọ; Xã Phú Thành A
Xã Phương Thịnh|Huyện Tháp Mười, Đồng Tháp: Xã Hưng Thạnh|Huyện Cao Lãnh, Đồng Tháp: Xã Phương Thịnh
Phường Sa Đéc|Thành phố Sa Đéc, Đồng Tháp: Phường 3; Phường 1; Phường 4; Phường 2; Xã Tân Khánh Đông; Phường Tân Quy Đông; Phường An Hòa; Xã Tân Quy Tây
Phường Sơn Qui|Thành phố Gò Công, Tiền Giang: Phường Long Hưng; Xã Bình Đông; Xã Tân Trung
Xã Tam Nông|Huyện Tam Nông, Đồng Tháp: Xã Phú Hiệp; Xã Phú Đức
Xã Thanh Bình|Huyện Thanh Bình, Đồng Tháp: Thị trấn Thanh Bình; Xã Tân Mỹ; Xã Tân Thạnh*; Xã Tân Phú
Phường Thanh Hòa|Thị xã Cai Lậy, Tiền Giang: Phường 2; Xã Tân Bình; Xã Thanh Hòa
Xã Thanh Hưng|Huyện Cái Bè, Tiền Giang: Xã Tân Hưng; Xã Tân Thanh; Xã An Thái Trung
Xã Thanh Mỹ|Huyện Tháp Mười, Đồng Tháp: Xã Phú Điền; Xã Thanh Mỹ
Xã Tháp Mười|Huyện Tháp Mười, Đồng Tháp: Thị trấn Mỹ An; Xã Mỹ Hòa; Xã Mỹ An
Phường Thường Lạc|Thành phố Hồng Ngự, Đồng Tháp: Phường An Lạc|Huyện Hồng Ngự, Đồng Tháp: Xã Thường Thới Hậu A; Xã Thường Lạc
Xã Thường Phước|Huyện Hồng Ngự, Đồng Tháp: Xã Thường Phước 1; Thị trấn Thường Thới Tiền; Xã Thường Phước 2
Xã Thạnh Phú|Huyện Cai Lậy, Tiền Giang: Xã Thạnh Lộc; Xã Phú Cường
Phường Thới Sơn|Thành phố Mỹ Tho, Tiền Giang: Phường 6; Xã Thới Sơn
Phường Trung An|Thành phố Mỹ Tho, Tiền Giang: Phường 10; Xã Trung An; Xã Phước Thạnh
Xã Tràm Chim|Huyện Tam Nông, Đồng Tháp: Thị trấn Tràm Chim; Xã Tân Công Sính
Xã Trường Xuân|Huyện Tháp Mười, Đồng Tháp: Xã Thạnh Lợi; Xã Trường Xuân
Xã Tân Dương|Thành phố Sa Đéc, Đồng Tháp: Xã Tân Phú Đông|Huyện Lai Vung, Đồng Tháp: Xã Tân Dương; Xã Hòa Thành
Xã Tân Hòa|Huyện Gò Công Đông, Tiền Giang: Thị trấn Tân Hòa; Xã Bình Nghị; Xã Phước Trung
Xã Tân Hương|Huyện Châu Thành, Tiền Giang: Xã Tân Hội Đông; Xã Tân Hương; Xã Tân Lý Đông
Xã Tân Hồng|Huyện Tân Hồng, Đồng Tháp: Thị trấn Sa Rài; Xã Bình Phú; Xã Tân Công Chí
Xã Tân Hộ Cơ|Huyện Tân Hồng, Đồng Tháp: Xã Tân Hộ Cơ; Xã Tân Thành B
Xã Tân Khánh Trung|Huyện Lấp Vò, Đồng Tháp: Xã Tân Khánh Trung; Xã Long Hưng A; Xã Long Hưng B
Xã Tân Long|Huyện Hồng Ngự, Đồng Tháp: Xã Phú Thuận B*|Huyện Thanh Bình, Đồng Tháp: Xã Tân Quới; Xã Tân Hòa; Xã Tân Huề; Xã Tân Bình; Xã Tân Long
Xã Tân Nhuận Đông|Huyện Châu Thành, Đồng Tháp: Xã Tân Nhuận Đông; Xã An Khánh; Xã Hòa Tân
Xã Tân Phú|Thị xã Cai Lậy, Tiền Giang: Xã Mỹ Hạnh Đông; Xã Tân Phú; Xã Tân Hội
Xã Tân Phú Trung|Huyện Châu Thành, Đồng Tháp: Xã Tân Bình; Xã Tân Phú Trung; Xã Phú Long; Xã Tân Phú
Xã Tân Phú Đông|Huyện Tân Phú Đông, Tiền Giang: Xã Phú Thạnh; Xã Phú Đông; Xã Phú Tân
Xã Tân Phước 1|Huyện Tân Phước, Tiền Giang: Thị trấn Mỹ Phước; Xã Tân Hòa Đông; Xã Thạnh Mỹ
Xã Tân Phước 2|Huyện Tân Phước, Tiền Giang: Xã Thạnh Tân; Xã Thạnh Hòa; Xã Tân Hòa Tây
Xã Tân Phước 3|Huyện Tân Phước, Tiền Giang: Xã Tân Lập 1; Xã Tân Lập 2; Xã Phước Lập
Xã Tân Thuận Bình|Huyện Chợ Gạo, Tiền Giang: Xã Quơn Long; Xã Đăng Hưng Phước; Xã Tân Thuận Bình
Xã Tân Thành|Huyện Tân Hồng, Đồng Tháp: Xã Thông Bình; Xã Tân Thành A
Xã Tân Thạnh|Huyện Thanh Bình, Đồng Tháp: Xã Phú Lợi; Xã Tân Thạnh*
Xã Tân Thới|Huyện Tân Phú Đông, Tiền Giang: Xã Tân Thới; Xã Tân Phú; Xã Tân Thạnh
Xã Tân Điền|Huyện Gò Công Đông, Tiền Giang: Xã Bình Ân; Xã Tân Điền
Xã Tân Đông|Huyện Gò Công Đông, Tiền Giang: Xã Tân Phước; Xã Tân Tây; Xã Tân Đông
Xã Vĩnh Bình|Huyện Gò Công Tây, Tiền Giang: Thị trấn Vĩnh Bình; Xã Thạnh Trị; Xã Thạnh Nhựt
Xã Vĩnh Hựu|Huyện Gò Công Tây, Tiền Giang: Xã Long Vĩnh; Xã Vĩnh Hựu
Xã Vĩnh Kim|Huyện Châu Thành, Tiền Giang: Xã Bàn Long; Xã Vĩnh Kim; Xã Phú Phong
Phường Đạo Thạnh|Thành phố Mỹ Tho, Tiền Giang: Phường 5; Phường 4; Xã Đạo Thạnh
Xã Đốc Binh Kiều|Huyện Tháp Mười, Đồng Tháp: Xã Tân Kiều; Xã Đốc Binh Kiều
Xã Đồng Sơn|Huyện Gò Công Tây, Tiền Giang: Xã Đồng Sơn; Xã Đồng Thạnh; Xã Bình Nhì
''',
}
WARDS = {province: [line.split('|')[0] for line in text.strip().split('\n')] for province, text in PLACES.items()}
