# StudyPacing

## Giới thiệu

- Nhóm: 22
- Đề tài: StudyPacing — Hệ thống tối ưu thời gian tự học (Ứng dụng web hỗ trợ học tập tập trung theo Pomodoro và quản lý tiến độ cá nhân)
- Mô tả: StudyPacing giải quyết vấn đề khó duy trì sự tập trung, nghỉ ngơi không hợp lý và thiếu công cụ theo dõi tiến độ học tập của sinh viên. Ứng dụng dành cho học sinh, sinh viên và người tự học muốn quản lý thời gian học khoa học trên cả máy tính lẫn điện thoại (PWA/APK). Các chức năng chính gồm: đồng hồ Pomodoro tùy chỉnh (1–180 phút) lưu trạng thái bằng `localStorage`, gợi ý thời gian nghỉ dựa theo mức năng lượng (1–5) và tự luân chuyển Học/Nghỉ, quản lý bài tập (CRUD, lọc, sắp xếp ưu tiên, tìm kiếm tiếng Việt không dấu, cảnh báo quá hạn), âm thanh tập trung tổng hợp bằng Web Audio API cùng ảnh nền 4 mùa, bảng thống kê tiến độ (biểu đồ 7 ngày, Khung Giờ Vàng, Study Streak, Top Task) và xuất báo cáo CSV/PDF tiếng Việt.
- Công nghệ: Python 3.10+, FastAPI (nâng cấp từ Flask trong kế hoạch ban đầu), Uvicorn, Jinja2, Pydantic, Starlette `SessionMiddleware` (`itsdangerous`), Werkzeug (PBKDF2), `fpdf2`, `yt-dlp`; Frontend HTML/CSS/JavaScript (Vanilla JS, Chart.js, Web Audio API, PWA Service Worker); Cơ sở dữ liệu Dual-DB gồm SQLite (local) và PostgreSQL (Neon trên Render); Kiểm thử tự động bằng `pytest` và `httpx`.
- Link Jira: https://khong-gian-lam-viec-cua-thaohuyen11112000.atlassian.net/jira/software/projects/SCRUM/boards/2/backlog

## Cài đặt và chạy

