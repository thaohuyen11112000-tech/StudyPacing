import os
import re
import sqlite3
from contextlib import contextmanager

try:
    import psycopg2
    import psycopg2.extras
except ImportError:
    psycopg2 = None

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "studypacing.db")


def is_postgres() -> bool:
    return bool(os.getenv("DATABASE_URL"))


def _adapt_sql_for_pg(query: str) -> str:
    """Chuyển tham số '?' của SQLite sang '%s' của PostgreSQL và bổ sung RETURNING ID khi INSERT."""
    adapted = query.replace("?", "%s")
    stripped = adapted.strip().rstrip(";")
    if re.match(r"^INSERT\s+INTO\s+", stripped, flags=re.IGNORECASE) and "RETURNING" not in stripped.upper():
        m = re.match(r"^INSERT\s+INTO\s+([a-zA-Z0-9_]+)", stripped, flags=re.IGNORECASE)
        table_name = m.group(1).lower() if m else ""
        pk_map = {
            "users": "user_id",
            "tasks": "task_id",
            "study_sessions": "session_id",
            "pacing_logs": "log_id",
            "daily_analytics": "analytic_id",
        }
        pk_col = pk_map.get(table_name)
        if pk_col:
            adapted = f"{stripped} RETURNING {pk_col}"
    return adapted


class PgCursorWrapper:
    """Bọc con trỏ PostgreSQL để có thuộc tính .lastrowid y hệt SQLite."""
    def __init__(self, real_cursor):
        self._cur = real_cursor
        self.lastrowid = None

    @property
    def description(self):
        return self._cur.description

    @property
    def rowcount(self):
        return self._cur.rowcount

    def execute(self, query: str, params: tuple = ()):
        pg_sql = _adapt_sql_for_pg(query)
        self._cur.execute(pg_sql, params or ())
        if "RETURNING " in pg_sql.upper() and self._cur.description:
            row = self._cur.fetchone()
            if row:
                self.lastrowid = row[0] if not isinstance(row, dict) else next(iter(row.values()))
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    def close(self):
        self._cur.close()


class PgConnectionWrapper:
    """Bọc kết nối PostgreSQL để hỗ trợ conn.execute(...) trực tiếp như sqlite3.Connection."""
    def __init__(self, real_conn):
        self._conn = real_conn

    def cursor(self):
        return PgCursorWrapper(self._conn.cursor(cursor_factory=psycopg2.extras.DictCursor))

    def execute(self, query: str, params: tuple = ()):
        cur = self.cursor()
        cur.execute(query, params)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


@contextmanager
def get_db_connection():
    """
    Quản lý vòng đời kết nối CSDL an toàn:
    - Tự động dùng PostgreSQL (Neon) nếu có biến môi trường DATABASE_URL.
    - Ngược lại dùng SQLite local (studypacing.db).
    """
    db_url = os.getenv("DATABASE_URL")
    conn = None
    try:
        if db_url:
            if psycopg2 is None:
                raise RuntimeError("Thiếu thư viện psycopg2-binary để kết nối PostgreSQL.")
            raw_conn = psycopg2.connect(db_url)
            conn = PgConnectionWrapper(raw_conn)
        else:
            conn = sqlite3.connect(DB_PATH)
            conn.row_factory = sqlite3.Row
            conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except Exception as e:
        if conn:
            conn.rollback()
        print(f"[Database Error]: {e}")
        raise e
    finally:
        if conn:
            conn.close()


def execute_query(query: str, params: tuple = (), fetch_one: bool = False, fetch_all: bool = False):
    """
    Thực thi truy vấn SQL an toàn bằng Parameterized Queries ('?').
    Hoạt động đồng nhất trên cả SQLite và PostgreSQL.
    """
    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(query, params)
        if fetch_one:
            row = cursor.fetchone()
            return dict(row) if row else None
        if fetch_all:
            rows = cursor.fetchall()
            return [dict(row) for row in rows]
        return cursor.lastrowid


def check_db_health() -> bool:
    """Kiểm tra trạng thái kết nối tới CSDL."""
    try:
        res = execute_query("SELECT 1 AS status", fetch_one=True)
        return res is not None and res["status"] == 1
    except Exception:
        return False