"""API độc lập cho gợi ý thời gian nghỉ."""

from fastapi import APIRouter, HTTPException, Query

from src.services.pacing_service import get_break_suggestion

router = APIRouter(prefix="/api/pacing", tags=["pacing"])


@router.get("/suggestion")
async def get_pacing_suggestion(
    energy_level: int = Query(ge=1, le=5),
    long_due: bool = False,
):
    try:
        suggestion = get_break_suggestion(
            energy_level=energy_level,
            long_due=long_due,
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return {
        "phase": suggestion.phase.value,
        "minutes": suggestion.minutes,
        "reason": suggestion.reason,
    }
