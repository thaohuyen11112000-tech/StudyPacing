import sqlite3
from pathlib import Path
from flask import Flask, redirect, render_template, request, url_for

from src.services.analytics import (
    get_daily_study_stats,
    get_golden_hour,
    get_hourly_performance_stats,
    get_weekly_study_stats,
)

BASE_DIR = Path(__file__).resolve().parent
TEMPLATE_DIR = BASE_DIR / "src" / "ui" / "templates"
STATIC_DIR = BASE_DIR / "src" / "ui" / "static"

app = Flask(__name__, template_folder=str(TEMPLATE_DIR), static_folder=str(STATIC_DIR))


def get_preview_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(":memory:")
    conn.execute(
        """
        CREATE TABLE study_sessions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            record_date TEXT NOT NULL,
            duration_minutes INTEGER NOT NULL,
            start_time TEXT
        )
        """
    )
    conn.executemany(
        "INSERT INTO study_sessions (user_id, record_date, duration_minutes, start_time) VALUES (?, ?, ?, ?)",
        [
            (1, "2026-12-05", 50, "2026-12-05 08:00:00"),
            (1, "2026-12-05", 40, "2026-12-05 08:55:00"),
            (1, "2026-12-04", 75, "2026-12-04 20:10:00"),
        ],
    )
    conn.commit()
    return conn


@app.route("/")
def index():
    sample_tasks = [
        {"title": "Ôn tập SQL & Index", "priority": "High", "completed_minutes": 50, "status": "Đang làm"},
        {"title": "Dựng giao diện Bootstrap", "priority": "Medium", "completed_minutes": 40, "status": "Hoàn thành"},
    ]
    return render_template("index.html", today_minutes=90, goal_minutes=180, goal_percent=50, tasks=sample_tasks)


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        return redirect(url_for("index"))
    return render_template("login.html")


@app.route("/register", methods=["POST"])
def register():
    return redirect(url_for("index"))


@app.route("/tasks/add", methods=["POST"])
def add_task():
    return redirect(url_for("index"))


@app.route("/dashboard")
def dashboard():
    conn = get_preview_connection()
    try:
        daily_stats = get_daily_study_stats(conn, user_id=1)
        weekly_stats = get_weekly_study_stats(conn, user_id=1)
        hourly_stats = get_hourly_performance_stats(conn, user_id=1)
        golden_hour = get_golden_hour(conn, user_id=1)
    finally:
        conn.close()

    return render_template(
        "dashboard.html",
        daily_stats=daily_stats,
        weekly_stats=weekly_stats,
        hourly_stats=hourly_stats,
        golden_hour=golden_hour,
    )


if __name__ == "__main__":
    app.run(debug=True)