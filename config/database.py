import sqlite3
import os
from contextlib import contextmanager

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "studypacing.db")


@contextmanager
def get_db_connection():
    """
    Quản lý vòng đời kết nối CSDL an toàn:
    - Tự động bật khóa ngoại (PRAGMA foreign_keys = ON).
    - Tự động commit khi thành công, rollback khi lỗi và luôn đóng kết nối.
    """
    conn = None
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        yield conn
        conn.commit()
    except sqlite3.Error as e:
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
    - fetch_one=True: Trả về 1 dòng dạng dict.
    - fetch_all=True: Trả về danh sách các dict.
    - Mặc định: Trả về ID của dòng vừa thêm/sửa.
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
    """Kiểm tra trạng thái kết nối tới SQLite."""
    try:
        res = execute_query("SELECT 1 AS status", fetch_one=True)
        return res is not None and res["status"] == 1
    except Exception:
        return False