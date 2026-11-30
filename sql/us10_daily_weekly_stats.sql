-- AC1: Tính tổng phút và tổng giờ học theo từng ngày (record_date) của từng người dùng
SELECT
    record_date AS ngay_hoc,
    SUM(duration_minutes) AS tong_so_phut,
    ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0 -- Lọc đúng người dùng và thời gian hợp lệ
GROUP BY record_date                     -- Gom nhóm theo ngày (record_date)
ORDER BY record_date DESC;               -- Sắp xếp ngày gần nhất lên trước

-- Bổ sung: Tính tổng phút và tổng giờ học theo từng tuần của từng người dùng
SELECT
    strftime('%Y-W%W', record_date) AS ma_tuan,
    date(record_date, 'weekday 0', '-6 days') AS ngay_dau_tuan,
    SUM(duration_minutes) AS tong_so_phut,
    ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE user_id = ? AND duration_minutes > 0 -- Lọc đúng người dùng và thời gian hợp lệ
GROUP BY strftime('%Y-W%W', record_date)   -- Gom nhóm theo tuần
ORDER BY ma_tuan DESC;