"""
task_routes.py - Đầy đủ API cho Không gian học Pomodoro & Quản lý Task:
  GET    /api/tasks              : Lấy danh sách bài tập (hỗ trợ lọc status, priority, search)
  POST   /api/tasks              : Thêm bài tập mới
  PUT    /api/tasks/{task_id}    : Cập nhật / Đánh dấu hoàn thành bài tập
  DELETE /api/tasks/{task_id}    : Xóa bài tập
  GET    /api/daily-progress     : Lấy tiến độ tự học hôm nay & Study Streak
  PUT    /api/daily-goal         : Cập nhật mục tiêu ngày
  POST   /api/sessions           : Lưu phiên học Pomodoro
"""
from datetime import date, datetime, timedelta
import os
from typing import Literal, Optional
import unicodedata

from fastapi import APIRouter, HTTPException, Query, Request
from pydantic import BaseModel, Field

from config.database import get_db_connection, is_postgres
from src.repositories import pacing_repo

router = APIRouter(prefix="/api", tags=["tasks"])

TaskStatus = Literal["Pending", "In Progress", "Completed", "Todo", "Doing", "Done"]
TaskPriority = Literal["High", "Medium", "Low"]

DEFAULT_DAILY_GOAL_MINUTES = 180

TASK_ORDER_BY = """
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

_STATUS_TO_LEGACY = {
    "Pending": "Todo",
    "In Progress": "Doing",
    "Completed": "Done",
}

_STATUS_TO_MODERN = {
    "Todo": "Pending",
    "Doing": "In Progress",
    "Done": "Completed",
}


def fold_text(text) -> str:
    """Bỏ dấu tiếng Việt và đưa về chữ thường để tìm kiếm không phân biệt dấu."""
    if text is None:
        return ""
    cleaned = str(text).replace("đ", "d").replace("Đ", "D")
    normalized = unicodedata.normalize("NFD", cleaned)
    return "".join(ch for ch in normalized if unicodedata.category(ch) != "Mn").lower()


def _resolve_user_id(request: Request) -> int:
    """Bắt buộc lấy user_id từ phiên đăng nhập thực tế, chặn truy cập trái phép."""
    session_uid = request.session.get("user_id") if hasattr(request, "session") else None
    if not session_uid:
        raise HTTPException(status_code=401, detail="Bạn chưa đăng nhập hoặc phiên đã hết hạn.")
    return int(session_uid)


def _get_tasks_pk_col(conn) -> str:
    """Nhận diện tên cột khóa chính thực tế của bảng tasks ('task_id' hoặc 'id')."""
    try:
        if is_postgres():
            rows = conn.execute(
                "SELECT column_name FROM information_schema.columns WHERE table_name = 'tasks'"
            ).fetchall()
            cols = {r[0] if not hasattr(r, "keys") else r["column_name"] for r in rows}
        else:
            rows = conn.execute("PRAGMA table_info(tasks)").fetchall()
            cols = {r[1] if not hasattr(r, "keys") else r["name"] for r in rows}
        if "task_id" in cols:
            return "task_id"
        if "id" in cols:
            return "id"
    except Exception:
        if is_postgres():
            try:
                conn.rollback()
            except Exception:
                pass
    return "task_id"


def _calculate_study_streak(conn, uid: int) -> dict:
    """Tính chuỗi ngày học liên tiếp (current_streak, longest_streak) và huy hiệu động lực."""
    rows = conn.execute(
        "SELECT DISTINCT record_date FROM study_sessions WHERE user_id = ? ORDER BY record_date DESC",
        (uid,),
    ).fetchall()

    study_dates = set()
    for r in rows:
        val = r[0] if not hasattr(r, "keys") else r["record_date"]
        if not val:
            continue
        if isinstance(val, date) and not isinstance(val, datetime):
            study_dates.add(val)
        else:
            try:
                study_dates.add(date.fromisoformat(str(val)[:10]))
            except ValueError:
                continue

    if not study_dates:
        return {
            "current_streak": 0,
            "longest_streak": 0,
            "studied_today": False,
            "badge_icon": "🌱",
            "badge_title": "Khởi động hành trình",
        }

    today = date.today()
    studied_today = today in study_dates

    cursor_day = today if studied_today else (today - timedelta(days=1))
    current_streak = 0
    while cursor_day in study_dates:
        current_streak += 1
        cursor_day -= timedelta(days=1)

    sorted_days = sorted(study_dates)
    longest_streak = 1
    temp_streak = 1
    for i in range(1, len(sorted_days)):
        if (sorted_days[i] - sorted_days[i - 1]).days == 1:
            temp_streak += 1
            if temp_streak > longest_streak:
                longest_streak = temp_streak
        else:
            temp_streak = 1

    if current_streak >= 30:
        badge_icon, badge_title = "👑", "Huyền thoại StudyPacing"
    elif current_streak >= 14:
        badge_icon, badge_title = "🏆", "Bậc thầy kỷ luật"
    elif current_streak >= 7:
        badge_icon, badge_title = "⚡", "Chiến binh 1 tuần"
    elif current_streak >= 3:
        badge_icon, badge_title = "🔥", "Giữ nhịp ổn định"
    elif current_streak >= 1:
        badge_icon, badge_title = "✨", "Người mới kiên trì"
    else:
        badge_icon, badge_title = "🌱", "Khởi động hành trình"

    return {
        "current_streak": current_streak,
        "longest_streak": max(longest_streak, current_streak),
        "studied_today": studied_today,
        "badge_icon": badge_icon,
        "badge_title": badge_title,
    }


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
    daily_goal_minutes: int = Field(..., gt=0, le=1440)


class SessionCreate(BaseModel):
    user_id: Optional[int] = None
    task_id: Optional[int] = None
    duration_minutes: int = Field(..., gt=0, le=600)
    energy_level: Optional[int] = Field(default=3, ge=1, le=5)
    break_minutes: Optional[int] = Field(default=5, ge=0, le=120)
    session_type: Optional[str] = "focus"


@router.get("/tasks")
async def list_tasks(
    request: Request,
    status: Optional[TaskStatus] = None,
    priority: Optional[TaskPriority] = None,
    search: Optional[str] = Query(default=None, max_length=100),
):
    """Trả về danh sách Task của người học hiện tại; lọc theo trạng thái, ưu tiên, tên."""
    uid = _resolve_user_id(request)
    conditions = ["user_id = ?"]
    params = [uid]

    if status is not None:
        conditions.append("status = ?")
        params.append(status)
    if priority is not None:
        conditions.append("priority = ?")
        params.append(priority)

    try:
        with get_db_connection() as conn:
            pk_col = _get_tasks_pk_col(conn)
            sql = (
                f"SELECT {pk_col} AS task_id, user_id, title, description, due_date, "
                f"priority, status, COALESCE(completed_minutes, 0) AS completed_minutes "
                f"FROM tasks WHERE {' AND '.join(conditions)} {TASK_ORDER_BY}"
            )
            cursor = conn.execute(sql, params)
            columns = [col[0] for col in cursor.description]
            tasks = [dict(zip(columns, row)) for row in cursor.fetchall()]
            total = conn.execute(
                "SELECT COUNT(*) FROM tasks WHERE user_id = ?", (uid,)
            ).fetchone()[0]
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi lấy danh sách bài tập: {exc}") from exc

    search_term = fold_text(search).strip() if search else ""
    if search_term:
        tasks = [t for t in tasks if search_term in fold_text(t.get("title"))]

    return {
        "user_id": uid,
        "total": total,
        "matched": len(tasks),
        "tasks": tasks,
    }


@router.post("/tasks", status_code=201)
async def create_task(request: Request, payload: TaskCreate):
    """Tạo bài tập mới."""
    uid = _resolve_user_id(request)
    title = (payload.title or "").strip()
    if not title:
        raise HTTPException(status_code=400, detail="Tiêu đề bài tập không được để trống.")

    priority = payload.priority if payload.priority in ("High", "Medium", "Low") else "Medium"
    raw_due = (payload.due_date or "").strip()
    due_date = raw_due or None

    sql = """
        INSERT INTO tasks (user_id, title, description, due_date, priority, status, completed_minutes)
        VALUES (?, ?, ?, ?, ?, ?, 0)
    """
    try:
        with get_db_connection() as conn:
            try:
                conn.execute(sql, (uid, title, payload.description or "", due_date, priority, "Pending"))
            except Exception as inner_exc:
                if is_postgres():
                    conn.rollback()
                error_text = str(inner_exc).lower()
                if "check constraint" in error_text or "status" in error_text:
                    conn.execute(sql, (uid, title, payload.description or "", due_date, priority, "Todo"))
                else:
                    raise
            conn.commit()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi lưu bài tập: {exc}") from exc
    return {"message": "Đã tạo bài tập mới thành công", "user_id": uid}


@router.put("/tasks/{task_id}")
async def update_task(request: Request, task_id: int, payload: TaskUpdate):
    """Cập nhật thông tin hoặc trạng thái Hoàn thành của bài tập."""
    uid = _resolve_user_id(request)
    allowed_statuses = ("Pending", "In Progress", "Completed", "Todo", "Doing", "Done")
    try:
        with get_db_connection() as conn:
            pk_col = _get_tasks_pk_col(conn)
            row = conn.execute(
                f"SELECT title, description, due_date, priority, status FROM tasks WHERE {pk_col} = ? AND user_id = ?",
                (task_id, uid),
            ).fetchone()
            if not row:
                raise HTTPException(status_code=404, detail="Không tìm thấy bài tập.")

            new_title = payload.title.strip() if payload.title is not None else row[0]
            if not new_title:
                raise HTTPException(status_code=400, detail="Tiêu đề bài tập không được để trống.")
            new_desc = payload.description if payload.description is not None else row[1]
            if payload.due_date is not None:
                new_due = payload.due_date.strip() or None
            else:
                new_due = row[2]
            new_prio = payload.priority if payload.priority in ("High", "Medium", "Low") else row[3]
            new_status = payload.status if payload.status in allowed_statuses else row[4]

            update_sql = f"""
                UPDATE tasks
                SET title = ?, description = ?, due_date = ?, priority = ?, status = ?
                WHERE {pk_col} = ? AND user_id = ?
            """
            try:
                conn.execute(update_sql, (new_title, new_desc, new_due, new_prio, new_status, task_id, uid))
            except Exception as inner_exc:
                if is_postgres():
                    conn.rollback()
                error_text = str(inner_exc).lower()
                if "check constraint" not in error_text and "status" not in error_text:
                    raise
                mapped_statuses = [
                    _STATUS_TO_LEGACY.get(new_status),
                    _STATUS_TO_MODERN.get(new_status),
                ]
                fallback_status = next(
                    (status for status in mapped_statuses if status and status != new_status),
                    None,
                )
                if fallback_status is None:
                    raise
                conn.execute(
                    update_sql,
                    (new_title, new_desc, new_due, new_prio, fallback_status, task_id, uid),
                )
            conn.commit()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi cập nhật bài tập: {exc}") from exc
    return {"message": "Đã cập nhật bài tập", "task_id": task_id}


@router.delete("/tasks/{task_id}")
async def delete_task(request: Request, task_id: int):
    """Xóa bài tập khỏi danh sách."""
    uid = _resolve_user_id(request)
    try:
        with get_db_connection() as conn:
            pk_col = _get_tasks_pk_col(conn)
            conn.execute(f"DELETE FROM tasks WHERE {pk_col} = ? AND user_id = ?", (task_id, uid))
            conn.commit()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Lỗi xóa bài tập: {exc}") from exc
    return {"message": "Đã xóa bài tập", "task_id": task_id}


@router.get("/daily-progress")
async def daily_progress(request: Request):
    """Trả về số phút đã học hôm nay, mục tiêu ngày, phần trăm hoàn thành và Study Streak."""
    uid = _resolve_user_id(request)
    today = date.today().isoformat()
    with get_db_connection() as conn:
        studied = conn.execute(STUDIED_TODAY_SQL, (uid, today)).fetchone()[0]
        row = conn.execute(DAILY_GOAL_SQL, (uid,)).fetchone()
        streak_info = _calculate_study_streak(conn, uid)

    goal = row[0] if row and row[0] else DEFAULT_DAILY_GOAL_MINUTES
    percent = min(100, round(studied / goal * 100)) if goal > 0 else 0
    return {
        "user_id": uid,
        "date": today,
        "studied_minutes": studied,
        "goal_minutes": goal,
        "percent": percent,
        **streak_info,
    }


@router.put("/daily-goal")
async def update_daily_goal(request: Request, payload: DailyGoalUpdate):
    """Cập nhật mục tiêu thời gian tự học trong ngày."""
    uid = _resolve_user_id(request)
    if payload.daily_goal_minutes <= 0:
        raise HTTPException(status_code=400, detail="Mục tiêu phải lớn hơn 0 phút.")

    with get_db_connection() as conn:
        conn.execute(
            "UPDATE users SET daily_goal_minutes = ? WHERE user_id = ?",
            (payload.daily_goal_minutes, uid),
        )
        conn.commit()
    return {"message": "Đã cập nhật mục tiêu ngày", "daily_goal_minutes": payload.daily_goal_minutes}


@router.post("/sessions", status_code=201)
async def create_study_session(request: Request, payload: SessionCreate):
    """Lưu lại phiên học Pomodoro, tương thích cả SQLite local lẫn Neon PostgreSQL."""
    uid = _resolve_user_id(request)
    now = datetime.now()
    today_str = now.date().isoformat()
    start_time_str = now.strftime("%H:%M")
    end_time_str = now.strftime("%H:%M")

    try:
        with get_db_connection() as conn:
            pk_col = _get_tasks_pk_col(conn)
            valid_task_id = None
            if payload.task_id:
                task_owner = conn.execute(
                    f"SELECT {pk_col} FROM tasks WHERE {pk_col} = ? AND user_id = ?",
                    (payload.task_id, uid),
                ).fetchone()
                if not task_owner:
                    raise HTTPException(status_code=404, detail="Bài tập gắn với phiên học không hợp lệ.")
                valid_task_id = payload.task_id

            candidate_data = {
                "user_id": uid,
                "task_id": valid_task_id,
                "duration_minutes": payload.duration_minutes,
                "break_minutes": payload.break_minutes if payload.break_minutes is not None else 5,
                "energy_level": payload.energy_level or 3,
                "start_time": start_time_str,
                "end_time": end_time_str,
                "record_date": today_str,
            }

            if os.getenv("DATABASE_URL"):
                cur = conn.execute(
                    "SELECT column_name FROM information_schema.columns WHERE table_name = 'study_sessions'"
                )
                existing_cols = {r[0] for r in cur.fetchall()}
            else:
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

            if valid_task_id:
                session_update_sql = (
                    f"UPDATE tasks SET completed_minutes = COALESCE(completed_minutes, 0) + ?, "
                    f"status = ? WHERE {pk_col} = ? AND user_id = ?"
                )
                try:
                    conn.execute(
                        session_update_sql,
                        (payload.duration_minutes, "In Progress", valid_task_id, uid),
                    )
                except Exception as inner_exc:
                    if is_postgres():
                        conn.rollback()
                    error_text = str(inner_exc).lower()
                    if "check constraint" not in error_text and "status" not in error_text:
                        raise
                    conn.execute(
                        session_update_sql,
                        (payload.duration_minutes, "Doing", valid_task_id, uid),
                    )

            session_cur = conn.execute(
                "SELECT session_id FROM study_sessions WHERE user_id = ? AND record_date = ? AND duration_minutes = ?"
                " ORDER BY session_id DESC",
                (uid, today_str, payload.duration_minutes),
            )
            session_row = session_cur.fetchone()
            if session_row:
                session_id = session_row[0] if not hasattr(session_row, "keys") else session_row["session_id"]
                pacing_repo.create_pacing_log(
                    user_id=uid,
                    session_id=int(session_id),
                    record_date=today_str,
                    energy_level=payload.energy_level or 3,
                    work_minutes=payload.duration_minutes,
                    break_minutes=payload.break_minutes if payload.break_minutes is not None else 5,
                    conn=conn,
                )
            conn.commit()
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"DB Error: {exc}") from exc

    return {
        "message": "Đã lưu phiên học thành công",
        "user_id": uid,
        "start_time": start_time_str,
        "duration_minutes": payload.duration_minutes,
    }