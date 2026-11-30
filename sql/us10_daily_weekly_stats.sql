-- AC1: Tính tổng phút và tổng giờ học theo từng ngày (record_date) từ bảng study_sessions
SELECT
    record_date AS ngay_hoc,
    SUM(duration_minutes) AS tong_so_phut,
    ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
    COUNT(*) AS so_phien_hoc
FROM study_sessions
WHERE duration_minutes > 0 -- Chỉ lấy các phiên học có thời gian hợp lệ
GROUP BY record_date       -- Gom nhóm theo ngày (record_date)
ORDER BY record_date DESC; -- Sắp xếp ngày gần nhất lên trước