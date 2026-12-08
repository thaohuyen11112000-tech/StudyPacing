"""
task_routes.py - Đầy đủ API cho Không gian học Pomodoro & Quản lý Task:
  GET    /api/tasks              : Lấy danh sách bài tập
  POST   /api/tasks              : Thêm bài tập mới (Vá BUG-04)
  PUT    /api/tasks/{task_id}    : Cập nhật / Đánh dấu hoàn thành bài tập
  DELETE /api/tasks/{task_id}    : Xóa bài tập
  GET    /api/daily-progress     : Lấy tiến độ tự học hôm nay
  PUT    /api/daily-goal         : Cập nhật mục tiêu ngày (Vá BUG-05)
  POST   /api/sessions           : Lưu phiên học Pomodoro (Vá BUG-06)
"""
from datetime import date, datetime
from typing import Optional

from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel

from config.database import get_db_connection

router = APIRouter(prefix="/api", tags=["tasks"])

DEFAULT_DAILY_GOAL_MINUTES = 180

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

STUDIED_TODAY_SQL = """
    SELECT COALESCE(SUM(duration_minutes), 0)
    FROM study_sessions
    WHERE user_id = ? AND record_date = ?
"""

DAILY_GOAL_SQL = "SELECT daily_goal_minutes FROM users WHERE user_id = ?"


def _resolve_user_id(request: Request, fallback_uid: Optional[int] = None) -> int:
    session_uid = request.session.get("user_id") if hasattr(request, "session") else None
    if session_uid:
        return int(session_uid)
    return int(fallback_uid) if fallback_uid else 1


class TaskCreate(BaseModel):
    user_id: Optional[int] = None
    title: str
    description: Optional[str] = ""
    due_date: Optional[str] = None
    priority: Optional[str] = "Medium"


class TaskUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    due_date: Optional[str] = None
    priority: Optional[str] = None
    status: Optional[str] = None


class DailyGoalUpdate(BaseModel):
    user_id: Optional[int] = None
    daily_goal_minutes: int


class SessionCreate(BaseModel):
    user_id: Optional[int] = None
    task_id: Optional[int] = None
    duration_minutes: int
    energy_level: Optional[int] = 3
    break_minutes: Optional[int] = 5
    session_type: Optional[str] = "focus"


@router.get("/tasks")
async def list_tasks(request: Request, user_id: Optional[int] = None):
    """Trả về danh sách Task của người học hiện tại."""
    uid = _resolve_user_id(request, user_id)
    with get_db_connection() as conn:
        cursor = conn.execute(LIST_TASKS_SQL, (uid,))
        columns = [col[0] for col in cursor.description]
        tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]
    return {"user_id": uid, "tasks": tasks}


