-- AC2: Thống kê tổng thời gian học và mức độ tập trung theo từng khung giờ trong ngày của người dùng
SELECT
    CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio,
    SUM(duration_minutes) AS tong_so_phut,
    ROUND(AVG(focus_score), 2) AS diem_tap_trung_tb,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0 -- Lọc đúng người dùng và phiên học hợp lệ
GROUP BY khung_gio                         -- Gom nhóm theo từng giờ trong ngày (0 - 23)
ORDER BY tong_so_phut DESC, diem_tap_trung_tb DESC;

-- Bổ sung: Xác định Top 1 "Khung giờ vàng" (Golden Hour) hiệu suất cao nhất của người dùng
SELECT
    CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio_vang,
    printf('%02d:00 - %02d:59', CAST(strftime('%H', start_time) AS INTEGER), CAST(strftime('%H', start_time) AS INTEGER)) AS khoang_thoi_gian,
    SUM(duration_minutes) AS tong_so_phut,
    ROUND(AVG(focus_score), 2) AS diem_tap_trung_tb,
    ROUND(SUM(duration_minutes * COALESCE(focus_score, 3)) / 60.0, 2) AS chi_so_hieu_suat
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0
GROUP BY khung_gio_vang
ORDER BY chi_so_hieu_suat DESC, tong_so_phut DESC
LIMIT 1;