from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
import uvicorn

# 1. Khởi tạo ứng dụng FastAPI
app = FastAPI(title="StudyPacing System API & Web")

# 2. Cấu hình thư mục chứa file tĩnh (CSS/JS) và giao diện HTML
app.mount("/static", StaticFiles(directory="src/ui/static"), name="static")
templates = Jinja2Templates(directory="src/ui/templates")

# 3. Trang chủ: Không gian học Pomodoro & Quản lý Task (TV2 & TV3 ghép code vào đây)
@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# 4. Trang Đăng nhập / Đăng ký (TV5 ghép form vào đây)
@app.get("/login", response_class=HTMLResponse)
async def login(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

# 5. Trang Dashboard Thống kê & Biểu đồ Khung giờ vàng (Phần chính của TV1 - US13)
@app.get("/dashboard", response_class=HTMLResponse)
async def dashboard(request: Request):
    # Dữ liệu mẫu tạm thời để test biểu đồ (Bước sau sẽ nối SQL thật từ analytics.py)
    sample_hours = ["8h", "14h", "20h", "21h"]
    sample_minutes = [45, 60, 120, 90]

    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "hour_labels": sample_hours,
            "hour_values": sample_minutes,
        },
    )

# 6. Endpoint API trả về dữ liệu JSON (Ưu điểm của FastAPI)
@app.get("/api/golden-hours")
async def get_golden_hours_api(user_id: int = 1):
    return {
        "user_id": user_id,
        "labels": ["8h", "14h", "20h", "21h"],
        "values": [45, 60, 120, 90]
    }

if __name__ == "__main__":
    # Chạy server FastAPI tại địa chỉ http://127.0.0.1:8000
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)