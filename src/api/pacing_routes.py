"""API độc lập cho gợi ý giờ nghỉ và lưu pacing log."""

from fastapi import APIRouter, HTTPException, Query
from pydantic import BaseModel, Field

from src.services.pacing_service import get_break_suggestion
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
    try:
        return get_break_suggestion(energy_level)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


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
