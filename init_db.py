"""Tạo bảng từ schema.sql (NGÀY 1). Chạy: python -m db.init_db"""
from pathlib import Path

from db.connection import get_connection

SCHEMA_PATH = Path(__file__).with_name("schema.sql")


def init_db() -> None:
    conn = get_connection()
    try:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    print("Đã khởi tạo CSDL.")