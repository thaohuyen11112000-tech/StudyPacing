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