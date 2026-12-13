"""Dịch vụ gợi ý nghỉ và lưu lịch sử điều tiết nhịp học."""

import sqlite3
from typing import Optional

from src.repositories import pacing_repo
from src.services.energy import suggest_break


def get_break_suggestion(energy_level: int, long_due: bool):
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
