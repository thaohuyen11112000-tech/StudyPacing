"""
task_routes.py - US15 (TV3): API danh sách Task cho giao diện index.html.
Đặt tại: src/api/task_routes.py
"""
from fastapi import APIRouter

from config.database import get_db_connection

router = APIRouter(prefix="/api", tags=["tasks"])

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


@router.get("/tasks")
async def list_tasks(user_id: int = 1):
    """Trả về danh sách Task của một người học dưới dạng JSON."""
    with get_db_connection() as conn:
        cursor = conn.execute(LIST_TASKS_SQL, (user_id,))
        columns = [col[0] for col in cursor.description]
        tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return {"user_id": user_id, "tasks": tasks}