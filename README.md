# StudyPacing

## Giới thiệu

- Nhóm: 22
- Đề tài: Hệ thống hỗ trợ tập trung và tối ưu hóa thời gian tự học StudyPacing
- Mô tả: StudyPacing giải quyết vấn đề khó duy trì sự tập trung, nghỉ ngơi không hợp lý và thiếu công cụ theo dõi tiến độ học tập của sinh viên. Ứng dụng dành cho học sinh, sinh viên và người tự học muốn quản lý thời gian học khoa học trên cả máy tính lẫn điện thoại (PWA/APK). Các chức năng chính gồm: đăng ký/đăng nhập và quản lý tài khoản (`/account`: xem thông tin, đổi tên đăng nhập, đổi mật khẩu), đồng hồ Pomodoro tùy chỉnh (1–180 phút) lưu trạng thái bằng `localStorage`, gợi ý thời gian nghỉ dựa theo mức năng lượng (1–5) và tự luân chuyển Học/Nghỉ, quản lý bài tập (CRUD, lọc, sắp xếp ưu tiên, tìm kiếm tiếng Việt không dấu, cảnh báo quá hạn), âm thanh tập trung tổng hợp bằng Web Audio API cùng ảnh nền 4 mùa, bảng thống kê tiến độ (biểu đồ 7 ngày, Khung Giờ Vàng, Study Streak, Top 5 bài tập) và xuất báo cáo CSV/PDF tiếng Việt.
- Công nghệ: Python 3.10+, FastAPI (nâng cấp từ Flask trong kế hoạch ban đầu), Uvicorn, Jinja2, Pydantic, Starlette `SessionMiddleware` (`itsdangerous`), Werkzeug (PBKDF2), `fpdf2`, `yt-dlp`; Frontend HTML/CSS/JavaScript (Vanilla JS, Chart.js, Web Audio API, PWA Service Worker); Cơ sở dữ liệu Dual-DB gồm SQLite (local) và PostgreSQL (Neon trên Render); Kiểm thử tự động bằng `pytest` và `httpx`.
- Link Jira: https://khong-gian-lam-viec-cua-thaohuyen11112000.atlassian.net/jira/software/projects/SCRUM/boards/2/backlog

## Cài đặt và chạy

