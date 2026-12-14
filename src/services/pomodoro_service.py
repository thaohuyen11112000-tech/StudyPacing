"""Tự động ghi phiên học khi hết Pomodoro - AC2.

Bộ đếm giờ (của người khác) chỉ cần gọi khi đếm xong:
    complete_pomodoro(user_id, task_id, duration_minutes)

Hàm chạy trong 1 TRANSACTION DUY NHẤT:
  1) INSERT vào study_sessions
  2) Nếu có task_id: cộng dồn completed_minutes cho Task
Lỗi ở bước nào thì rollback cả hai.
"""
from datetime import datetime, timedelta
from typing import Optional

from src.models.study_session import StudySession
<<<<<<< HEAD
from src.repositories import session_repo, task_repo
from src.repositories import pacing_repo
=======
from src.repositories import pacing_repo, session_repo, task_repo
>>>>>>> ef7c431fd5df0aa33ec626bc4989c70e524747f8
from src.repositories.db_helper import STATUS_IN_PROGRESS, STATUS_TODO, transaction
from src.repositories.errors import ValidationError


def complete_pomodoro(user_id: int, task_id: Optional[int], duration_minutes: int,
                      start_time: Optional[datetime] = None,
                      energy_level: Optional[int] = None,
                      break_minutes: int = 5) -> StudySession:
    """task_id = None: học tự do, chỉ ghi phiên, không cộng phút cho task nào."""
    if duration_minutes <= 0:
        raise ValidationError("duration_minutes phải > 0")
    if energy_level is not None and not 1 <= energy_level <= 5:
        raise ValidationError("energy_level phải từ 1 đến 5")
    if break_minutes < 0:
        raise ValidationError("break_minutes không được âm")
    start_time = start_time or datetime.now() - timedelta(minutes=duration_minutes)

    with transaction() as conn:
        task = None
        if task_id is not None:
            task = task_repo.get_task(task_id, conn)
            if task.user_id != user_id:
                raise ValidationError("Task không thuộc về user này")

        session = session_repo.create_session(
            user_id, task_id,
            start_time.strftime("%Y-%m-%d"),   # record_date
            start_time.strftime("%H:%M:%S"),   # start_time
            duration_minutes, conn,
        )
        if task is not None:
            task_repo.add_completed_minutes(task_id, duration_minutes, conn)
            if task.status == STATUS_TODO:  # có học thì chuyển sang đang làm
                task_repo.update_task(task_id, conn, status=STATUS_IN_PROGRESS)
        if energy_level is not None:
            pacing_repo.create_pacing_log(
                user_id=user_id,
                session_id=session.session_id,
                record_date=start_time.strftime("%Y-%m-%d"),
                energy_level=energy_level,
                work_minutes=duration_minutes,
                break_minutes=break_minutes,
                conn=conn,
            )
        return session