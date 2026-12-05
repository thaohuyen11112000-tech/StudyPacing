"""Model Task - khớp bảng tasks trong sql/schema.sql."""
from dataclasses import dataclass, fields
import sqlite3
from typing import Optional


@dataclass
class Task:
    task_id: int
    user_id: int
    title: str
    description: Optional[str]
    due_date: Optional[str]
    priority: str
    status: str
    completed_minutes: int

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "Task":
        return cls(**{f.name: row[f.name] for f in fields(cls)})