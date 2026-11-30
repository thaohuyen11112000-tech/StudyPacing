-- ==========================================
-- SEED DATA FOR STUDYPACING (SPRINT 2 - US11)
-- Commit 1: 10 sample users
-- ==========================================

INSERT INTO users (username, email, daily_goal_minutes, created_at) VALUES
('user01', 'user01@studypacing.local', 180, '2026-11-20 08:00:00'),
('user02', 'user02@studypacing.local', 120, '2026-11-20 08:15:00'),
('user03', 'user03@studypacing.local', 240, '2026-11-20 09:00:00'),
('user04', 'user04@studypacing.local', 180, '2026-11-21 07:30:00'),
('user05', 'user05@studypacing.local', 150, '2026-11-21 10:00:00'),
('user06', 'user06@studypacing.local', 200, '2026-11-22 14:00:00'),
('user07', 'user07@studypacing.local', 90,  '2026-11-23 08:45:00'),
('user08', 'user08@studypacing.local', 180, '2026-11-24 19:00:00'),
('user09', 'user09@studypacing.local', 300, '2026-11-25 06:30:00'),
('user10', 'user10@studypacing.local', 180, '2026-11-26 20:00:00');
-- ==========================================
-- Commit 2: 20 sample tasks
-- ==========================================

INSERT INTO tasks (user_id, title, description, due_date, priority, status, completed_minutes) VALUES
(1,  'Ôn tập Giải tích 1', 'Giải bài tập chuỗi số và tích phân suy rộng', '2026-12-03', 'High',   'Doing', 50),
(1,  'Đọc tài liệu Python cơ bản', 'Ôn tập list, dict và hàm trong Python', '2026-12-05', 'Medium', 'Todo',  25),
(2,  'Làm bài tập Toán rời rạc', 'Luyện tập phần đồ thị và cây', '2026-12-02', 'High',   'Done',  75),
(2,  'Soạn slide thuyết trình nhóm', 'Chuẩn bị phần mở đầu và demo', '2026-12-06', 'Medium', 'Todo',  0),
(3,  'Luyện thuật toán sắp xếp', 'Cài đặt Bubble Sort, Insertion Sort và Selection Sort', '2026-12-03', 'High',   'Doing', 100),
(3,  'Tóm tắt chương Đại số tuyến tính', 'Ghi chú không gian vector và ma trận', '2026-12-07', 'Low',    'Todo',  0),
(4,  'Ôn từ vựng tiếng Anh chuyên ngành', 'Học 40 từ vựng về cơ sở dữ liệu', '2026-12-02', 'Medium', 'Doing', 50),
(4,  'Làm đề kiểm tra trắc nghiệm', 'Hoàn thành đề số 1 trên hệ thống', '2026-12-04', 'High',   'Todo',  25),
(5,  'Thực hành truy vấn SQL cơ bản', 'Viết các câu lệnh SELECT, JOIN và GROUP BY', '2026-12-03', 'High',   'Done',  80),
(5,  'Rà soát báo cáo thực hành', 'Kiểm tra lỗi chính tả và bảng số liệu', '2026-12-08', 'Low',    'Todo',  0),
(6,  'Ôn tập kiến trúc máy tính', 'Xem lại thanh ghi, bộ nhớ cache và ngắt', '2026-12-04', 'Medium', 'Doing', 50),
(6,  'Viết hàm kiểm thử đơn vị', 'Viết thêm test case cho module tính toán', '2026-12-06', 'High',   'Todo',  0),
(7,  'Đọc chương Phương pháp nghiên cứu', 'Tổng hợp cách đặt câu hỏi nghiên cứu', '2026-12-05', 'Low',    'Todo',  25),
(7,  'Làm bài tập thống kê ứng dụng', 'Tính trung bình, phương sai và phân phối', '2026-12-07', 'Medium', 'Doing', 45),
(8,  'Ôn tập hệ điều hành', 'Ôn lập lịch CPU và đồng bộ tiến trình', '2026-12-03', 'High',   'Doing', 75),
(8,  'Dọn ghi chú môn học', 'Sắp xếp lại tài liệu theo từng tuần', '2026-12-09', 'Low',    'Done',  30),
(9,  'Giải bộ đề ôn tập cuối kỳ', 'Làm trọn vẹn 2 đề trong thời gian quy định', '2026-12-04', 'High',   'Doing', 120),
(9,  'Tổng hợp công thức quan trọng', 'Làm bảng tóm tắt công thức để tra cứu nhanh', '2026-12-06', 'Medium', 'Todo',  50),
(10, 'Đọc tài liệu về tối ưu CSDL', 'Tìm hiểu cách đánh index và tối ưu truy vấn', '2026-12-05', 'Medium', 'Doing', 50),
(10, 'Chuẩn bị câu hỏi thảo luận nhóm', 'Ghi lại các điểm cần trao đổi với nhóm', '2026-12-07', 'Low',    'Todo',  0);
-- ==========================================
-- Commit 3: 50 sample study sessions
-- ==========================================