1. Yêu cầu: Python 3.10 trở lên, Git (khuyến nghị dùng môi trường ảo `venv`).
2. Cài thư viện: `pip install -r requirements.txt` (nếu máy gặp lỗi encoding do file gốc lưu UTF-16, cài trực tiếp: `pip install fastapi uvicorn jinja2 python-multipart itsdangerous pydantic werkzeug fpdf2 yt-dlp psycopg2-binary pytest httpx`).
3. Tạo cơ sở dữ liệu: không cần (ứng dụng dùng SQLite local `studypacing.db` và tự động tạo/bổ sung bảng khi khởi động; dữ liệu mẫu có sẵn tại `sql/seed_data.sql` nếu muốn nạp thêm).
4. Chạy chương trình: `uvicorn main:app --reload` rồi mở `http://127.0.0.1:8000` (bản trực tuyến: https://studypacing.onrender.com). Chạy kiểm thử: `pytest` (kết quả: `130 passed`).
5. Tài khoản dùng thử: không lưu cứng mật khẩu trong mã nguồn vì lý do bảo mật; vui lòng bấm **Đăng ký** tại `/login` để tạo tài khoản mới và đăng nhập trực tiếp.

## Thành viên

| Mã SV | Họ và tên | GitHub | Email commit | Vai trò |
|---|---|---|---|---|
| 25S1020046 | Hà Nguyễn Thảo Huyền | thaohuyen11112000-tech | thaohuyen11112000@gmail.com | Nhóm trưởng (Backend Lead) |
| 25S1020081 | Nguyễn Thị Ánh Phương | ngthianhphuong2308-create | ngthianhphuong2308@gmail.com | Thành viên (Backend Dev) |
| 25S1010115 | Nguyễn Thị Thảo Vy | Thaovy682007 | vyyth20@gmail.com, vyyth20@mail.com | Thành viên (Fullstack Dev) |
| 25S1020118 | Văn Hà Vy | vanhavyy12 | vanhavyy12@gmail.com | Thành viên (UI Dev) |
| 25S1020111 | Nguyễn Thị Cẩm Tú | CamTu311 | ca31ns@gmail.com | Thành viên (Tester / QA) |
| 25S1020014 | Lê Vy Cầm | Cammm1509 | vycamle07@gmail.com | Thành viên (Database Eng) |

## Phân công và đóng góp

| Mã SV | Họ và tên | Nhiệm vụ chính | PR tiêu biểu | Đóng góp (%) |
|---|---|---|---|---|
| 25S1020046 | Hà Nguyễn Thảo Huyền | **TS01, US01, US07, US13, US19:** Tích hợp hệ thống (`main.py`), Dual-DB (`config/database.py`), đăng nhập & quản lý tài khoản `/account` (`auth_service.py`, `user_routes.py`), Dashboard & biểu đồ (`analytics.py`), lõi Pomodoro (`pomodoro-timer.js`), âm thanh, PWA/APK (`sw.js`, `pwa-install.js`, `assetlinks.json`), navbar & sửa lỗi kiểm toán trước khi nộp | #11, #43, #72, #91, #127, #128, #130, #131 | 100 |
| 25S1020081 | Nguyễn Thị Ánh Phương | **TS02, US02, US08, US14, US20:** Kiến trúc Model & Repository (`src/models/*`, `src/repositories/*`), gợi ý nghỉ theo năng lượng (`pacing_routes.py`, `pacing_service.py`, `pomodoro_service.py`), giao diện & chuông Pomodoro (`pacing_suggestion.*`, `pomodoro-chime.js`) | #16, #19, #68, #83, #111, #113 | 82 |
| 25S1010115 | Nguyễn Thị Thảo Vy | **TS05, US05, US11, US17, US23:** Xuất báo cáo CSV (UTF-8-BOM) & PDF tiếng Việt (`src/report_exporter.py`, `export_report.html`), dữ liệu mẫu (`sql/seed_data.sql`), benchmark SQL (`tests/bench_sql_queries.py`), Study Streak & Top Tasks | #17, #21, #63, #82, #99, #106 | 82 |
| 25S1020118 | Văn Hà Vy | **TS04, US04, US10, US16, US22:** Truy vấn SQL thống kê ngày/tuần (`sql/us10_daily_weekly_stats.sql`), giao diện responsive mobile (`style.css`), tự chỉnh phút tập trung (`custom-focus-minutes.js`), luân chuyển Học/Nghỉ (`pacing-ac3.js`), cảnh báo tab (`break-tab-alert.js`), thanh năng lượng & YouTube presets | #12, #60, #81, #105, #112, #116 | 59 |
| 25S1020111 | Nguyễn Thị Cẩm Tú | **TS06, US06, US12, US18, US24:** Kiểm thử tự động QA (`test_sql_integrity.py`, `test_auth.py`, `test_timer.py`, `test_energy.py`, `test_sprint4_features.py`, `test_background_feature.py`), báo cáo lỗi US18 (`docs/us18/*`) & Sprint 4 (`docs/bug-report-sprint4.md`), âm thanh Web Audio & ảnh nền 4 mùa (`pomodoro-sound.js`, `pomodoro-background.js`, `pomodoro-background-events.js`) | #6, #32, #70, #92, #115, #117 | 56 |
| 25S1020014 | Lê Vy Cầm | **TS03, US03, US09, US15, US21:** Thiết kế CSDL 5 bảng & sơ đồ ERD (`sql/schema.sql`, `docs/erd.dbml`, `docs/erd.png`), toàn bộ tính năng Quản lý Task (`src/api/task_routes.py`, `tasks.js`, `tasks.css`), tìm kiếm không dấu `fold_text()`, cảnh báo quá hạn & test lọc/hiệu năng task | #26, #36, #46, #74, #108, #109 | 56 |

Ghi chú: Họ và tên trong bảng là tên đầy đủ nộp học phần; tên hiển thị trên tài khoản Git/GitHub có thể khác. Cụ thể: `25S1010115` có 17 commit dùng email gõ thiếu chữ `g` (`vyyth20@mail.com`), và `25S1020014` commit bằng tên Git mặc định `Ten cua ban` (email `vycamle07@gmail.com`). Tỷ lệ **Đóng góp (%)** tính theo mốc hoàn tất tính năng Sprint 4 đến hết **23/12/2026** (371 non-merge commits: `25S1020046`: 85 → 100; `25S1020081`: 70 → 82; `25S1010115`: 70 → 82; `25S1020118`: 50 → 59; `25S1020111`: 48 → 56; `25S1020014`: 48 → 56), chưa cộng các commit bảo trì, khôi phục giao diện, sửa lỗi kiểm toán, bổ sung `/account`, cập nhật `README.md` và `Revert` từ **24–26/12/2026** (nếu tính cả đến `3a74dd2` ngày 26/12 là 389 non-merge commits: `102/70/70/50/49/48`). Không có commit nào đẩy hộ giữa các thành viên khác nhau.
