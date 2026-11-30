"""Kết nối SQLite + context manager transaction (NGÀY 1)."""
import sqlite3
from contextlib import contextmanager
from typing import Iterator, Optional

import config


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(config.DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")  # bắt buộc để FOREIGN KEY hoạt động
    return conn


@contextmanager
def transaction(conn: Optional[sqlite3.Connection] = None) -> Iterator[sqlite3.Connection]:
    """Nếu truyền conn: dùng chung (người gọi tự commit).
    Nếu không: tự mở, commit khi thành công, rollback khi lỗi.
    Nhờ vậy nhiều hàm repo có thể chạy trong CÙNG 1 transaction (dùng cho AC2)."""
    if conn is not None:
        yield conn
        return
    own = get_connection()
    try:
        yield own
        own.commit()
    except Exception:
        own.rollback()
        raise
    finally:
        own.close()