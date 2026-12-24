# Bot trả lời Zalo OA

Dịch vụ riêng trên esim1 (127.0.0.1:8791, nginx `/api/zalo/`), không chung tiến trình với dịch vụ đơn hàng.

- `pgah_zalo.py` nhận webhook, gửi tin, giữ token; `zalo_ai.py` soạn câu trả lời; `zalo_gemini.py` gọi Google Gemini và xoay nhiều khóa (`GOOGLE_API_KEYS`, cách nhau dấu phẩy); `zalo_car.py` quy tắc kiểm tra xe (giữ giống `assets/kiem-tra-xe.js` trên web); `zalo_admin.py`, `zalo_trial.py` trang quản trị và trang thử.
- `kien-thuc.md` là kiến thức bot được dùng. Giá, chính sách trên web đổi thì sửa ở đây.
- Thử: `python test_zalo.py` (Zalo, Telegram, AI đều giả lập).
- Cài mới: `./dong-goi.sh /tmp cai`. Bản đã cài: `./dong-goi.sh /tmp cap-nhat`. Trên máy chủ chạy `sudo bash update.sh` trong gói. Nhập khóa: `sudo python3 /opt/pgah-zalo/nhap-zalo.py`.
- Chỉ dùng thư viện có sẵn của Python. Google tính hạn mức theo project, không theo khóa; khóa hết lượt hoặc bị từ chối được cho nghỉ, bot dùng khóa kế tiếp.
- Khóa chỉ nằm trong `/etc/pgah-zalo.env` và `/var/lib/pgah-zalo` trên máy chủ.
- Trang quản trị dùng chung đăng nhập với shop: hỏi `/api/shop/admin/session` (204/401); shop trả 404 (chưa có trang đăng nhập) thì dùng Basic auth.
