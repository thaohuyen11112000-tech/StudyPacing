-- AC2: Thống kê tổng thời gian học và số phiên học theo từng khung giờ trong ngày của người dùng
SELECT
    CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio,
    SUM(duration_minutes) AS tong_so_phut,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0 AND start_time IS NOT NULL
GROUP BY khung_gio
ORDER BY tong_so_phut DESC, so_phien_hoc DESC;

-- AC2: Xác định Top 1 khung giờ vàng hiệu suất cao nhất của người dùng
SELECT
    CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio_vang,
    printf('%02d:00 - %02d:59', CAST(strftime('%H', start_time) AS INTEGER), CAST(strftime('%H', start_time) AS INTEGER)) AS khoang_thoi_gian,
    SUM(duration_minutes) AS tong_so_phut,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0 AND start_time IS NOT NULL
GROUP BY khung_gio_vang
ORDER BY tong_so_phut DESC, so_phien_hoc DESC
LIMIT 1;