from daily_goal import get_validated_daily_goal


def analyze_hourly_completion(sessions: list[dict]) -> dict[int, dict]:
    """Thống kê số phiên hoàn thành, tổng số phiên và tỷ lệ hoàn thành theo từng giờ (0-23)."""
    hourly_stats: dict[int, dict] = {}

    for session in sessions or []:
        hour = session.get("hour", session.get("start_hour"))
        if not isinstance(hour, int) or not (0 <= hour <= 23):
            continue

        if hour not in hourly_stats:
            hourly_stats[hour] = {"completed": 0, "total": 0, "rate": 0.0}

        hourly_stats[hour]["total"] += 1
        if bool(session.get("completed", False)):
            hourly_stats[hour]["completed"] += 1

    for hour, stat in hourly_stats.items():
        stat["rate"] = stat["completed"] / stat["total"] if stat["total"] > 0 else 0.0

    return hourly_stats

def find_golden_hour(sessions: list[dict]) -> dict | None:
    """Tìm khung giờ có tỷ lệ hoàn thành phiên học cao nhất."""
    hourly_stats = analyze_hourly_completion(sessions)
    if not hourly_stats:
        return None

    best_hour = None
    best_rate = -1.0
    best_completed = -1

    for hour in sorted(hourly_stats.keys()):
        completed = hourly_stats[hour]["completed"]
        rate = hourly_stats[hour]["rate"]

        if (rate > best_rate) or (rate == best_rate and completed > best_completed):
            best_rate = rate
            best_completed = completed
            best_hour = hour

    return {
        "hour": best_hour,
        "time_range": f"{best_hour:02d}:00 - {best_hour + 1:02d}:00",
        "completion_rate": round(best_rate, 4),
        "completed": best_completed,
        "total": hourly_stats[best_hour]["total"],
    }


def build_daily_summary(goal_minutes, sessions: list[dict]) -> dict:
    """Tổng hợp mục tiêu ngày hợp lệ (AC1) và khung giờ vàng (AC2)."""
    return {
        "daily_goal_minutes": get_validated_daily_goal(goal_minutes),
        "golden_hour": find_golden_hour(sessions),
    }
from datetime import datetime, date, timedelta
from typing import List, Dict, Any
from config.database import get_db_connection


def _is_postgres(conn) -> bool:
    """Kiểm tra connection hiện tại là PostgreSQL hay SQLite."""
    module_name = type(conn).__module__.lower()
    return "psycopg" in module_name or "postgres" in module_name


def calculate_study_streak(user_id: int) -> Dict[str, int]:
    """Lấy danh sách ngày học hợp lệ từ study_sessions (SQLite & PostgreSQL)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholder = "%s" if _is_postgres(conn) else "?"

    try:
        query = f"""
            SELECT DISTINCT DATE(start_time) AS study_date
            FROM study_sessions
            WHERE user_id = {placeholder}
              AND duration_minutes > 0
            ORDER BY study_date DESC
        """
        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()

        if not rows:
            return {"current_streak": 0, "longest_streak": 0}

        study_dates: List[date] = []
        for row in rows:
            raw_val = row[0] if isinstance(row, tuple) else row["study_date"]
            if isinstance(raw_val, datetime):
                study_dates.append(raw_val.date())
            elif isinstance(raw_val, date):
                study_dates.append(raw_val)
            else:
                study_dates.append(datetime.strptime(str(raw_val)[:10], "%Y-%m-%d").date())

        return {"current_streak": 0, "longest_streak": 0, "_dates": study_dates}
    finally:
        cursor.close()
        conn.close()
from datetime import datetime, date, timedelta
from typing import List, Dict, Any
from config.database import get_db_connection


def _is_postgres(conn) -> bool:
    """Kiểm tra connection hiện tại là PostgreSQL hay SQLite."""
    module_name = type(conn).__module__.lower()
    return "psycopg" in module_name or "postgres" in module_name


def calculate_study_streak(user_id: int) -> Dict[str, int]:
    """
    Tính chuỗi ngày học liên tiếp (current_streak & longest_streak)
    từ bảng study_sessions. Tương thích đồng thời SQLite và PostgreSQL.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholder = "%s" if _is_postgres(conn) else "?"

    try:
        query = f"""
            SELECT DISTINCT DATE(start_time) AS study_date
            FROM study_sessions
            WHERE user_id = {placeholder}
              AND duration_minutes > 0
            ORDER BY study_date DESC
        """
        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()

        if not rows:
            return {"current_streak": 0, "longest_streak": 0}

        study_dates: List[date] = []
        for row in rows:
            raw_val = row[0] if isinstance(row, tuple) else row["study_date"]
            if isinstance(raw_val, datetime):
                study_dates.append(raw_val.date())
            elif isinstance(raw_val, date):
                study_dates.append(raw_val)
            else:
                study_dates.append(datetime.strptime(str(raw_val)[:10], "%Y-%m-%d").date())

        unique_dates = sorted(list(set(study_dates)), reverse=True)
        today = date.today()
        yesterday = today - timedelta(days=1)

        current_streak = 0
        if unique_dates[0] in (today, yesterday):
            current_streak = 1
            for i in range(len(unique_dates) - 1):
                if (unique_dates[i] - unique_dates[i + 1]).days == 1:
                    current_streak += 1
                else:
                    break

        longest_streak = 1
        temp_streak = 1
        for i in range(len(unique_dates) - 1):
            if (unique_dates[i] - unique_dates[i + 1]).days == 1:
                temp_streak += 1
                longest_streak = max(longest_streak, temp_streak)
            else:
                temp_streak = 1

        return {
            "current_streak": current_streak,
            "longest_streak": max(longest_streak, current_streak),
        }
    finally:
        cursor.close()
        conn.close()