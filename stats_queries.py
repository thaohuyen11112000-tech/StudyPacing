import sqlite3
from typing import Any


def get_daily_study_stats(conn: sqlite3.Connection, user_id: int) -> list[dict[str, Any]]:
    """
    AC1: Lấy thống kê tổng số phút, tổng số giờ và số phiên học theo từng ngày của người dùng.
    """
    query = """
        SELECT
            record_date AS ngay_hoc,
            SUM(duration_minutes) AS tong_so_phut,
            ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0
        GROUP BY record_date
        ORDER BY record_date DESC;
    """
    cursor = conn.execute(query, (user_id,))
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_weekly_study_stats(conn: sqlite3.Connection, user_id: int) -> list[dict[str, Any]]:
    """
    AC1: Lấy thống kê tổng số phút, tổng số giờ và số phiên học theo từng tuần của người dùng.
    """
    query = """
        SELECT
            strftime('%Y-W%W', record_date) AS ma_tuan,
            date(record_date, 'weekday 0', '-6 days') AS ngay_dau_tuan,
            SUM(duration_minutes) AS tong_so_phut,
            ROUND(SUM(duration_minutes) / 60.0, 2) AS tong_so_gio,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0
        GROUP BY strftime('%Y-W%W', record_date)
        ORDER BY ma_tuan DESC;
    """
    cursor = conn.execute(query, (user_id,))
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]

def get_hourly_performance_stats(conn: sqlite3.Connection, user_id: int) -> list[dict[str, Any]]:
    """
    AC2: Thống kê tổng thời gian học và điểm tập trung trung bình theo từng khung giờ trong ngày.
    """
    query = """
        SELECT
            CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio,
            SUM(duration_minutes) AS tong_so_phut,
            ROUND(AVG(focus_score), 2) AS diem_tap_trung_tb,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0
        GROUP BY khung_gio
        ORDER BY tong_so_phut DESC, diem_tap_trung_tb DESC;
    """
    cursor = conn.execute(query, (user_id,))
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_golden_hour(conn: sqlite3.Connection, user_id: int) -> dict[str, Any] | None:
    """
    AC2: Xác định Top 1 khung giờ vàng (Golden Hour) hiệu suất cao nhất của người dùng.
    Trả về None nếu người dùng chưa có phiên học hợp lệ nào.
    """
    query = """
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
    """
    cursor = conn.execute(query, (user_id,))
    row = cursor.fetchone()
    if row is None:
        return None
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))