"""API độc lập cho gợi ý giờ nghỉ và lưu pacing log."""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from src.services.pomodoro_service import complete_pomodoro


router = APIRouter(prefix="/api/pacing", tags=["pacing"])


class PacingSessionCreate(BaseModel):
    task_id: int | None = None
    duration_minutes: int = Field(..., gt=0, le=600)
    energy_level: int = Field(default=3, ge=1, le=5)
    break_minutes: int = Field(default=5, ge=0, le=120)
    user_id: int = Field(default=1, gt=0)


@router.get("/suggestion")
async def get_pacing_suggestion(
    energy_level: int = Query(..., ge=1, le=5),
):
    from src.services.energy import suggest_break

    try:
        suggestion = suggest_break(energy_level, long_due=False)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    if energy_level <= 2:
        minutes = 15 if energy_level == 1 else 10
    elif energy_level == 3:
        minutes = 5
    else:
        minutes = 5

    if energy_level <= 2:
        reason = (
            "Bạn kiệt sức: nghỉ 15 phút để phục hồi."
            if energy_level == 1
            else "Bạn đang mệt mỏi: nghỉ 10–15 phút để phục hồi."
        )
    elif energy_level == 3:
        reason = "Mức bình thường: nghỉ 5 phút để duy trì tập trung."
    else:
        reason = "Bạn sung sức: nghỉ 5 phút hoặc tiếp tục chuỗi học."

    return {
        "phase": suggestion.phase.value,
        "minutes": minutes,
        "reason": reason,
    }


@router.post("/sessions")
async def create_pacing_session(payload: PacingSessionCreate):
    try:
        session = complete_pomodoro(
            user_id=payload.user_id,
            task_id=payload.task_id,
            duration_minutes=payload.duration_minutes,
            energy_level=payload.energy_level,
            break_minutes=payload.break_minutes,
        )
        return {
            "session_id": session.session_id,
            "energy_level": payload.energy_level,
            "break_minutes": payload.break_minutes,
        }
    except Exception as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
