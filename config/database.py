import sqlite3
import os

# Đường dẫn tự động trỏ tới file studypacing.db nằm ở thư mục gốc
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "studypacing.db")


def get_raw_connection():
    """Tạo kết nối trực tiếp tới file SQLite."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn