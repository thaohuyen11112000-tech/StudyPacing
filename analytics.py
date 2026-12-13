from datetime import datetime, date, timedelta
from typing import List, Dict
from config.database import get_db_connection
def _is_postgres(conn) -> bool:
    """Kiểm tra connection là PostgreSQL hay SQLite."""
    module_name = type(conn).__module__.lower()
    return "psycopg" in module_name or "postgres" in module_name


def get_validated_daily_goal(goal_minutes) -> int:
    """Kiểm tra và trả về mục tiêu phút học hợp lệ mỗi ngày."""
    if not isinstance(goal_minutes, int) or isinstance(goal_minutes, bool) or goal_minutes <= 0:
        raise ValueError("Mục tiêu học mỗi ngày phải là số nguyên dương lớn hơn 0.")
    return goal_minutes


def find_golden_hour(sessions: list[dict]) -> str | None:
    """Tìm khung giờ có tổng thời gian tập trung cao nhất."""
    if not sessions:
        return None

    hour_totals: dict[int, int] = {}
    for session in sessions:
        duration = session.get("duration_minutes", 0)
        start_time = session.get("start_time")
        if not start_time or duration <= 0:
            continue
        try:
            hour = int(str(start_time).split(":")[0])
            if 0 <= hour <= 23:
                hour_totals[hour] = hour_totals.get(hour, 0) + duration
        except (ValueError, IndexError):
            continue

    if not hour_totals:
        return None

    best_hour = max(hour_totals.items(), key=lambda item: (-item[1], item[0]))[0]
    next_hour = (best_hour + 1) % 24
    return f"{best_hour:02d}:00 - {next_hour:02d}:00"


def build_daily_summary(goal_minutes, sessions: list[dict]) -> dict:
    """Tổng hợp nhanh mục tiêu ngày và khung giờ vàng."""
    return {
        "daily_goal_minutes": get_validated_daily_goal(goal_minutes),
        "golden_hour": find_golden_hour(sessions),
    }
def _fetch_study_dates(user_id: int) -> List[date]:
    """Lấy và chuẩn hóa danh sách ngày học hợp lệ từ study_sessions."""
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholder = "%s" if _is_postgres(conn) else "?"

    try:
        query = f"""
            SELECT DISTINCT record_date AS study_date
            FROM study_sessions
            WHERE user_id = {placeholder}
              AND duration_minutes > 0
            ORDER BY study_date DESC
        """
        cursor.execute(query, (user_id,))
        rows = cursor.fetchall()

        study_dates: List[date] = []
        for row in rows:
            raw_val = row[0] if isinstance(row, (tuple, list)) else row["study_date"]
            if not raw_val:
                continue
            if isinstance(raw_val, datetime):
                study_dates.append(raw_val.date())
            elif isinstance(raw_val, date):
                study_dates.append(raw_val)
            else:
                try:
                    study_dates.append(date.fromisoformat(str(raw_val)[:10]))
                except ValueError:
                    continue
        return study_dates
    finally:
        cursor.close()
        conn.close()
def _compute_streaks(study_dates: List[date]) -> Dict[str, int]:
    """Tính chuỗi ngày học hiện tại (current_streak) và dài nhất (longest_streak)."""
    if not study_dates:
        return {"current_streak": 0, "longest_streak": 0}

    unique_dates = sorted(set(study_dates), reverse=True)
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
def calculate_study_streak(user_id: int) -> Dict[str, int]:
    """Tính chuỗi ngày học liên tiếp từ bảng study_sessions."""
    dates = _fetch_study_dates(user_id)
    return _compute_streaks(dates)
def _format_top_task_row(row) -> dict:
    """Chuẩn hóa một bản ghi task (tuple hoặc dict/Row) thành dict đồng nhất."""
    if isinstance(row, (tuple, list)):
        task_id, title, priority, status, mins = row
    else:
        task_id = row["id"]
        title = row["title"]
        priority = row["priority"]
        status = row["status"]
        mins = row["completed_minutes"]

    minutes_int = int(mins or 0)
    return {
        "id": task_id,
        "title": title,
        "priority": priority,
        "status": status,
        "completed_minutes": minutes_int,
        "completed_hours": round(minutes_int / 60.0, 2),
    }
def _query_top_tasks_rows(user_id: int, limit: int = 5):
    """Truy vấn các bài tập theo completed_minutes giảm dần (SQLite & PostgreSQL)."""
    conn = get_db_connection()
    cursor = conn.cursor()
    placeholder = "%s" if _is_postgres(conn) else "?"

    try:
        query = f"""
            SELECT
                id,
                title,
                priority,
                status,
                COALESCE(completed_minutes, 0) AS completed_minutes
            FROM tasks
            WHERE user_id = {placeholder}
              AND COALESCE(completed_minutes, 0) > 0
            ORDER BY completed_minutes DESC, id ASC
            LIMIT {placeholder}
        """
        cursor.execute(query, (user_id, limit))
        return cursor.fetchall()
    finally:
        cursor.close()
        conn.close()
def get_top_tasks(user_id: int, limit: int = 5) -> list[dict]:
    """Lấy danh sách Top 5 bài tập có tổng thời gian hoàn thành cao nhất."""
    rows = _query_top_tasks_rows(user_id=user_id, limit=limit)
    return [_format_top_task_row(row) for row in rows]