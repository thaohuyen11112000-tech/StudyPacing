import asyncio
import os
import tempfile
from typing import Optional

from fastapi import FastAPI, Form, HTTPException, Query, Request
from fastapi.responses import FileResponse, HTMLResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware
import uvicorn
import yt_dlp
from config.database import get_db_connection, is_postgres
from src.api.task_routes import router as task_router
from pydantic import BaseModel
from src.services.pacing_service import log_and_suggest_pacing
# 1. Khởi tạo ứng dụng FastAPI
from src.api.user_routes import router as user_router
from src.api.pacing_routes import router as pacing_router
from src.report_exporter import export_to_csv, export_to_pdf, validate_export_params
from src.services.analytics import (
    calculate_study_streak,
    get_dashboard_chart_data,
    get_top_tasks,
)
from src.services.auth_service import login_user, register_user

app = FastAPI(title="StudyPacing System API & Web")

SECRET_KEY = os.getenv("SECRET_KEY", "studypacing-local-dev-secret-key")
IS_PRODUCTION = bool(os.getenv("RENDER") or os.getenv("DATABASE_URL"))

app.add_middleware(
    SessionMiddleware,
    secret_key=SECRET_KEY,
    session_cookie="studypacing_session",
    same_site="lax",
    https_only=IS_PRODUCTION,
    max_age=60 * 60 * 24 * 7,
)

app.mount("/static", StaticFiles(directory="src/ui/static"), name="static")


@app.api_route("/health", methods=["GET", "HEAD"])
async def health_check():
    return JSONResponse({"status": "ok", "service": "StudyPacing"})


@app.get("/sw.js")
async def service_worker():
    return FileResponse("src/ui/static/sw.js", media_type="application/javascript")


@app.get("/manifest.json")
async def pwa_manifest():
    return FileResponse("src/ui/static/manifest.json", media_type="application/manifest+json")


@app.get("/.well-known/assetlinks.json")
async def android_asset_links():
    return FileResponse("src/ui/static/assetlinks.json", media_type="application/json")


@app.get("/download/StudyPacing.apk")
async def download_android_apk():
    return FileResponse(
        "src/ui/static/StudyPacing.apk",
        media_type="application/vnd.android.package-archive",
        filename="StudyPacing.apk",
    )


templates = Jinja2Templates(directory="src/ui/templates")
app.include_router(task_router)
app.include_router(user_router)
app.include_router(pacing_router)


def _ensure_auth_schema():
    """Đảm bảo các bảng và cột âm thanh tồn tại trên cả SQLite và PostgreSQL."""
    try:
        with get_db_connection() as conn:
            if is_postgres():
                conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS sound_type VARCHAR(20) DEFAULT 'none'")
                conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS sound_volume INTEGER DEFAULT 50")
                conn.execute("ALTER TABLE users ADD COLUMN IF NOT EXISTS bell_enabled BOOLEAN DEFAULT TRUE")
                conn.execute("ALTER TABLE study_sessions ADD COLUMN IF NOT EXISTS start_time VARCHAR(10)")
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS pacing_logs (
                        log_id SERIAL PRIMARY KEY,
                        user_id INTEGER NOT NULL,
                        session_id INTEGER,
                        record_date VARCHAR(20) NOT NULL,
                        energy_level INTEGER NOT NULL CHECK (energy_level BETWEEN 1 AND 5),
                        work_minutes INTEGER NOT NULL CHECK (work_minutes > 0),
                        break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0)
                    )
                """)
            else:
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username VARCHAR(100) NOT NULL,
                        email VARCHAR(150) NOT NULL,
                        password_hash TEXT NOT NULL DEFAULT '',
                        daily_goal_minutes INTEGER DEFAULT 180,
                        sound_type VARCHAR(20) DEFAULT 'none',
                        sound_volume INTEGER DEFAULT 50,
                        bell_enabled BOOLEAN DEFAULT 1
                    )
                """)
                cols = [row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()]
                if "password_hash" not in cols:
                    conn.execute("ALTER TABLE users ADD COLUMN password_hash TEXT NOT NULL DEFAULT ''")
                if "sound_type" not in cols:
                    conn.execute("ALTER TABLE users ADD COLUMN sound_type VARCHAR(20) DEFAULT 'none'")
                if "sound_volume" not in cols:
                    conn.execute("ALTER TABLE users ADD COLUMN sound_volume INTEGER DEFAULT 50")
                if "bell_enabled" not in cols:
                    conn.execute("ALTER TABLE users ADD COLUMN bell_enabled BOOLEAN DEFAULT 1")
                conn.execute("CREATE UNIQUE INDEX IF NOT EXISTS idx_users_email_unique ON users(email)")

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS tasks (
                        task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        title VARCHAR(255) NOT NULL,
                        description TEXT,
                        due_date VARCHAR(20),
                        priority VARCHAR(20) DEFAULT 'Medium',
                        status VARCHAR(20) DEFAULT 'Pending',
                        completed_minutes INTEGER DEFAULT 0
                    )
                """)

                conn.execute("""
                    CREATE TABLE IF NOT EXISTS study_sessions (
                        session_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        task_id INTEGER,
                        duration_minutes INTEGER NOT NULL,
                        energy_level INTEGER DEFAULT 3,
                        start_time VARCHAR(10),
                        session_hour INTEGER,
                        record_date VARCHAR(20) NOT NULL
                    )
                """)
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS pacing_logs (
                        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        session_id INTEGER,
                        record_date VARCHAR(20) NOT NULL,
                        energy_level INTEGER NOT NULL CHECK (energy_level BETWEEN 1 AND 5),
                        work_minutes INTEGER NOT NULL CHECK (work_minutes > 0),
                        break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
                        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                        FOREIGN KEY (session_id) REFERENCES study_sessions(session_id) ON DELETE SET NULL
                    )
                """)
                session_cols = [row[1] for row in conn.execute("PRAGMA table_info(study_sessions)").fetchall()]
                if "start_time" not in session_cols:
                    conn.execute("ALTER TABLE study_sessions ADD COLUMN start_time VARCHAR(10)")
                conn.execute("""
                    CREATE TABLE IF NOT EXISTS pacing_logs (
                        log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER NOT NULL,
                        session_id INTEGER,
                        record_date TEXT NOT NULL,
                        energy_level INTEGER NOT NULL CHECK (energy_level BETWEEN 1 AND 5),
                        work_minutes INTEGER NOT NULL CHECK (work_minutes > 0),
                        break_minutes INTEGER NOT NULL CHECK (break_minutes >= 0),
                        FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE,
                        FOREIGN KEY (session_id) REFERENCES study_sessions(session_id) ON DELETE SET NULL
                    )
                """)
            conn.commit()
    except Exception as exc:
        print(f"[Schema Warning]: {exc}")


