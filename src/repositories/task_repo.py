"""CRUD bảng tasks - AC1; add_completed_minutes dùng cho AC2."""
import sqlite3
from typing import List, Optional

from src.models.task import Task
from src.repositories.db_helper import TASK_STATUSES, transaction
from src.repositories.errors import NotFoundError, ValidationError

_UPDATABLE = {"title", "description", "due_date", "priority", "status"}


def create_task(user_id: int, title: str, description: Optional[str] = None,
                due_date: Optional[str] = None, priority: Optional[str] = None,
                conn: Optional[sqlite3.Connection] = None) -> Task:
    title = (title or "").strip()
    if not title:
        raise ValidationError("title không được rỗng")
    with transaction(conn) as c:
        if not c.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone():
            raise NotFoundError(f"Không có user_id={user_id}")
        cols, vals = ["user_id", "title", "description", "due_date"], \
                     [user_id, title, description, due_date]
        if priority is not None:  # không truyền -> dùng giá trị mặc định của DB
            cols.append("priority")
            vals.append(priority)
        marks = ", ".join("?" for _ in cols)
        cur = c.execute(f"INSERT INTO tasks ({', '.join(cols)}) VALUES ({marks})", vals)
        return get_task(cur.lastrowid, c)


def get_task(task_id: int, conn: Optional[sqlite3.Connection] = None) -> Task:
    with transaction(conn) as c:
        row = c.execute("SELECT * FROM tasks WHERE task_id = ?", (task_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Không có task_id={task_id}")
        return Task.from_row(row)


def list_tasks(user_id: int, status: Optional[str] = None,
               conn: Optional[sqlite3.Connection] = None) -> List[Task]:
    with transaction(conn) as c:
        if status:
            if status not in TASK_STATUSES:
                raise ValidationError(f"status phải thuộc {TASK_STATUSES}")
            rows = c.execute(
                "SELECT * FROM tasks WHERE user_id = ? AND status = ? ORDER BY task_id",
                (user_id, status)).fetchall()
        else:
            rows = c.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY task_id",
                             (user_id,)).fetchall()
        return [Task.from_row(r) for r in rows]


def update_task(task_id: int, conn: Optional[sqlite3.Connection] = None, **fields) -> Task:
    bad = set(fields) - _UPDATABLE
    if bad or not fields:
        raise ValidationError(f"Trường không hợp lệ: {bad or 'không có trường nào'}")
    if "status" in fields and fields["status"] not in TASK_STATUSES:
        raise ValidationError(f"status phải thuộc {TASK_STATUSES}")
    if "title" in fields:
        fields["title"] = (fields["title"] or "").strip()
        if not fields["title"]:
            raise ValidationError("title không được rỗng")
    with transaction(conn) as c:
        get_task(task_id, c)  # ném NotFoundError nếu không tồn tại
        sets = ", ".join(f"{k} = ?" for k in fields)
        c.execute(f"UPDATE tasks SET {sets} WHERE task_id = ?", (*fields.values(), task_id))
        return get_task(task_id, c)


def delete_task(task_id: int, conn: Optional[sqlite3.Connection] = None) -> None:
    """Xóa task. Các phiên học cũ được giữ lại (task_id đặt về NULL) để không mất thời gian đã học."""
    with transaction(conn) as c:
        get_task(task_id, c)
        c.execute("UPDATE study_sessions SET task_id = NULL WHERE task_id = ?", (task_id,))
        c.execute("DELETE FROM tasks WHERE task_id = ?", (task_id,))


def add_completed_minutes(task_id: int, minutes: int,
                          conn: Optional[sqlite3.Connection] = None) -> Task:
    """Cộng dồn phút học ngay trong SQL (tránh race condition)."""
    if minutes <= 0:
        raise ValidationError("minutes phải > 0")
    with transaction(conn) as c:
        cur = c.execute(
            "UPDATE tasks SET completed_minutes = completed_minutes + ? WHERE task_id = ?",
            (minutes, task_id),
        )
        if cur.rowcount == 0:
            raise NotFoundError(f"Không có task_id={task_id}")
        return get_task(task_id, c)