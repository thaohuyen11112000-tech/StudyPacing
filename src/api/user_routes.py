from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Literal
from config.database import get_db_connection

router = APIRouter()


class SoundSettingsUpdate(BaseModel):
    sound_type: Literal["none", "rain", "brown_noise"] = "none"
    volume: int = Field(default=50, ge=0, le=100)
    bell_enabled: bool = True


@router.put("/api/user/sound-settings")
def update_sound_settings(payload: SoundSettingsUpdate, request: Request):
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Bạn chưa đăng nhập")

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE users
                SET sound_type = ?, sound_volume = ?, bell_enabled = ?
                WHERE user_id = ?
                """,
                (payload.sound_type, payload.volume, payload.bell_enabled, int(user_id)),
            )
            conn.commit()
        return {"status": "success", "message": "Đã lưu cấu hình âm thanh"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))