@app.on_event("startup")
def on_startup():
    _ensure_auth_schema()


def _get_logged_in_user(request: Request) -> Optional[dict]:
    uid = request.session.get("user_id")
    if not uid:
        return None
    uid = int(uid)

    sound_type, sound_volume, bell_enabled = "none", 50, True
    try:
        with get_db_connection() as conn:
            row = conn.execute(
                "SELECT sound_type, sound_volume, bell_enabled FROM users WHERE user_id = ?",
                (uid,),
            ).fetchone()
            if row:
                sound_type = row[0] or "none"
                sound_volume = row[1] if row[1] is not None else 50
                bell_enabled = bool(row[2]) if row[2] is not None else True
    except Exception:
        pass

    return {
        "user_id": uid,
        "username": request.session.get("username", f"User #{uid}"),
        "email": request.session.get("email", ""),
        "sound_type": sound_type,
        "sound_volume": sound_volume,
        "bell_enabled": bell_enabled,
    }


def _require_api_user(request: Request) -> dict:
    user = _get_logged_in_user(request)
    if not user:
        raise HTTPException(status_code=401, detail="Vui lòng đăng nhập để truy cập dữ liệu.")
    return user


@app.get("/api/youtube/search")
async def search_youtube_videos(
    q: str = Query(..., min_length=1),
    limit: int = Query(20, ge=1, le=50),
):
    def _search():
        ydl_opts = {
            "quiet": True,
            "skip_download": True,
            "extract_flat": True,
            "no_warnings": True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(f"ytsearch{limit}:{q}", download=False)
            results = []
            for entry in info.get("entries", []) or []:
                vid = entry.get("id")
                if not vid:
                    continue
                results.append({
                    "id": vid,
                    "title": entry.get("title", "Video YouTube"),
                    "channel": entry.get("channel") or entry.get("uploader") or "",
                    "duration": entry.get("duration_string") or "",
                    "thumbnail": f"https://i.ytimg.com/vi/{vid}/mqdefault.jpg",
                })
            return results

    try:
        items = await asyncio.to_thread(_search)
        return {"items": items}
    except Exception as exc:
        return {"items": [], "error": str(exc)}


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    user = _get_logged_in_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={"user": user, "user_id": user["user_id"], "username": user["username"]},
    )


@app.get("/login", response_class=HTMLResponse)
async def login_page(request: Request):
    if _get_logged_in_user(request):
        return RedirectResponse(url="/", status_code=302)
    return templates.TemplateResponse(request=request, name="login.html", context={"error": None, "success": None})


