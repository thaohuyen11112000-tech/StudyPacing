from datetime import datetime, date, timedelta
from typing import List, Dict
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