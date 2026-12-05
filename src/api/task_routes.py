"""
task_routes.py - US15 (TV3): API cho giao diện index.html.
  GET /api/tasks           : danh sách Task
  GET /api/daily-progress  : tiến độ mục tiêu học trong ngày
Đặt tại: src/api/task_routes.py
"""
from datetime import date

from fastapi import APIRouter

from config.database import get_db_connection

router = APIRouter(prefix="/api", tags=["tasks"])

# Mục tiêu mặc định (phút) khi không tìm thấy người dùng (theo US04 của nhóm)
DEFAULT_DAILY_GOAL_MINUTES = 180

# Sắp xếp: High > Medium > Low; cùng mức thì thời hạn gần nhất lên trước,
# Task không có thời hạn xếp cuối.
LIST_TASKS_SQL = """
    SELECT task_id, user_id, title, description, due_date,
           priority, status, completed_minutes
    FROM tasks
    WHERE user_id = ?
    ORDER BY
        CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END,
        due_date IS NULL,
        due_date
"""

# Tổng số phút đã học trong một ngày (record_date dạng YYYY-MM-DD)
STUDIED_TODAY_SQL = """
    SELECT COALESCE(SUM(duration_minutes), 0)
    FROM study_sessions
    WHERE user_id = ? AND record_date = ?
"""

DAILY_GOAL_SQL = "SELECT daily_goal_minutes FROM users WHERE user_id = ?"


@router.get("/tasks")
async def list_tasks(user_id: int = 1):
    """Trả về danh sách Task của một người học dưới dạng JSON."""
    with get_db_connection() as conn:
        cursor = conn.execute(LIST_TASKS_SQL, (user_id,))
        columns = [col[0] for col in cursor.description]
        tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return {"user_id": user_id, "tasks": tasks}


@router.get("/daily-progress")
async def daily_progress(user_id: int = 1):
    """Trả về số phút đã học hôm nay, mục tiêu ngày và phần trăm hoàn thành."""
    today = date.today().isoformat()
    with get_db_connection() as conn:
        studied = conn.execute(STUDIED_TODAY_SQL, (user_id, today)).fetchone()[0]
        row = conn.execute(DAILY_GOAL_SQL, (user_id,)).fetchone()

    goal = row[0] if row and row[0] else DEFAULT_DAILY_GOAL_MINUTES
    percent = min(100, round(studied / goal * 100))
    return {
        "user_id": user_id,
        "date": today,
        "studied_minutes": studied,
        "goal_minutes": goal,
        "percent": percent,
    }