@app.post("/login")
async def login_submit(request: Request, email: str = Form(...), password: str = Form(...)):
    res = login_user(email, password)
    if not res["success"]:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": res["message"], "success": None},
            status_code=400,
        )
    u = res["user"]
    request.session.clear()
    request.session["user_id"] = u["user_id"]
    request.session["username"] = u["username"]
    request.session["email"] = u["email"]
    return RedirectResponse(url="/", status_code=302)


@app.post("/register")
async def register_submit(
    request: Request,
    username: str = Form(...),
    email: str = Form(...),
    password: str = Form(...),
    daily_goal_minutes: int = Form(180),
):
    res = register_user(username, email, password, daily_goal_minutes)
    if not res["success"]:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"error": res["message"], "success": None},
            status_code=400,
        )
    request.session.clear()
    request.session["user_id"] = res["user_id"]
    request.session["username"] = username.strip()
    request.session["email"] = email.strip().lower()
    return RedirectResponse(url="/", status_code=302)


@app.get("/logout")
async def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/login", status_code=302)


# 3. Trang Dashboard Thống kê & Biểu đồ Khung giờ vàng
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    user = _get_logged_in_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    uid = user["user_id"]
    streak_data = calculate_study_streak(uid)
    top_tasks = get_top_tasks(uid, limit=5)
    chart_data = get_dashboard_chart_data(uid)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "user": user,
            "user_id": uid,
            "username": user["username"],
            "hour_labels": chart_data.get("hour_labels", []),
            "hour_values": chart_data.get("hour_values", []),
            "date_labels": chart_data.get("date_labels", chart_data.get("labels", [])),
            "date_values": chart_data.get("date_values", chart_data.get("daily_minutes", [])),
            "golden_hour": chart_data.get("golden_hour"),
            "streak_data": streak_data,
            "top_tasks": top_tasks,
        },
    )


# 4. API JSON dữ liệu biểu đồ (bắt buộc đúng user đang đăng nhập)
@app.get("/api/golden-hours")
async def get_golden_hours_api(request: Request):
    user = _require_api_user(request)
    uid = user["user_id"]
    chart_data = get_dashboard_chart_data(uid)
    return {"user_id": uid, **chart_data}


class PacingLogRequest(BaseModel):
    user_id: int = 1
    session_id: int | None = None
    energy_level: int = 3
    work_minutes: int = 25
    completed_focus_count: int = 1


@app.post("/api/pacing/log")
async def create_pacing_log_api(request: Request, payload: PacingLogRequest):
    try:
        user = _require_api_user(request)
        uid = user["user_id"]
    except Exception:
        uid = payload.user_id

    return log_and_suggest_pacing(
        user_id=uid,
        energy_level=payload.energy_level,
        work_minutes=payload.work_minutes,
        completed_focus_count=payload.completed_focus_count,
        session_id=payload.session_id,
    )


def _fetch_export(uid: int):
    with get_db_connection() as c:
        cur = c.cursor()
        cur.execute("SELECT username FROM users WHERE user_id=?", (uid,))
        u = cur.fetchone()
        name = u[0] if u else f"User #{uid}"
        cur.execute(
            "SELECT title,status,ROUND(completed_minutes/60.0,2) FROM tasks WHERE user_id=? ORDER BY task_id",
            (uid,),
        )
        rows = cur.fetchall()
    return name, [{"exercise": r[0], "status": r[1], "hours": r[2] or 0.0} for r in rows]


@app.get("/api/export/csv")
async def exp_csv(request: Request):
    user = _require_api_user(request)
    uid = user["user_id"]
    try:
        valid_uid, _ = validate_export_params(uid, "csv")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    n, rec = _fetch_export(valid_uid)
    p = os.path.join(tempfile.gettempdir(), f"sp_{valid_uid}.csv")
    export_to_csv(rec, p, n)
    return FileResponse(p, media_type="text/csv; charset=utf-8", filename=f"Bao_Cao_{n}.csv")


@app.get("/api/export/pdf")
async def exp_pdf(request: Request):
    user = _require_api_user(request)
    uid = user["user_id"]
    try:
        valid_uid, _ = validate_export_params(uid, "pdf")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    n, rec = _fetch_export(valid_uid)
    p = os.path.join(tempfile.gettempdir(), f"sp_{valid_uid}.pdf")
    export_to_pdf(rec, p, n)
    return FileResponse(p, media_type="application/pdf", filename=f"Bao_Cao_{n}.pdf")


@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request):
    user = _get_logged_in_user(request)
    if not user:
        return RedirectResponse(url="/login", status_code=302)
    return templates.TemplateResponse(
        request=request,
        name="export_report.html",
        context={"user": user, "user_id": user["user_id"]},
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)