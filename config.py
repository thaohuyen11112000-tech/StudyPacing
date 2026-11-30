"""Cấu hình chung của ứng dụng (NGÀY 1)."""
import os

# Đường dẫn file SQLite. Có thể đổi bằng biến môi trường POMODORO_DB.
DB_PATH = os.environ.get("POMODORO_DB", "pomodoro.db")

# Thời lượng mặc định của 1 phiên Pomodoro (phút).
DEFAULT_POMODORO_MINUTES = 25

# Các trạng thái hợp lệ của Task.
TASK_STATUSES = ("todo", "in_progress", "done")