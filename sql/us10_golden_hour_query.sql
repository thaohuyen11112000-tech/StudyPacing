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