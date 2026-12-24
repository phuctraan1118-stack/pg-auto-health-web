"""gan-web.py <release dir>: add the chat to the Vietnamese pages of a copied release, and its paragraph to the privacy policy."""
import os
import sys

TAG = '<script defer="" src="/assets/tu-van.js?v=20261224a"></script>'
AI = ('<p>Khi bạn dùng khung chat tư vấn trên website hoặc nhắn tin cho Zalo OA của shop, câu trả lời có thể do trợ lý tự động soạn bằng '
      'dịch vụ AI Google Gemini. Số điện thoại và email trong tin nhắn được che trước khi gửi tới dịch vụ này; phần còn lại của tin nhắn '
      'được gửi đi để soạn câu trả lời. Thông tin bạn điền trong phiếu đặt hàng không gửi tới dịch vụ này. Nội dung trò chuyện và số điện '
      'thoại bạn để lại để shop gọi lại được xóa khỏi hệ thống trả lời tự động sau 90 ngày.</p>\n')
GOOGLE = '<li>Google (dịch vụ AI Gemini): nội dung trò chuyện với trợ lý tự động, đã che số điện thoại và email.</li>\n'


def put_before(text, mark, new):
    assert text.count(mark) == 1, f'không thấy đúng một chỗ: {mark}'
    return text.replace(mark, new + mark)


root, pages = sys.argv[1], 0
for folder, _, files in os.walk(os.path.join(root, 'vi')):
    for name in files:
        path = os.path.join(folder, name)
        if not name.endswith('.html'):
            continue
        with open(path, encoding='utf-8', newline='') as f:
            text = f.read()
        if '/assets/site.css' not in text or '</body>' not in text or 'tu-van.js' in text:
            continue
        head, _, tail = text.rpartition('</body>')
        text = head + TAG + '</body>' + tail
        if path.endswith('/vi/chinh-sach/bao-mat.html'):
            text = put_before(text, '<h2>2. Phạm vi sử dụng</h2>', AI)
            text = put_before(text, '<li>Cơ quan nhà nước có thẩm quyền khi pháp luật yêu cầu.</li>', GOOGLE)
            assert text.count('Cập nhật ngày ') == 1
            at = text.index('Cập nhật ngày ') + len('Cập nhật ngày ')
            text = text[:at] + '24/12/2026' + text[at + 10:]
        with open(path, 'w', encoding='utf-8', newline='') as f:
            f.write(text)
        pages += 1
assert pages >= 10, f'chỉ thấy {pages} trang'
print(f'Đã gắn khung chat vào {pages} trang')
