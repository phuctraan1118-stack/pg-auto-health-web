"""Sales policies for pgautohealth.com (Vietnamese), published both as one page
(/vi/chinh-sach-ban-hang.html) and as one page per policy (/vi/chinh-sach/<slug>.html),
as the Bộ Công Thương (online.gov.vn) notification asks for each policy separately.

Facts marked PROPOSED were suggested by Claude and must be confirmed by the owner
before the notification is submitted; check_policy() lists them.
"""
from html import escape

UPDATED = '15/12/2026'

# Owner-confirmed facts and proposals. Set 'confirmed' True after the owner says yes.
POLICY = {
    'vat_included': False,         # owner 15/12: giá chưa VAT
    'vat_invoice_on_request': {'value': True, 'confirmed': False},  # VAT added only when the buyer asks for a VAT invoice
    'delivery_time': {'value': '2–5 ngày làm việc kể từ khi đơn được xác nhận; nội tỉnh thường 1–2 ngày', 'confirmed': True},
    'carrier': {'value': None, 'confirmed': True},   # not given: generic wording
    'hotline': {'value': '0845 646 648', 'confirmed': True},   # owner 15/12: hotline hỗ trợ, có Zalo
    'zalo': {'value': '0845 646 648', 'confirmed': True},
    'support_hours': {'value': '8:00–17:30, thứ Hai đến thứ Bảy (trừ ngày lễ)', 'confirmed': True},
    'complaint_ack': {'value': '24 giờ làm việc', 'confirmed': True},
    'complaint_resolve': {'value': '7 ngày làm việc', 'confirmed': True},
    'retention': {'value': 'trong thời gian cần thiết để thực hiện đơn hàng, bảo hành và nghĩa vụ kế toán, thuế theo quy định; tối đa 5 năm kể từ ngày giao dịch, trừ khi pháp luật yêu cầu khác', 'confirmed': True},
}


def val(key):
    item = POLICY[key]
    return item['value'] if isinstance(item, dict) else item


def check_policy():
    """Facts that are still proposals or unknown."""
    out = []
    for key, item in POLICY.items():
        if item is None or (isinstance(item, dict) and (not item['confirmed'])):
            out.append(key)
    return out


