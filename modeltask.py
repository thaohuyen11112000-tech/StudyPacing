"""Model Task (NGÀY 1)."""
from dataclasses import dataclass
import sqlite3


@dataclass
class Task:
    id: int
    user_id: int
    title: str
    description: str
    estimated_minutes: int
    completed_minutes: int
    status: str
    created_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Task":
        return cls(**{k: row[k] for k in row.keys()})