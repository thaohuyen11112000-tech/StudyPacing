"""Dịch vụ gợi ý nghỉ và lưu lịch sử điều tiết nhịp học."""

from src.repositories import pacing_repo


def get_break_suggestion(energy_level: int) -> dict:
    if not 1 <= energy_level <= 5:
        raise ValueError("energy_level phải từ 1 đến 5")

    if energy_level == 1:
        return {
            "minutes": 15,
            "reason": "Bạn kiệt sức: nghỉ 15 phút để phục hồi.",
            "phase": "long",
        }
    if energy_level == 2:
        return {
            "minutes": 10,
            "reason": "Bạn đang mệt mỏi: nghỉ 10–15 phút để phục hồi.",
            "phase": "long",
        }
    if energy_level == 3:
        return {
            "minutes": 5,
            "reason": "Mức bình thường: nghỉ 5 phút để duy trì tập trung.",
            "phase": "short",
        }
    return {
        "minutes": 5,
        "reason": "Bạn sung sức: nghỉ 5 phút hoặc tiếp tục chuỗi học.",
        "phase": "short",
    }


def save_pacing_log(
    user_id: int,
    session_id: int,
    record_date: str,
    energy_level: int,
    work_minutes: int,
    break_minutes: int,
) -> int:
    return pacing_repo.create_pacing_log(
        user_id=user_id,
        session_id=session_id,
        record_date=record_date,
        energy_level=energy_level,
        work_minutes=work_minutes,
        break_minutes=break_minutes,
    )
