"""Dịch vụ gợi ý nghỉ và lưu lịch sử điều tiết nhịp học."""

import sqlite3
from typing import Optional

from datetime import datetime
import sqlite3
from typing import Optional

from config.database import get_db_connection
from src.repositories import pacing_repo
from src.services.energy import suggest_break


def get_break_suggestion(energy_level: int, long_due: bool = False):
    """Trả gợi ý nghỉ theo mức năng lượng."""
    return suggest_break(level=energy_level, long_due=long_due)


def save_pacing_log(
    user_id: int,
    session_id: int,
    record_date: str,
    energy_level: int,
    work_minutes: int,
    break_minutes: int,
    conn: Optional[sqlite3.Connection] = None,
) -> int:
    """Lưu lịch sử điều tiết trong cùng transaction khi được truyền conn."""
    return pacing_repo.create_pacing_log(
        user_id=user_id,
        session_id=session_id,
        record_date=record_date,
        energy_level=energy_level,
        work_minutes=work_minutes,
        break_minutes=break_minutes,
        conn=conn,
    )


def log_and_suggest_pacing(
    user_id: int,
    energy_level: int,
    work_minutes: int,
    completed_focus_count: int = 1,
    session_id: Optional[int] = None,
) -> dict:
    """
    1. Tính gợi ý nghỉ dựa trên mức năng lượng (tận dụng energy.py của nhóm).
    2. Lưu lịch sử vào bảng pacing_logs (đủ cột record_date NOT NULL).
    """
    safe_level = max(1, min(5, int(energy_level)))
    long_due = completed_focus_count > 0 and (completed_focus_count % 4 == 0)

    suggestion = suggest_break(level=safe_level, long_due=long_due)
    break_minutes = suggestion.minutes
    target_mode = "long-break" if suggestion.phase.value.lower() == "long" else "short-break"
    today_str = datetime.now().strftime("%Y-%m-%d")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO pacing_logs (
                user_id, session_id, record_date, energy_level, work_minutes, break_minutes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, session_id, today_str, safe_level, int(work_minutes), int(break_minutes)),
        )
        log_id = cursor.lastrowid
        conn.commit()

    return {
        "status": "logged",
        "log_id": log_id,
        "target_mode": target_mode,
        "break_minutes": break_minutes,
        "reason": suggestion.reason,
    }