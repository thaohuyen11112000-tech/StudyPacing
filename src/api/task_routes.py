"""
task_routes.py - API Task và mục tiêu ngày cho giao diện index.html.
  GET  /api/tasks            : danh sách Task            (US15)
  GET  /api/daily-progress   : tiến độ mục tiêu ngày     (US15)
  POST /api/tasks            : thêm Task mới             (US21)
  PUT  /api/tasks/{task_id}  : sửa Task / đổi trạng thái (US21)
Đặt tại: src/api/task_routes.py
"""
import sqlite3
from datetime import date
from typing import Literal, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from config.database import get_db_connection

router = APIRouter(prefix="/api", tags=["tasks"])

# Mục tiêu mặc định (phút) khi không tìm thấy người dùng (theo US04 của nhóm)
DEFAULT_DAILY_GOAL_MINUTES = 180

# Các cột trả về cho một Task
TASK_COLUMNS = (
    "task_id, user_id, title, description, due_date, "
    "priority, status, completed_minutes"
)

# Sắp xếp: High > Medium > Low; cùng mức thì thời hạn gần nhất lên trước,
# Task không có thời hạn xếp cuối.
LIST_TASKS_SQL = f"""
    SELECT {TASK_COLUMNS}
    FROM tasks
    WHERE user_id = ?
    ORDER BY
        CASE priority WHEN 'High' THEN 0 WHEN 'Medium' THEN 1 ELSE 2 END,
        due_date IS NULL,
        due_date
"""

GET_TASK_SQL = f"SELECT {TASK_COLUMNS} FROM tasks WHERE task_id = ?"

INSERT_TASK_SQL = """
    INSERT INTO tasks (user_id, title, description, due_date,
                       priority, status, completed_minutes)
    VALUES (?, ?, ?, ?, ?, 'Todo', 0)
"""

# Tổng số phút đã học trong một ngày (record_date dạng YYYY-MM-DD)
STUDIED_TODAY_SQL = """
    SELECT COALESCE(SUM(duration_minutes), 0)
    FROM study_sessions
    WHERE user_id = ? AND record_date = ?
"""

DAILY_GOAL_SQL = "SELECT daily_goal_minutes FROM users WHERE user_id = ?"


class TaskCreate(BaseModel):
    """Dữ liệu người dùng gửi lên khi thêm Task (kiểm tra tự động)."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: str = Field(min_length=1, max_length=200)
    description: str = Field(default="", max_length=2000)
    priority: Literal["High", "Medium", "Low"] = "Medium"
    due_date: Optional[date] = None


class TaskUpdate(BaseModel):
    """Cập nhật từng phần: chỉ trường nào được gửi lên thì mới bị đổi."""

    model_config = ConfigDict(str_strip_whitespace=True)

    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    priority: Optional[Literal["High", "Medium", "Low"]] = None
    status: Optional[Literal["Todo", "Doing", "Done"]] = None
    due_date: Optional[date] = None


@router.get("/tasks")
async def list_tasks(user_id: int = 1):
    """Trả về danh sách Task của một người học dưới dạng JSON."""
    with get_db_connection() as conn:
        cursor = conn.execute(LIST_TASKS_SQL, (user_id,))
        columns = [col[0] for col in cursor.description]
        tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return {"user_id": user_id, "tasks": tasks}


@router.post("/tasks", status_code=201)
async def create_task(task: TaskCreate, user_id: int = 1):
    """Thêm một Task mới (trạng thái Todo) và trả về Task vừa tạo."""
    due_date = task.due_date.isoformat() if task.due_date else None
    try:
        with get_db_connection() as conn:
            cursor = conn.execute(
                INSERT_TASK_SQL,
                (user_id, task.title, task.description, due_date, task.priority),
            )
            row = conn.execute(GET_TASK_SQL, (cursor.lastrowid,)).fetchone()
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=400, detail="Người dùng không tồn tại")
    return dict(row)


@router.put("/tasks/{task_id}")
async def update_task(task_id: int, task: TaskUpdate, user_id: int = 1):
    """Sửa Task hoặc đổi trạng thái. Chỉ sửa được Task của chính người dùng."""
    fields = task.model_dump(exclude_unset=True)
    if not fields:
        raise HTTPException(status_code=400, detail="Không có dữ liệu để cập nhật")

    # title, priority, status không được phép gửi null
    for key in ("title", "priority", "status"):
        if key in fields and fields[key] is None:
            raise HTTPException(status_code=422, detail=f"{key} không được để trống")

    if "description" in fields and fields["description"] is None:
        fields["description"] = ""
    if "due_date" in fields and fields["due_date"] is not None:
        fields["due_date"] = fields["due_date"].isoformat()

    # Tên cột lấy từ các trường của TaskUpdate (cố định), nên an toàn khi ghép chuỗi
    assignments = ", ".join(f"{column} = ?" for column in fields)
    sql = f"UPDATE tasks SET {assignments} WHERE task_id = ? AND user_id = ?"

    with get_db_connection() as conn:
        cursor = conn.execute(sql, (*fields.values(), task_id, user_id))
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài tập")
        row = conn.execute(GET_TASK_SQL, (task_id,)).fetchone()
    return dict(row)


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