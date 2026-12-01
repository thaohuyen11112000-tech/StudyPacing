"""Model StudySession - khớp bảng study_sessions trong sql/schema.sql."""
from dataclasses import dataclass, fields
import sqlite3
from typing import Optional


@dataclass
class StudySession:
    session_id: int
    user_id: int
    task_id: Optional[int]
    record_date: str
    start_time: Optional[str]
    duration_minutes: int

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "StudySession":
        return cls(**{f.name: row[f.name] for f in fields(cls)})