"""CRUD bảng users - AC1."""
import sqlite3
from typing import List, Optional

from src.models.user import User
from src.repositories.db_helper import transaction
from src.repositories.errors import DuplicateError, NotFoundError, ValidationError

_UPDATABLE = {"username", "email", "daily_goal_minutes"}


def _clean_email(email: Optional[str]) -> Optional[str]:
    return (email or "").strip() or None


def create_user(username: str, email: Optional[str] = None,
                daily_goal_minutes: Optional[int] = None,
                conn: Optional[sqlite3.Connection] = None) -> User:
    username = (username or "").strip()
    if not username:
        raise ValidationError("username không được rỗng")
    if daily_goal_minutes is not None and daily_goal_minutes <= 0:
        raise ValidationError("daily_goal_minutes phải > 0")
    with transaction(conn) as c:
        if c.execute("SELECT 1 FROM users WHERE username = ?", (username,)).fetchone():
            raise DuplicateError("username đã tồn tại")
        cols, vals = ["username", "email"], [username, _clean_email(email)]
        if daily_goal_minutes is not None:  # không truyền -> dùng giá trị mặc định của DB
            cols.append("daily_goal_minutes")
            vals.append(daily_goal_minutes)
        marks = ", ".join("?" for _ in cols)
        try:
            cur = c.execute(f"INSERT INTO users ({', '.join(cols)}) VALUES ({marks})", vals)
        except sqlite3.IntegrityError as e:
            raise DuplicateError("username đã tồn tại") from e
        return get_user(cur.lastrowid, c)


def get_user(user_id: int, conn: Optional[sqlite3.Connection] = None) -> User:
    with transaction(conn) as c:
        row = c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,)).fetchone()
        if row is None:
            raise NotFoundError(f"Không có user_id={user_id}")
        return User.from_row(row)


def get_user_by_username(username: str,
                         conn: Optional[sqlite3.Connection] = None) -> Optional[User]:
    with transaction(conn) as c:
        row = c.execute("SELECT * FROM users WHERE username = ?", (username,)).fetchone()
        return User.from_row(row) if row else None


def list_users(conn: Optional[sqlite3.Connection] = None) -> List[User]:
    with transaction(conn) as c:
        rows = c.execute("SELECT * FROM users ORDER BY user_id").fetchall()
        return [User.from_row(r) for r in rows]


def update_user(user_id: int, conn: Optional[sqlite3.Connection] = None, **fields) -> User:
    """Cập nhật username / email / daily_goal_minutes."""
    bad = set(fields) - _UPDATABLE
    if bad or not fields:
        raise ValidationError(f"Trường không hợp lệ: {bad or 'không có trường nào'}")
    if "username" in fields:
        fields["username"] = (fields["username"] or "").strip()
        if not fields["username"]:
            raise ValidationError("username không được rỗng")
    if "email" in fields:
        fields["email"] = _clean_email(fields["email"])
    if "daily_goal_minutes" in fields and (fields["daily_goal_minutes"] or 0) <= 0:
        raise ValidationError("daily_goal_minutes phải > 0")
    with transaction(conn) as c:
        get_user(user_id, c)  # ném NotFoundError nếu không tồn tại
        if "username" in fields and c.execute(
                "SELECT 1 FROM users WHERE username = ? AND user_id <> ?",
                (fields["username"], user_id)).fetchone():
            raise DuplicateError("username đã tồn tại")
        sets = ", ".join(f"{k} = ?" for k in fields)
        c.execute(f"UPDATE users SET {sets} WHERE user_id = ?", (*fields.values(), user_id))
        return get_user(user_id, c)


def delete_user(user_id: int, conn: Optional[sqlite3.Connection] = None) -> None:
    """Xóa user và toàn bộ study_sessions, tasks của user đó (theo đúng thứ tự, 1 transaction)."""
    with transaction(conn) as c:
        get_user(user_id, c)
        c.execute("DELETE FROM study_sessions WHERE user_id = ?", (user_id,))
        c.execute("DELETE FROM tasks WHERE user_id = ?", (user_id,))
        c.execute("DELETE FROM users WHERE user_id = ?", (user_id,))