INSERT INTO study_sessions (user_id, task_id, record_date, start_time, duration_minutes) VALUES
(1,  1,  '2026-11-24', '08:00:00', 25),
(1,  1,  '2026-11-24', '08:30:00', 25),
(1,  2,  '2026-11-25', '19:30:00', 25),
(1,  1,  '2026-11-26', '20:00:00', 50),
(1,  2,  '2026-11-27', '21:00:00', 30),
(2,  3,  '2026-11-24', '07:30:00', 25),
(2,  3,  '2026-11-24', '08:05:00', 50),
(2,  4,  '2026-11-25', '14:00:00', 25),
(2,  3,  '2026-11-26', '19:45:00', 25),
(2,  4,  '2026-11-27', '20:30:00', 45),
(3,  5,  '2026-11-24', '09:00:00', 50),
(3,  5,  '2026-11-25', '09:30:00', 50),
(3,  6,  '2026-11-25', '20:15:00', 25),
(3,  5,  '2026-11-26', '21:00:00', 50),
(3,  6,  '2026-11-27', '08:15:00', 30),
(4,  7,  '2026-11-24', '15:00:00', 25),
(4,  7,  '2026-11-25', '15:35:00', 25),
(4,  8,  '2026-11-25', '20:00:00', 25),
(4,  8,  '2026-11-26', '19:30:00', 50),
(4,  7,  '2026-11-27', '07:45:00', 25),
(5,  9,  '2026-11-24', '10:00:00', 40),
(5,  9,  '2026-11-25', '10:50:00', 40),
(5,  10, '2026-11-25', '16:00:00', 25),
(5,  9,  '2026-11-26', '20:20:00', 30),
(5,  10, '2026-11-27', '19:00:00', 25),
(6,  11, '2026-11-24', '14:15:00', 25),
(6,  11, '2026-11-25', '14:50:00', 25),
(6,  12, '2026-11-25', '21:10:00', 50),
(6,  12, '2026-11-26', '20:00:00', 25),
(6,  11, '2026-11-27', '09:15:00', 35),
(7,  13, '2026-11-24', '08:20:00', 25),
(7,  14, '2026-11-25', '19:15:00', 25),
(7,  14, '2026-11-25', '19:50:00', 20),
(7,  13, '2026-11-26', '15:30:00', 25),
(7,  14, '2026-11-27', '20:10:00', 30),
(8,  15, '2026-11-24', '19:30:00', 50),
(8,  15, '2026-11-25', '20:05:00', 25),
(8,  16, '2026-11-25', '21:00:00', 30),
(8,  15, '2026-11-26', '08:00:00', 25),
(8,  16, '2026-11-27', '19:40:00', 25),
(9,  17, '2026-11-24', '06:45:00', 60),
(9,  17, '2026-11-25', '07:00:00', 60),
(9,  18, '2026-11-25', '20:30:00', 50),
(9,  17, '2026-11-26', '06:30:00', 45),
(9,  18, '2026-11-27', '21:15:00', 40),
(10, 19, '2026-11-24', '20:00:00', 25),
(10, 19, '2026-11-25', '20:35:00', 25),
(10, 20, '2026-11-25', '21:20:00', 25),
(10, 19, '2026-11-26', '19:50:00', 30),
(10, 20, '2026-11-27', '08:30:00', 25);
