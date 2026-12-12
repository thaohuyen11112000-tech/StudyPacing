"""
test_task_performance.py - Kiểm tra tốc độ phản hồi của GET /api/tasks (US21, AC3).
"""
import sqlite3
import statistics
import sys
import time
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config.database as database  # noqa: E402
import src.api.task_routes as task_routes  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

MAX_RESPONSE_SECONDS = 0.100
TASK_COUNT = 1000
REPEATS = 20

SCHEMA = """
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 180
);
CREATE TABLE tasks (
    task_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER NOT NULL,
    title TEXT NOT NULL,
    description TEXT,
    due_date TEXT,
    priority TEXT NOT NULL DEFAULT 'Medium',
    status TEXT NOT NULL DEFAULT 'Pending',
    completed_minutes INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users (user_id) ON DELETE CASCADE
);
CREATE INDEX idx_tasks_user_id ON tasks (user_id);
CREATE INDEX idx_tasks_priority ON tasks (priority);
"""

TITLES = ["Ôn Toán", "Làm báo cáo", "Đọc sách", "Học Tiếng Anh", "Viết luận", "Ôn Vật lý"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Pending", "In Progress", "Completed"]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    db_file = tmp_path / "perf_tasks.db"
    conn = sqlite3.connect(db_file)
    conn.executescript(SCHEMA)
    conn.execute("INSERT INTO users (username) VALUES ('an')")
    rows = [
        (
            1,
            f"{TITLES[i % len(TITLES)]} {i}",
            f"2026-12-{(i % 28) + 1:02d}",
            PRIORITIES[i % 3],
            STATUSES[i % 3],
        )
        for i in range(TASK_COUNT)
    ]
    conn.executemany(
        "INSERT INTO tasks (user_id, title, due_date, priority, status) VALUES (?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_PATH", str(db_file))
    monkeypatch.setattr(task_routes, "_resolve_user_id", lambda request: 1)
    return TestClient(app)


def median_response_time(client, **params):
    client.get("/api/tasks", params=params)
    durations = []
    response = None
    for _ in range(REPEATS):
        start = time.perf_counter()
        response = client.get("/api/tasks", params=params)
        durations.append(time.perf_counter() - start)
        assert response.status_code == 200
    return statistics.median(durations), response


SCENARIOS = [
    ("khong loc", {}),
    ("loc trang thai", {"status": "Pending"}),
    ("loc uu tien", {"priority": "High"}),
    ("tim kiem khong dau", {"search": "on toan"}),
    ("tim kiem co dau", {"search": "Đọc sách"}),
    ("ket hop ca ba", {"status": "Pending", "priority": "High", "search": "hoc"}),
]


@pytest.mark.parametrize("name, params", SCENARIOS, ids=[s[0] for s in SCENARIOS])
def test_tasks_api_responds_under_100ms(client, name, params):
    seconds, response = median_response_time(client, **params)
    assert seconds < MAX_RESPONSE_SECONDS, (
        f"'{name}' mat {seconds * 1000:.1f}ms, vuot gioi han {MAX_RESPONSE_SECONDS * 1000:.0f}ms"
    )


def test_performance_data_is_really_filtered(client):
    _, everything = median_response_time(client)
    _, narrowed = median_response_time(client, status="Pending", priority="High")
    assert everything.json()["matched"] == TASK_COUNT
    assert 0 < narrowed.json()["matched"] < TASK_COUNT