# Khung chat tư vấn trên web

- `assets/tu-van.js`, `tu-van.css`: khung chat trên các trang tiếng Việt. Phiếu đặt hàng gửi thẳng tới `/api/shop/orders`; bot chỉ mở phiếu. Đơn chỉ thành "đã duyệt" khi `/api/shop/orders/<mã>` báo `paid` (SePay hoặc MoMo xác nhận).
- Phần máy chủ: `../zalo-bot/zalo_web.py`, chạy chung dịch vụ, khóa Google và hạn mức với bot Zalo. Tắt mở trong trang quản trị bot.
- `./dong-goi.sh /tmp` tạo gói `pgah-tuvan1`; trên máy chủ chạy `sudo bash update.sh` trong gói. Cập nhật sau này của bot: dùng `../zalo-bot/dong-goi.sh`.
- Lớp `pgchat` và `pgchat-open` trên thẻ html báo cho nút gọi điện nổi biết để nhường chỗ.
