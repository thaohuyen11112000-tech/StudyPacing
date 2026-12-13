"""Cầu nối giữa code US08 và kết nối DB của nhóm (config/database.py).

DUY NHẤT file này phụ thuộc vào config/database.py.
"""
from contextlib import contextmanager

from config.database import get_db_connection  # context manager kết nối của nhóm

try:
    from config.database import TASK_STATUSES  # dùng chung với nhóm nếu có
except ImportError:
    TASK_STATUSES = ("Pending", "In Progress", "Completed")

STATUS_TODO = "Pending"
STATUS_IN_PROGRESS = "In Progress"
STATUS_DONE = "Completed"


@contextmanager
def transaction(conn=None):
    """Có conn: dùng chung, người gọi tự quản lý.
    Không có conn: mượn get_db_connection() của nhóm (tự commit khi OK,
    lỗi thì không commit nên mọi thay đổi bị huỷ).
    Nhờ vậy nhiều hàm có thể chạy trong CÙNG 1 transaction (dùng cho AC2)."""
    if conn is not None:
        yield conn
        return
    with get_db_connection() as own:
        yield own