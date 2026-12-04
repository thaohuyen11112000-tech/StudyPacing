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
    AC2: Thống kê tổng thời gian học và số phiên học theo từng khung giờ trong ngày.
    """
    query = """
        SELECT
            CAST(strftime('%H', start_time) AS INTEGER) AS khung_gio,
            SUM(duration_minutes) AS tong_so_phut,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0 AND start_time IS NOT NULL
        GROUP BY khung_gio
        ORDER BY tong_so_phut DESC, so_phien_hoc DESC;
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
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0 AND start_time IS NOT NULL
        GROUP BY khung_gio_vang
        ORDER BY tong_so_phut DESC, so_phien_hoc DESC
        LIMIT 1;
    """
    cursor = conn.execute(query, (user_id,))
    row = cursor.fetchone()
    if row is None:
        return None
    columns = [col[0] for col in cursor.description]
    return dict(zip(columns, row))

def get_dashboard_chart_data(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """
    US13: Chuẩn hóa dữ liệu từ các hàm SQL thống kê để truyền lên biểu đồ Chart.js trên Dashboard.
    """
    hourly_stats = get_hourly_performance_stats(conn, user_id)
    daily_stats = get_daily_study_stats(conn, user_id)
    golden_hour = get_golden_hour(conn, user_id)

    # Sắp xếp khung giờ tăng dần (0h -> 23h) để biểu đồ cột hiển thị theo trình tự thời gian trong ngày
    hourly_sorted = sorted(hourly_stats, key=lambda x: x["khung_gio"])
    hour_labels = [f"{item['khung_gio']}h" for item in hourly_sorted]
    hour_values = [item["tong_so_phut"] for item in hourly_sorted]

    # Sắp xếp ngày học tăng dần (cũ -> mới) để biểu đồ đường hiển thị tiến độ theo thời gian
    daily_sorted = sorted(daily_stats, key=lambda x: x["ngay_hoc"])
    date_labels = [str(item["ngay_hoc"]) for item in daily_sorted]
    date_values = [item["tong_so_phut"] for item in daily_sorted]

    return {
        "hour_labels": hour_labels,
        "hour_values": hour_values,
        "date_labels": date_labels,
        "date_values": date_values,
        "golden_hour": golden_hour,
    }