@router.post("/tasks", status_code=201)
async def create_task(request: Request, payload: TaskCreate):
    """Tạo bài tập mới (Vá BUG-04: 405 Method Not Allowed)."""
    uid = _resolve_user_id(request, payload.user_id)
    title = (payload.title or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Tiêu đề bài tập không được để trống.")

    priority = payload.priority if payload.priority in ("High", "Medium", "Low") else "Medium"
    due_date = payload.due_date.strip() if payload.due_date else None

    with get_db_connection() as conn:
        conn.execute(
            """
            INSERT INTO tasks (user_id, title, description, due_date, priority, status, completed_minutes)
            VALUES (?, ?, ?, ?, ?, 'Pending', 0)
            """,
            (uid, title, payload.description or "", due_date, priority),
        )
        conn.commit()
    return {"message": "Đã tạo bài tập mới thành công", "user_id": uid}


@router.put("/tasks/{task_id}")
async def update_task(request: Request, task_id: int, payload: TaskUpdate):
    """Cập nhật thông tin hoặc trạng thái Hoàn thành của bài tập."""
    uid = _resolve_user_id(request)
    with get_db_connection() as conn:
        row = conn.execute(
            "SELECT title, description, due_date, priority, status FROM tasks WHERE task_id = ? AND user_id = ?",
            (task_id, uid),
        ).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

        new_title = payload.title.strip() if payload.title is not None else row[0]
        new_desc = payload.description if payload.description is not None else row[1]
        new_due = payload.due_date if payload.due_date is not None else row[2]
        new_prio = payload.priority if payload.priority is not None else row[3]
        new_status = payload.status if payload.status is not None else row[4]

        conn.execute(
            """
            UPDATE tasks
            SET title = ?, description = ?, due_date = ?, priority = ?, status = ?
            WHERE task_id = ? AND user_id = ?
            """,
            (new_title, new_desc, new_due, new_prio, new_status, task_id, uid),
        )
        conn.commit()
    return {"message": "Đã cập nhật bài tập", "task_id": task_id}


@router.delete("/tasks/{task_id}")
async def delete_task(request: Request, task_id: int):
    """Xóa bài tập khỏi danh sách."""
    uid = _resolve_user_id(request)
    with get_db_connection() as conn:
        conn.execute("DELETE FROM tasks WHERE task_id = ? AND user_id = ?", (task_id, uid))
        conn.commit()
    return {"message": "Đã xóa bài tập", "task_id": task_id}


@router.get("/daily-progress")
async def daily_progress(request: Request, user_id: Optional[int] = None):
    """Trả về số phút đã học hôm nay, mục tiêu ngày và phần trăm hoàn thành."""
    uid = _resolve_user_id(request, user_id)
    today = date.today().isoformat()
    with get_db_connection() as conn:
        studied = conn.execute(STUDIED_TODAY_SQL, (uid, today)).fetchone()[0]
        row = conn.execute(DAILY_GOAL_SQL, (uid,)).fetchone()

    goal = row[0] if row and row[0] else DEFAULT_DAILY_GOAL_MINUTES
    percent = min(100, round(studied / goal * 100)) if goal > 0 else 0
    return {
        "user_id": uid,
        "date": today,
        "studied_minutes": studied,
        "goal_minutes": goal,
        "percent": percent,
    }


@router.put("/daily-goal")
async def update_daily_goal(request: Request, payload: DailyGoalUpdate):
    """Cập nhật mục tiêu thời gian tự học trong ngày (Vá BUG-05: 404 Not Found)."""
    uid = _resolve_user_id(request, payload.user_id)
    if payload.daily_goal_minutes <= 0:
        raise HTTPException(status_code=400, detail="Mục tiêu phải lớn hơn 0 phút.")

    with get_db_connection() as conn:
        conn.execute(
            "UPDATE users SET daily_goal_minutes = ? WHERE user_id = ?",
            (payload.daily_goal_minutes, uid),
        )
        conn.commit()
    return {"message": "Đã cập nhật mục tiêu ngày", "daily_goal_minutes": payload.daily_goal_minutes}


import os

@router.post("/sessions", status_code=201)
async def create_study_session(request: Request, payload: SessionCreate):
    """Lưu lại phiên học Pomodoro, tương thích sạch sẽ cả SQLite local lẫn Neon PostgreSQL."""
    uid = _resolve_user_id(request, payload.user_id)
    now = datetime.now()
    today_str = now.date().isoformat()
    start_time_str = now.strftime("%H:%M")
    end_time_str = now.strftime("%H:%M")

    candidate_data = {
        "user_id": uid,
        "task_id": payload.task_id,
        "duration_minutes": payload.duration_minutes,
        "break_minutes": payload.break_minutes if payload.break_minutes is not None else 5,
        "energy_level": payload.energy_level or 3,
        "start_time": start_time_str,
        "end_time": end_time_str,
        "record_date": today_str,
    }

    try:
        with get_db_connection() as conn:
            if os.getenv("DATABASE_URL"):
                # Chạy trên Neon PostgreSQL: truy vấn information_schema (không dùng PRAGMA gây lỗi transaction)
                cur = conn.execute(
                    "SELECT column_name FROM information_schema.columns WHERE table_name = 'study_sessions'"
                )
                existing_cols = {r[0] for r in cur.fetchall()}
            else:
                # Chạy trên SQLite Local: dùng PRAGMA
                cur = conn.execute("PRAGMA table_info(study_sessions)")
                existing_cols = {r[1] for r in cur.fetchall()}

            insert_cols = [c for c in candidate_data.keys() if c in existing_cols]
            if not insert_cols:
                insert_cols = ["user_id", "task_id", "duration_minutes", "energy_level", "start_time", "record_date"]

            placeholders = ", ".join(["?"] * len(insert_cols))
            cols_sql = ", ".join(insert_cols)
            values = [candidate_data[c] for c in insert_cols]

            conn.execute(
                f"INSERT INTO study_sessions ({cols_sql}) VALUES ({placeholders})",
                values,
            )

            if payload.task_id:
                conn.execute(
                    "UPDATE tasks SET completed_minutes = COALESCE(completed_minutes, 0) + ? WHERE task_id = ? AND user_id = ?",
                    (payload.duration_minutes, payload.task_id, uid),
                )
            conn.commit()
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"DB Error: {exc}") from exc

    return {
        "message": "Đã lưu phiên học thành công",
        "user_id": uid,
        "start_time": start_time_str,
        "duration_minutes": payload.duration_minutes,
    }