"""Repository độc lập cho bảng pacing_logs."""

import sqlite3
from typing import Optional

from src.repositories.db_helper import transaction
from src.repositories.errors import ValidationError


def create_pacing_log(
    user_id: int,
    session_id: int,
    record_date: str,
    energy_level: int,
    work_minutes: int,
    break_minutes: int,
    conn: Optional[sqlite3.Connection] = None,
) -> int:
    """Lưu một bản ghi điều tiết nhịp học và trả về log_id."""
    if user_id <= 0:
        raise ValidationError("user_id phải lớn hơn 0")
    if session_id <= 0:
        raise ValidationError("session_id phải lớn hơn 0")
    if not record_date:
        raise ValidationError("record_date không được rỗng")
    if not 1 <= energy_level <= 5:
        raise ValidationError("energy_level phải từ 1 đến 5")
    if work_minutes <= 0:
        raise ValidationError("work_minutes phải lớn hơn 0")
    if break_minutes < 0:
        raise ValidationError("break_minutes không được âm")

    with transaction(conn) as c:
        cur = c.execute(
            """
            INSERT INTO pacing_logs (
                user_id,
                session_id,
                record_date,
                energy_level,
                work_minutes,
                break_minutes
            ) VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                user_id,
                session_id,
                record_date,
                energy_level,
                work_minutes,
                break_minutes,
            ),
        )
        return int(cur.lastrowid)
