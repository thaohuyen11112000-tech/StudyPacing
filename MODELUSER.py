"""Model User (NGÀY 1)."""
from dataclasses import dataclass
import sqlite3


@dataclass
class User:
    id: int
    username: str
    email: str
    password_hash: str
    created_at: str

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> "User":
        return cls(**{k: row[k] for k in row.keys()})