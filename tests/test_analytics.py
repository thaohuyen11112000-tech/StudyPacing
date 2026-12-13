from datetime import datetime, date, timedelta
from typing import List, Dict, Any
from config.database import get_db_connection

try:
    from src.services.daily_goal import get_validated_daily_goal
except ImportError:
    try:
        from daily_goal import get_validated_daily_goal
    except ImportError:
        def get_validated_daily_goal(goal_minutes) -> int:
            """Kiểm tra và trả về mục tiêu phút học hợp lệ mỗi ngày."""
            if not isinstance(goal_minutes, int) or isinstance(goal_minutes, bool) or goal_minutes <= 0:
                raise ValueError("Mục tiêu học mỗi ngày phải là số nguyên dương lớn hơn 0.")
            return goal_minutes


def _parse_hour(raw_hour: Any) -> int | None:
    if isinstance(raw_hour, bool):
        return None
    if isinstance(raw_hour, int):
        return raw_hour if 0 <= raw_hour <= 23 else None
    if isinstance(raw_hour, str) and raw_hour.strip().isdigit():
        val = int(raw_hour.strip())
        return val if 0 <= val <= 23 else None
    return None


def analyze_hourly_completion(sessions: list[dict]) -> dict[int, dict]:
    """Thống kê số phiên hoàn thành, tổng số phiên và tỷ lệ hoàn thành theo từng giờ (0-23)."""
    hourly_stats: dict[int, dict] = {}

    for session in sessions or []:
        raw_hour = session.get("hour", session.get("start_hour"))
        hour = _parse_hour(raw_hour)
        if hour is None:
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


def get_dashboard_chart_data(user_id: int, days: int = 7) -> Dict[str, Any]:
    """
    Tổng hợp dữ liệu biểu đồ thống kê Dashboard trong `days` ngày gần nhất.
    Tương thích đồng thời SQLite và Neon PostgreSQL.
    """
    today = date.today()
    start_date = today - timedelta(days=days - 1)
    start_str = start_date.isoformat()

    daily_map: Dict[str, int] = {
        (start_date + timedelta(days=i)).isoformat(): 0
        for i in range(days)
    }

    with get_db_connection() as conn:
        session_rows = conn.execute(
            """
            SELECT record_date, start_time, duration_minutes
            FROM study_sessions
            WHERE user_id = ? AND record_date >= ?
            ORDER BY record_date ASC
            """,
            (user_id, start_str),
        ).fetchall()

        task_rows = conn.execute(
            """
            SELECT status, priority, completed_minutes
            FROM tasks
            WHERE user_id = ?
            """,
            (user_id,),
        ).fetchall()

    total_minutes = 0
    completed_sessions = 0
    total_sessions = len(session_rows)
    hourly_sessions: List[Dict[str, Any]] = []

    for row in session_rows:
        if isinstance(row, (tuple, list)):
            rec_date, start_time, dur = row[0], row[1], row[2]
        else:
            rec_date = row["record_date"]
            start_time = row["start_time"]
            dur = row["duration_minutes"]

        minutes = int(dur or 0)
        is_valid_session = minutes > 0
        total_minutes += minutes
        if is_valid_session:
            completed_sessions += 1

        day_key = rec_date.isoformat() if isinstance(rec_date, (date, datetime)) else str(rec_date)[:10]
        if day_key in daily_map:
            daily_map[day_key] += minutes

        if start_time:
            try:
                hr = int(str(start_time).split(":")[0])
                hourly_sessions.append({"hour": hr, "completed": is_valid_session})
            except (ValueError, IndexError):
                pass

    total_tasks = len(task_rows)
    completed_tasks = 0
    priority_minutes = {"High": 0, "Medium": 0, "Low": 0}
    for t in task_rows:
        if isinstance(t, (tuple, list)):
            st, prio, c_min = t[0], t[1], t[2]
        else:
            st, prio, c_min = t["status"], t["priority"], t["completed_minutes"]
        if st == "Completed":
            completed_tasks += 1
        if prio in priority_minutes:
            priority_minutes[prio] += int(c_min or 0)

    labels = list(daily_map.keys())
    values = list(daily_map.values())
    hourly_stats = analyze_hourly_completion(hourly_sessions)
    hour_labels = [f"{h:02d}h" for h in range(24)]
    hour_values = [hourly_stats.get(h, {}).get("completed", 0) for h in range(24)]
    golden = find_golden_hour(hourly_sessions)
    streak = calculate_study_streak(user_id)

    return {
        "labels": labels,
        "daily_minutes": values,
        "date_labels": labels,
        "date_values": values,
        "hour_labels": hour_labels,
        "hour_values": hour_values,
        "datasets": [{"label": "Phút tự học", "data": values}],
        "total_minutes": total_minutes,
        "total_hours": round(total_minutes / 60, 1),
        "total_sessions": total_sessions,
        "completed_sessions": completed_sessions,
        "total_tasks": total_tasks,
        "completed_tasks": completed_tasks,
        "priority_minutes": priority_minutes,
        "golden_hour": golden,
        "streak": streak,
    }


def calculate_study_streak(user_id: int) -> Dict[str, int]:
    """
    Tính chuỗi ngày học liên tiếp (current_streak & longest_streak)
    từ bảng study_sessions. Tương thích đồng thời SQLite và PostgreSQL.
    """
    query = """
        SELECT DISTINCT record_date AS study_date
        FROM study_sessions
        WHERE user_id = ?
          AND duration_minutes > 0
        ORDER BY study_date DESC
    """
    with get_db_connection() as conn:
        rows = conn.execute(query, (user_id,)).fetchall()

    if not rows:
        return {"current_streak": 0, "longest_streak": 0}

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


def _format_top_task_row(row) -> dict:
    """Chuẩn hóa một bản ghi task (tuple hoặc dict/Row) thành dict đồng nhất."""
    if isinstance(row, (tuple, list)):
        task_id, title, priority, status, mins = row
    else:
        task_id = row["task_id"]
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


def get_top_tasks(user_id: int, limit: int = 5) -> list[dict]:
    """Lấy danh sách Top bài tập có tổng thời gian hoàn thành cao nhất."""
    query = """
        SELECT
            task_id,
            title,
            priority,
            status,
            COALESCE(completed_minutes, 0) AS completed_minutes
        FROM tasks
        WHERE user_id = ?
          AND COALESCE(completed_minutes, 0) > 0
        ORDER BY completed_minutes DESC, task_id ASC
        LIMIT ?
    """
    with get_db_connection() as conn:
        rows = conn.execute(query, (user_id, limit)).fetchall()
    return [_format_top_task_row(row) for row in rows]