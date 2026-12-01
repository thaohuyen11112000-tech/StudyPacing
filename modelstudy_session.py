"""Model StudySession (NGÀY 1)."""
from dataclasses import dataclass
import sqlite3


@dataclass
class StudySession:
    id: int
    user_id: int
    task_id: int
    start_time: str
    end_time: str
    duration_minutes: int
    created_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "StudySession":
        return cls(**{k: row[k] for k in row.keys()})