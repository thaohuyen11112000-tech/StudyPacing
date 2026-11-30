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