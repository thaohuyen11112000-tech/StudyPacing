"""API ghi nhận phiên tập trung đã hoàn thành."""
from typing import Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.repositories.errors import NotFoundError, ValidationError
from src.services.pomodoro_service import complete_pomodoro

router = APIRouter(prefix="/api", tags=["sessions"])


class StudySessionRequest(BaseModel):
    task_id: Optional[int] = Field(default=None, gt=0)
    duration_minutes: int = Field(gt=0, le=120)
    energy_level: int = Field(ge=1, le=5)
    break_minutes: int = Field(default=5, ge=0)


@router.post("/sessions", status_code=201)
async def create_study_session(payload: StudySessionRequest, user_id: int = 1):
    try:
        session = complete_pomodoro(
            user_id=user_id,
            task_id=payload.task_id,
            duration_minutes=payload.duration_minutes,
            energy_level=payload.energy_level,
            break_minutes=payload.break_minutes,
        )
    except NotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except ValidationError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "session_id": session.session_id,
        "user_id": session.user_id,
        "task_id": session.task_id,
        "record_date": session.record_date,
        "duration_minutes": session.duration_minutes,
    }