1. Yêu cầu: Python 3.10 trở lên, Git (khuyến nghị tạo môi trường ảo `venv`). Cơ sở dữ liệu mặc định khi chạy local là SQLite (`studypacing.db`, không cần cài thêm PostgreSQL); khi triển khai cloud dùng PostgreSQL qua biến môi trường `DATABASE_URL`.
2. Cài thư viện:
   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # macOS/Linux: source .venv/bin/activate
   pip install -r requirements.txt
   ```
   *(Lưu ý: nếu `pip install -r requirements.txt` gặp lỗi encoding trên một số máy do file gốc lưu UTF-16, có thể cài trực tiếp: `pip install fastapi uvicorn jinja2 python-multipart itsdangerous pydantic werkzeug fpdf2 yt-dlp psycopg2-binary pytest httpx`.)*
3. Tạo cơ sở dữ liệu:
   - Chạy local bằng SQLite: Ứng dụng tự động tạo/bổ sung các bảng và cột cần thiết khi khởi động qua `config/database.py` và `main.py` (`_ensure_auth_schema()`). Nếu muốn khởi tạo mới sạch kèm dữ liệu mẫu (10 users, 20 tasks, 50 study_sessions, 20 pacing_logs, 10 daily_analytics), chạy lần lượt `sql/schema.sql` rồi `sql/seed_data.sql` trên SQLite (ví dụ bằng DB Browser for SQLite hoặc script Python với `sqlite3`).
   - Triển khai cloud (Render + Neon PostgreSQL): tạo database PostgreSQL, chuyển đổi cú pháp SQLite (`AUTOINCREMENT`, `PRAGMA`) trong `sql/schema.sql` sang PostgreSQL (`SERIAL`) để tạo bảng trước, sau đó cấu hình biến môi trường `DATABASE_URL` và `SECRET_KEY`.
4. Chạy chương trình:
   ```bash
   uvicorn main:app --reload
   ```
   Mở trình duyệt tại `http://127.0.0.1:8000` (hoặc truy cập bản online tại https://studypacing.onrender.com).
   Chạy kiểm thử tự động: `pytest` (kết quả trên nhánh `main` sau PR #127: `127 passed`).
5. Tài khoản dùng thử: Không lưu cứng mật khẩu trong mã nguồn vì lý do bảo mật; vui lòng bấm **Đăng ký** tại trang `/login` để tạo tài khoản mới và đăng nhập trực tiếp.

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1020046 | Hà Nguyễn Thảo Huyền | thaohuyen11112000-tech | thaohuyen11112000@gmail.com | Nhóm trưởng / TV1 (Backend Lead) |
| 25S1020081 | Nguyễn Thị Ánh Phương | ngthianhphuong2308-create | ngthianhphuong2308@gmail.com | TV2 (Backend Dev) |
| 25S1010115 | Nguyễn Thị Thảo Vy | Thaovy682007 | vyyth20@gmail.com, vyyth20@mail.com | TV5 (Fullstack Dev) |
| 25S1020118 | Văn Hà Vy | vanhavyy12 | vanhavyy12@gmail.com | TV4 (UI Dev) |
| 25S1020111 | Nguyễn Thị Cẩm Tú | CamTu311 | ca31ns@gmail.com | TV6 (Tester / QA) |
| 25S1020014 | Lê Vy Cầm | Cammm1509 | vycamle07@gmail.com | TV3 (Database Eng) |

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1020046 | Hà Nguyễn Thảo Huyền | **TS01, US01, US07, US13, US19:** Tích hợp hệ thống (`main.py`), Dual-DB (`config/database.py`), đăng nhập/băm mật khẩu (`auth_service.py`), Dashboard & biểu đồ (`analytics.py`), lõi Pomodoro (`pomodoro-timer.js`), âm thanh/ảnh nền 4 mùa, PWA/APK (`sw.js`, `pwa-install.js`, `assetlinks.json`), review/merge PR và sửa lỗi kiểm toán trước khi nộp | #11, #43, #72, #91, #114, #121, #127 | 100 |
| 25S1020081 | Nguyễn Thị Ánh Phương | **TS02, US02, US08, US14, US20:** Kiến trúc Model & Repository (`src/models/*`, `src/repositories/*`), gợi ý nghỉ theo năng lượng (`pacing_routes.py`, `pacing_service.py`, `pomodoro_service.py`), giao diện & chuông Pomodoro (`pacing_suggestion.*`, `pomodoro-chime.js`) | #16, #19, #68, #83, #111, #113 | 74 |
| 25S1010115 | Nguyễn Thị Thảo Vy | **TS05, US05, US11, US17, US23:** Xuất báo cáo CSV (UTF-8-BOM) & PDF tiếng Việt (`src/report_exporter.py`, `export_report.html`), dữ liệu mẫu (`sql/seed_data.sql`), benchmark SQL (`tests/bench_sql_queries.py`), Study Streak & Top Tasks | #17, #21, #63, #82, #99, #106 | 74 |
| 25S1020118 | Văn Hà Vy | **TS04, US04, US10, US16, US22:** Truy vấn SQL thống kê ngày/tuần (`sql/us10_daily_weekly_stats.sql`), giao diện responsive mobile (`style.css`), tự chỉnh phút tập trung (`custom-focus-minutes.js`), luân chuyển Học/Nghỉ (`pacing-ac3.js`), cảnh báo tab (`break-tab-alert.js`), thanh năng lượng & YouTube presets | #12, #60, #81, #105, #112, #116 | 53 |
| 25S1020111 | Nguyễn Thị Cẩm Tú | **TS06, US06, US12, US18, US24:** Kiểm thử tự động QA (`test_sql_integrity.py`, `test_auth.py`, `test_timer.py`, `test_energy.py`, `test_sprint4_features.py`, `test_background_feature.py`), báo cáo lỗi US18 (`docs/us18/*`) & Sprint 4 (`docs/bug-report-sprint4.md`), âm thanh Web Audio & modal ảnh nền (`pomodoro-sound.js`, `pomodoro-background-events.js`) | #6, #32, #70, #92, #115, #117 | 51 |
| 25S1020014 | Lê Vy Cầm | **TS03, US03, US09, US15, US21:** Thiết kế CSDL 5 bảng & sơ đồ ERD (`sql/schema.sql`, `docs/erd.dbml`, `docs/erd.png`), toàn bộ tính năng Quản lý Task (`src/api/task_routes.py`, `tasks.js`, `tasks.css`), tìm kiếm không dấu `fold_text()`, cảnh báo quá hạn & test lọc/hiệu năng task | #26, #36, #46, #74, #108, #109 | 51 |

Ghi chú: Tỷ lệ **Đóng góp (%)** được tính theo số commit không tính merge trên nhánh `main` (tổng 380 non-merge commits tại `d799f0e`), chuẩn hóa người nhiều nhất = 100 (`25S1020046`: 94 → 100; `25S1020081`: 70 → 74; `25S1010115`: 70 → 74; `25S1020118`: 50 → 53; `25S1020111`: 48 → 51; `25S1020014`: 48 → 51). Một số thành viên dùng nhiều tên hiển thị hoặc email khi commit: `25S1020046` (Hà Nguyễn Thảo Huyền) dùng tên `thaohuyen11112000-tech` (77 commits) và `Thảo Huyền` (17 commits), cùng email `thaohuyen11112000@gmail.com`; `25S1020081` (Nguyễn Thị Ánh Phương) dùng `ngthianhphuong2308-create` (69 commits) và `AnhPhuong` (1 commit), cùng email `ngthianhphuong2308@gmail.com`; `25S1010115` (Nguyễn Thị Thảo Vy) dùng tên `Thaovy886` (45 commits), `thaovy682007` (5 commits), `Thao Vy` (3 commits) với email `vyyth20@gmail.com` và tên `thaovy682007` (17 commits) với email `vyyth20@mail.com` (gõ thiếu chữ `g` trong `gmail`); `25S1020014` (Lê Vy Cầm) commit bằng tên hiển thị Git mặc định là `Ten cua ban` (48 commits, email `vycamle07@gmail.com`, tài khoản GitHub `Cammm1509`). Ngoài các trường hợp đổi tên hiển thị/email nêu trên, không có commit nào đẩy hộ giữa các thành viên khác nhau.

## Triển khai trực tuyến

**Link ứng dụng:** https://studypacing.onrender.com

## Hướng dẫn sử dụng các tính năng mới (Sprint 4 - US24)

**Cấu hình âm thanh Pomodoro:** Mở phần cài đặt âm thanh trên giao diện Pomodoro để điều chỉnh âm lượng và bật/tắt chuông báo. Cấu hình sẽ được tự động lưu vào `localStorage` (`studypacing_sound_settings_v1`) và giữ nguyên sau khi tải lại trang.

**Theo dõi tiến độ & Study Streak:** Hệ thống ghi nhận lịch sử học tập vào bảng `pacing_logs`, lọc các Task quá hạn và tự động tính chuỗi ngày học liên tiếp (Study Streak).

**Kiểm thử tự động:** Chạy lệnh `pytest tests/test_sprint4_features.py` để kiểm tra các chức năng của Sprint 4 (kết quả: **100% PASSED**).
