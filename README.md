## Triển khai trực tuyến 
**Link ứng dụng:** https://studypacing.onrender.com

## Hướng dẫn sử dụng các tính năng mới (Sprint 4 - US24)
**Cấu hình âm thanh Pomodoro:** Mở phần cài đặt âm thanh trên giao diện Pomodoro để điều chỉnh âm lượng và bật/tắt chuông báo. Cấu hình sẽ được tự động lưu vào `localStorage` (`studypacing_sound_settings_v1`) và giữ nguyên sau khi tải lại trang.
**Theo dõi tiến độ & Study Streak:** Hệ thống ghi nhận lịch sử học tập vào bảng `pacing_logs`, lọc các Task quá hạn và tự động tính chuỗi ngày học liên tiếp (Study Streak).
**Kiểm thử tự động:** Chạy lệnh `pytest tests/test_sprint4_features.py` để kiểm tra các chức năng của Sprint 4 (kết quả: **100% PASSED**).