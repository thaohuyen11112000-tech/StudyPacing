"""Truy vấn bảng study_sessions - AC2."""
import sqlite3
from typing import List, Optional

from src.models.study_session import StudySession
from src.repositories.db_helper import transaction
from src.repositories.errors import NotFoundError, ValidationError


def create_session(user_id: int, task_id: Optional[int], record_date: str,
                   start_time: Optional[str], duration_minutes: int,
                   conn: Optional[sqlite3.Connection] = None) -> StudySession:
    if duration_minutes <= 0:
        raise ValidationError("duration_minutes phải > 0")
    if not record_date:
        raise ValidationError("record_date không được rỗng")
    with transaction(conn) as c:
        if not c.execute("SELECT 1 FROM users WHERE user_id = ?", (user_id,)).fetchone():
            raise NotFoundError(f"Không có user_id={user_id}")
        if task_id is not None and not c.execute(
                "SELECT 1 FROM tasks WHERE task_id = ?", (task_id,)).fetchone():
            raise NotFoundError(f"Không có task_id={task_id}")
        cur = c.execute(
            "INSERT INTO study_sessions "
            "(user_id, task_id, record_date, start_time, duration_minutes) "
            "VALUES (?, ?, ?, ?, ?)",
            (user_id, task_id, record_date, start_time, duration_minutes),
        )
        row = c.execute("SELECT * FROM study_sessions WHERE session_id = ?",
                        (cur.lastrowid,)).fetchone()
        return StudySession.from_row(row)


def list_sessions_by_user(user_id: int,
                          conn: Optional[sqlite3.Connection] = None) -> List[StudySession]:
    with transaction(conn) as c:
        rows = c.execute(
            "SELECT * FROM study_sessions WHERE user_id = ? ORDER BY session_id DESC",
            (user_id,)).fetchall()
        return [StudySession.from_row(r) for r in rows]


def list_sessions_by_task(task_id: int,
                          conn: Optional[sqlite3.Connection] = None) -> List[StudySession]:
    with transaction(conn) as c:
        rows = c.execute(
            "SELECT * FROM study_sessions WHERE task_id = ? ORDER BY session_id DESC",
            (task_id,)).fetchall()
        return [StudySession.from_row(r) for r in rows]


def list_sessions_by_date(user_id: int, record_date: str,
                          conn: Optional[sqlite3.Connection] = None) -> List[StudySession]:
    with transaction(conn) as c:
        rows = c.execute(
            "SELECT * FROM study_sessions WHERE user_id = ? AND record_date = ? "
            "ORDER BY session_id", (user_id, record_date)).fetchall()
        return [StudySession.from_row(r) for r in rows]


def total_minutes_by_user(user_id: int,
                          conn: Optional[sqlite3.Connection] = None) -> int:
    with transaction(conn) as c:
        row = c.execute(
            "SELECT COALESCE(SUM(duration_minutes), 0) AS total "
            "FROM study_sessions WHERE user_id = ?", (user_id,)).fetchone()
        return int(row["total"])