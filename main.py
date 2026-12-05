from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

from config.database import get_db_connection
from src.services.analytics import get_dashboard_chart_data
from src.api.task_routes import router as task_router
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

if __name__ == "__main__":
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)