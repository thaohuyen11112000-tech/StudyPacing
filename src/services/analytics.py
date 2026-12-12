from typing import Any


def get_daily_study_stats(conn: Any, user_id: int) -> list[dict[str, Any]]:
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
        ORDER BY record_date DESC
    """
    cursor = conn.execute(query, (user_id,))
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_hourly_performance_stats(conn: Any, user_id: int) -> list[dict[str, Any]]:
    """
    AC2: Thống kê tổng thời gian học và số phiên học theo từng khung giờ trong ngày.
    Dùng SUBSTR(start_time, 1, 2) để tương thích 100% cả SQLite và PostgreSQL.
    """
    query = """
        SELECT
            CAST(SUBSTR(start_time, 1, 2) AS INTEGER) AS khung_gio,
            SUM(duration_minutes) AS tong_so_phut,
            COUNT(*) AS so_phien_hoc
        FROM study_sessions
        WHERE user_id = ? AND duration_minutes > 0 AND start_time IS NOT NULL AND LENGTH(start_time) >= 2
        GROUP BY CAST(SUBSTR(start_time, 1, 2) AS INTEGER)
        ORDER BY tong_so_phut DESC, so_phien_hoc DESC
    """
    cursor = conn.execute(query, (user_id,))
    columns = [col[0] for col in cursor.description]
    return [dict(zip(columns, row)) for row in cursor.fetchall()]


def get_golden_hour(conn: Any, user_id: int) -> dict[str, Any] | None:
    """
    AC2: Xác định Top 1 khung giờ vàng (Golden Hour) hiệu suất cao nhất của người dùng.
    """
    hourly = get_hourly_performance_stats(conn, user_id)
    if not hourly:
        return None
    top = hourly[0]
    h = int(top["khung_gio"])
    return {
        "khung_gio_vang": h,
        "khoang_thoi_gian": f"{h:02d}:00 - {h:02d}:59",
        "tong_so_phut": int(top["tong_so_phut"]),
        "so_phien_hoc": int(top["so_phien_hoc"]),
    }


def get_dashboard_chart_data(conn: Any, user_id: int) -> dict[str, Any]:
    """
    US13: Chuẩn hóa dữ liệu từ các hàm SQL thống kê để truyền lên biểu đồ Chart.js trên Dashboard.
    """
    hourly_stats = get_hourly_performance_stats(conn, user_id)
    daily_stats = get_daily_study_stats(conn, user_id)
    golden_hour = get_golden_hour(conn, user_id)

    hourly_sorted = sorted(hourly_stats, key=lambda x: x["khung_gio"])
    hour_labels = [f"{item['khung_gio']}h" for item in hourly_sorted]
    hour_values = [int(item["tong_so_phut"]) for item in hourly_sorted]

    daily_sorted = sorted(daily_stats, key=lambda x: x["ngay_hoc"])
    date_labels = [str(item["ngay_hoc"]) for item in daily_sorted]
    date_values = [int(item["tong_so_phut"]) for item in daily_sorted]

    return {
        "hour_labels": hour_labels,
        "hour_values": hour_values,
        "date_labels": date_labels,
        "date_values": date_values,
        "golden_hour": golden_hour,
    }