def sections(seller, price_text, warranty_days, max_qty):
    """Ordered list of (slug, title, html). seller: dict with company, tax_id, address, phone, email."""
    s = {k: escape(str(v)) for k, v in seller.items() if v}
    phone, email = s['phone'], s['email']
    hot = val('hotline')
    hot_href = '+84' + hot.replace(' ', '')[1:]
    zalo = ' (có Zalo)' if val('zalo') == hot else (f', Zalo {escape(val("zalo"))}' if val('zalo') else '')
    contact = (f'Hotline <a href="tel:{hot_href}">{escape(hot)}</a>{zalo}'
               + f', email <a href="mailto:{email}">{email}</a>')
    vat = POLICY['vat_included']
    vat_text = ('Giá niêm yết đã bao gồm thuế giá trị gia tăng (GTGT).' if vat is True else
                ('Giá niêm yết chưa bao gồm thuế giá trị gia tăng (GTGT).'
                + (' Nếu cần hóa đơn GTGT, vui lòng báo shop khi đặt hàng (ghi chú trong đơn hoặc gọi hotline); shop sẽ báo phần thuế GTGT tính thêm theo thuế suất hiện hành trước khi xuất hóa đơn.'
                   if val('vat_invoice_on_request') else '')) if vat is False else
                '<mark class="todo">[cần bổ sung: giá đã gồm VAT hay chưa]</mark>')
    carrier = val('carrier')
    carrier_text = (f'Đơn vị vận chuyển: {escape(carrier)}.' if carrier else
                    'Shop giao qua đơn vị vận chuyển và báo mã vận đơn cho bạn khi gửi hàng.')
    return [
        ('gia', 'Chính sách giá', f"""
<p>Giá bộ OBD-II ELM327 Bluetooth PG Auto Health được niêm yết công khai trên trang sản phẩm, hiện là <b>{price_text}</b> mỗi bộ, bằng đồng Việt Nam. {vat_text}</p>
<p>Phí vận chuyển được tính riêng cho mỗi đơn và hiển thị ở bước đặt hàng. Tổng thanh toán (giá sản phẩm nhân số lượng cộng phí vận chuyển) được hiển thị đầy đủ trước khi bạn thanh toán, và đó là số tiền bạn trả cho đơn hàng.</p>
<p>Giá có thể thay đổi theo từng thời điểm. Đơn đã thanh toán được giữ nguyên giá tại thời điểm đặt hàng. Ứng dụng PG Auto Health tải miễn phí; gói PRO trong ứng dụng, nếu có, được bán riêng trong ứng dụng theo giá hiển thị ở đó và không kèm trong giá thiết bị.</p>"""),
        ('thanh-toan', 'Chính sách thanh toán', f"""
<p>Đơn hàng được thanh toán trực tuyến trước khi giao, bằng một trong hai cách:</p>
<ul>
<li><b>Ví MoMo:</b> bạn được chuyển sang trang thanh toán của MoMo để hoàn tất.</li>
<li><b>Chuyển khoản ngân hàng:</b> sau khi đặt hàng, trang web hiển thị mã VietQR cùng số tài khoản, số tiền và nội dung chuyển khoản là mã đơn. Đơn được xác nhận tự động khi tiền về tài khoản (qua dịch vụ SePay).</li>
</ul>
<p>Shop không thu và không lưu thông tin thẻ, ví hay tài khoản ngân hàng của bạn. Đơn chỉ được xác nhận khi thanh toán thành công; nếu thanh toán không thành công, đơn không được giao và bạn không bị trừ tiền cho đơn đó.</p>
<p>Với chuyển khoản, hãy giữ đúng số tiền và nội dung là mã đơn. Nếu tiền đã bị trừ nhưng trang báo lỗi hoặc đơn chưa được xác nhận, đừng thanh toán lại; hãy liên hệ shop kèm mã đơn để được kiểm tra và xử lý.</p>"""),
        ('giao-hang-doi-tra', 'Chính sách giao hàng, đổi trả và hoàn tiền', f"""
<h3>Giao hàng</h3>
<p>Shop giao hàng trên toàn quốc. Phí vận chuyển hiển thị ở bước đặt hàng, trước khi thanh toán. {carrier_text} Thời gian giao dự kiến: {escape(val('delivery_time'))}. Shop gọi điện xác nhận trước khi giao. Bạn nên kiểm tra tình trạng gói hàng khi nhận.</p>
<h3>Bảo hành</h3>
<p>Bộ ELM327 được bảo hành {warranty_days} ngày tại shop kể từ ngày nhận hàng, cho lỗi phần cứng phát sinh khi sử dụng đúng hướng dẫn. Không bảo hành khi thiết bị bị rơi vỡ, vào nước, cháy nổ do điện áp ngoài 6–30 V, hoặc tự ý tháo, sửa.</p>
<h3>Đổi trả và hoàn tiền</h3>
<p>Shop đổi sản phẩm mới hoặc hoàn tiền trong <b>{escape(str(seller['return_days']))} ngày</b> kể từ khi nhận hàng khi hàng giao sai, thiếu, hoặc lỗi do nhà sản xuất. Vui lòng giữ nguyên hộp và phụ kiện, liên hệ shop kèm mã đơn và ảnh hoặc video tình trạng sản phẩm. Shop chịu phí vận chuyển đổi trả trong các trường hợp này.</p>
<p>Tiền hoàn được trả về phương thức thanh toán ban đầu hoặc tài khoản ngân hàng bạn cung cấp, trong vòng 7 ngày làm việc kể từ khi shop xác nhận chấp nhận hoàn tiền.</p>
<p>Bộ OBD đọc dữ liệu mà ECU của xe cung cấp. Việc một dòng xe không hiển thị đủ thông số không được xem là lỗi thiết bị; hãy kiểm tra xe có cổng OBD II 16 chân và tuân thủ OBD II/EOBD trước khi mua.</p>"""),
        ('dieu-kien', 'Điều kiện và hạn chế khi cung cấp hàng hóa', f"""
<ul>
<li>Shop chỉ nhận đơn và giao hàng trong lãnh thổ Việt Nam.</li>
<li>Mỗi đơn đặt tối đa {max_qty} bộ. Cần số lượng lớn hơn, vui lòng liên hệ shop.</li>
<li>Sản phẩm dùng cho xe tuân thủ chuẩn OBD II/EOBD có cổng OBD II 16 chân. Dữ liệu và chức năng phụ thuộc vào xe, ECU, bộ OBD và ứng dụng; có cổng 16 chân không bảo đảm xe cung cấp mọi thông số.</li>
<li>Ứng dụng PG Auto Health là công cụ tham khảo, không thay thế việc kiểm tra, sửa chữa của cơ sở kỹ thuật. Không thao tác ứng dụng khi đang lái xe.</li>
<li>Người mua cần cung cấp họ tên, số điện thoại và địa chỉ nhận hàng chính xác. Shop có thể từ chối hoặc hủy đơn (và hoàn tiền nếu đã thanh toán) khi không liên lạc được với người mua hoặc thông tin giao hàng không hợp lệ.</li>
</ul>"""),
        ('khieu-nai', 'Tiếp nhận và giải quyết phản ánh, khiếu nại', f"""
<p>Bạn có thể gửi phản ánh, yêu cầu hoặc khiếu nại về sản phẩm, đơn hàng và dịch vụ qua: {contact}; hoặc gửi thư đến {s['company']}, {s['address']}. Thời gian tiếp nhận qua hotline: {escape(val('support_hours'))}.</p>
<ol>
<li>Bạn cung cấp mã đơn, họ tên, số điện thoại, nội dung phản ánh và hình ảnh hoặc video liên quan (nếu có).</li>
<li>Shop xác nhận đã tiếp nhận trong vòng {escape(val('complaint_ack'))}.</li>
<li>Shop kiểm tra, trao đổi với bạn và đưa ra phương án xử lý (đổi, sửa, hoàn tiền hoặc giải thích) trong tối đa {escape(val('complaint_resolve'))} kể từ khi nhận đủ thông tin.</li>
<li>Nếu hai bên không thống nhất được, tranh chấp được giải quyết theo quy định pháp luật Việt Nam, bao gồm qua cơ quan quản lý nhà nước có thẩm quyền hoặc tòa án.</li>
</ol>
<p>Shop tôn trọng và bảo vệ quyền lợi của người tiêu dùng theo Luật Bảo vệ quyền lợi người tiêu dùng.</p>"""),
        ('bao-mat', 'Chính sách bảo mật thông tin cá nhân', f"""
<p>Chính sách này áp dụng cho thông tin bạn cung cấp khi đặt hàng trên pgautohealth.com. Quyền riêng tư trong ứng dụng PG Auto Health được nêu tại <a href="/vi/privacy.html">chính sách quyền riêng tư của ứng dụng</a>.</p>
<h3>Thông tin thu thập và mục đích</h3>
<p>Khi đặt hàng, shop thu thập họ tên, số điện thoại, địa chỉ nhận hàng, email (không bắt buộc) và ghi chú của bạn, cùng mã đơn, số tiền và mã giao dịch thanh toán. Thông tin này chỉ dùng để xử lý và giao đơn hàng, xác nhận thanh toán, gửi email xác nhận, bảo hành, đổi trả và giải quyết khiếu nại. Shop không dùng thông tin này để quảng cáo và không bán cho bên thứ ba.</p>
<h3>Phạm vi chia sẻ</h3>
<p>Thông tin chỉ được chia sẻ ở mức cần thiết với: đơn vị vận chuyển (họ tên, số điện thoại, địa chỉ để giao hàng); cổng thanh toán MoMo hoặc SePay (mã đơn và số tiền để xác nhận thanh toán); dịch vụ gửi email (địa chỉ email để gửi xác nhận); và cơ quan nhà nước có thẩm quyền khi pháp luật yêu cầu.</p>
<h3>Thời gian lưu trữ</h3>
<p>Thông tin đơn hàng được lưu {escape(val('retention'))}.</p>
<h3>Đơn vị thu thập và quản lý thông tin</h3>
<p>{s['company']}, mã số doanh nghiệp {s['tax_id']}, địa chỉ {s['address']}, điện thoại {phone}, email {email}.</p>
<h3>Quyền của bạn</h3>
<p>Bạn có thể yêu cầu xem, chỉnh sửa hoặc xóa thông tin cá nhân của mình bằng cách liên hệ hotline hoặc email ở trên. Shop xử lý yêu cầu trong vòng 7 ngày làm việc, trừ thông tin phải lưu theo quy định về kế toán, thuế.</p>
<h3>Cam kết bảo mật</h3>
<p>Dữ liệu đơn hàng được lưu trên máy chủ của công ty, truyền qua kết nối mã hóa HTTPS, và chỉ người có trách nhiệm xử lý đơn hàng được truy cập. Khi phát hiện sự cố làm lộ thông tin, shop sẽ thông báo cho bạn và cơ quan chức năng theo quy định.</p>"""),
        ('ho-tro', 'Hỗ trợ trực tuyến', f"""
<p>Bạn được hỗ trợ trước, trong và sau khi mua hàng qua:</p>
<ul>
<li>{contact}.</li>
<li>Thời gian hỗ trợ qua hotline: {escape(val('support_hours'))}. Email được tiếp nhận mọi lúc và phản hồi trong giờ làm việc.</li>
<li>Hướng dẫn kết nối bộ OBD với ứng dụng có tại <a href="/vi/mua/">trang sản phẩm</a> và mục <a href="/vi/#hoi-dap">Hỏi đáp</a>.</li>
</ul>"""),
    ]
