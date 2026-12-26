from fastapi import APIRouter, HTTPException, Request
from pydantic import BaseModel, Field
from typing import Literal
from config.database import get_db_connection
from src.services.auth_service import change_password, change_username, get_user_profile

router = APIRouter()


class SoundSettingsUpdate(BaseModel):
    sound_type: Literal["none", "rain", "brown_noise"] = "none"
    volume: int = Field(default=50, ge=0, le=100)
    bell_enabled: bool = True


class UsernameUpdate(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)


class PasswordUpdate(BaseModel):
    current_password: str = Field(..., min_length=1)
    new_password: str = Field(..., min_length=1, max_length=128)
    confirm_password: str = Field(..., min_length=1, max_length=128)


def _require_session_user_id(request: Request) -> int:
    user_id = request.session.get("user_id")
    if not user_id:
        raise HTTPException(status_code=401, detail="Bạn chưa đăng nhập")
    return int(user_id)


@router.get("/api/user/me")
def get_me(request: Request):
    user_id = _require_session_user_id(request)
    profile = get_user_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Không tìm thấy tài khoản")
    return profile


@router.put("/api/user/username")
def update_username(payload: UsernameUpdate, request: Request):
    user_id = _require_session_user_id(request)
    res = change_username(user_id, payload.username)
    if not res["success"]:
        raise HTTPException(status_code=res.get("status_code", 400), detail=res["message"])
    request.session["username"] = res["username"]
    return {"status": "success", "message": res["message"], "username": res["username"]}


@router.put("/api/user/password")
def update_password(payload: PasswordUpdate, request: Request):
    user_id = _require_session_user_id(request)
    res = change_password(user_id, payload.current_password, payload.new_password, payload.confirm_password)
    if not res["success"]:
        raise HTTPException(status_code=res.get("status_code", 400), detail=res["message"])
    return {"status": "success", "message": res["message"]}


@router.put("/api/user/sound-settings")
def update_sound_settings(payload: SoundSettingsUpdate, request: Request):
    user_id = _require_session_user_id(request)

    try:
        with get_db_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                UPDATE users
                SET sound_type = ?, sound_volume = ?, bell_enabled = ?
                WHERE user_id = ?
                """,
                (payload.sound_type, payload.volume, payload.bell_enabled, user_id),
            )
            conn.commit()
        return {"status": "success", "message": "Đã lưu cấu hình âm thanh"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))