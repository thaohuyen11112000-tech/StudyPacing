"""Model User - khớp bảng users trong sql/schema.sql."""
from dataclasses import dataclass, fields
import sqlite3
from typing import Optional


@dataclass
class User:
    user_id: int
    username: str
    email: Optional[str]
    daily_goal_minutes: int
    created_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "User":
        return cls(**{f.name: row[f.name] for f in fields(cls)})