import os
import tempfile

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

from config.database import get_db_connection
from src.report_exporter import export_to_csv, export_to_pdf, validate_export_params
from src.services.analytics import get_dashboard_chart_data
from src.api.task_routes import router as task_router
from pydantic import BaseModel
from src.services.pacing_service import log_and_suggest_pacing
# 1. Khởi tạo ứng dụng FastAPI
app = FastAPI(title="StudyPacing System API & Web")

# 2. Cấu hình thư mục chứa file tĩnh (CSS/JS) và giao diện HTML
app.mount("/static", StaticFiles(directory="src/ui/static"), name="static")
templates = Jinja2Templates(directory="src/ui/templates")
app.include_router(task_router)
# 3. Trang chủ: Không gian học Pomodoro & Quản lý Task
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse(request=request, name="index.html")


# 4. Trang Đăng nhập / Đăng ký
@app.get("/login", response_class=HTMLResponse)
async def login(request: Request):
    return templates.TemplateResponse(request=request, name="login.html")


# 5. Trang Dashboard Thống kê & Biểu đồ Khung giờ vàng (US13)
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request, user_id: int = 1):
    with get_db_connection() as conn:
        chart_data = get_dashboard_chart_data(conn, user_id)

    return templates.TemplateResponse(
        request=request,
        name="dashboard.html",
        context={
            "user_id": user_id,
            "hour_labels": chart_data["hour_labels"],
            "hour_values": chart_data["hour_values"],
            "date_labels": chart_data["date_labels"],
            "date_values": chart_data["date_values"],
            "golden_hour": chart_data["golden_hour"],
        },
    )


# 6. Endpoint API trả về dữ liệu JSON thật từ SQL
@app.get("/api/golden-hours")
async def get_golden_hours_api(user_id: int = 1):
    with get_db_connection() as conn:
        chart_data = get_dashboard_chart_data(conn, user_id)
    return {
        "user_id": user_id,
        **chart_data,
    }
    
class PacingLogRequest(BaseModel):
    user_id: int = 1
    session_id: int | None = None
    energy_level: int = 3
    work_minutes: int = 25
    completed_focus_count: int = 1


@app.post("/api/pacing/log")
async def create_pacing_log_api(payload: PacingLogRequest):
    return log_and_suggest_pacing(
        user_id=payload.user_id,
        energy_level=payload.energy_level,
        work_minutes=payload.work_minutes,
        completed_focus_count=payload.completed_focus_count,
        session_id=payload.session_id,
    )

# 7. Endpoint xuất báo cáo CSV & PDF (US05)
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
async def exp_csv(user_id: int = 1):
    try:
        valid_uid, _ = validate_export_params(user_id, "csv")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    n, rec = _fetch_export(valid_uid)
    p = os.path.join(tempfile.gettempdir(), f"sp_{valid_uid}.csv")
    export_to_csv(rec, p, n)
    return FileResponse(p, media_type="text/csv; charset=utf-8", filename=f"Bao_Cao_User_{valid_uid}.csv")


@app.get("/api/export/pdf")
async def exp_pdf(user_id: int = 1):
    try:
        valid_uid, _ = validate_export_params(user_id, "pdf")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    n, rec = _fetch_export(valid_uid)
    p = os.path.join(tempfile.gettempdir(), f"sp_{valid_uid}.pdf")
    export_to_pdf(rec, p, n)
    return FileResponse(p, media_type="application/pdf", filename=f"Bao_Cao_User_{valid_uid}.pdf")
@app.get("/reports", response_class=HTMLResponse)
async def reports_page(request: Request, user_id: int = 1):
    try:
        valid_uid, _ = validate_export_params(user_id, "csv")
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc

    return templates.TemplateResponse(
        request=request,
        name="export_report.html",
        context={"user_id": valid_uid},
    )
if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)

