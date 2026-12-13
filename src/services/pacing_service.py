from datetime import datetime
from typing import Optional
from config.database import get_db_connection

# Import hàm suggest_break có sẵn của nhóm (chỉnh lại đường dẫn import nếu energy.py nằm ở thư mục khác)
try:
    from src.services.energy import suggest_break
except ImportError:
    from energy import suggest_break


def log_and_suggest_pacing(
    user_id: int,
    energy_level: int,
    work_minutes: int,
    completed_focus_count: int = 1,
    session_id: Optional[int] = None,
) -> dict:
    """
    1. Tính gợi ý nghỉ dựa trên mức năng lượng (tận dụng energy.py của nhóm).
    2. Lưu lịch sử vào bảng pacing_logs (đủ cột record_date NOT NULL).
    """
    safe_level = max(1, min(5, int(energy_level)))
    # Đủ 4 phiên học liên tiếp thì kích hoạt nghỉ dài (long_due = True)
    long_due = completed_focus_count > 0 and (completed_focus_count % 4 == 0)

    suggestion = suggest_break(level=safe_level, long_due=long_due)
    break_minutes = suggestion.minutes
    target_mode = "long-break" if suggestion.phase.value.lower() == "long" else "short-break"
    today_str = datetime.now().strftime("%Y-%m-%d")

    with get_db_connection() as conn:
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO pacing_logs (
                user_id, session_id, record_date, energy_level, work_minutes, break_minutes
            )
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user_id, session_id, today_str, safe_level, int(work_minutes), int(break_minutes)),
        )
        log_id = cursor.lastrowid
        conn.commit()

    return {
        "status": "logged",
        "log_id": log_id,
        "target_mode": target_mode,       # "short-break" hoặc "long-break"
        "break_minutes": break_minutes,   # 3, 4, 5, 15, 20, 25, 30 phút tùy mức năng lượng
        "reason": suggestion.reason,
    }