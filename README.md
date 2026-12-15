# pgautohealth.com

Website PG Auto Health, 14 ngôn ngữ (vi, en, es, pt-BR, hi, id, th, km, ar, fr, de, ja, ko, zh-Hant).

- `site/` — bản đang chạy trên production (release `20261215-sitemap`), khớp SHA-256 với `LIVE_MANIFEST.json`.
- `builder/` — bộ dựng: `pip install -r requirements.txt`, rồi `python3 build.py`. Đầu ra ở `builder/site/`, chạy offline bằng bản dịch đã lưu. Bản dựng lại khớp đủ 77 tệp của `site/`.
- Sửa nội dung: sửa mẫu trong `builder/source/` và các tệp `*-copy.json` / `translations/`, dựng lại, so với `site/`, rồi chép đầu ra vào `site/` trước khi triển khai.

Triển khai: máy chủ nginx riêng (không phải GitHub Pages). Mỗi bản là một thư mục `releases/<tên>` mới, đổi symlink `current` nguyên tử, kiểm tra HTTPS + `/api/roads/health`, lỗi thì trả về release trước. Cùng vhost còn có `/api/roads/` và `/lab/speedlimit*` của app, không được đụng tới khi sửa web. Thông tin máy chủ và cấu hình nginx giữ ngoài repo công khai này.
