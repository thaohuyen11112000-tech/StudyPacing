"""
test_task_performance.py - Kiểm tra tốc độ phản hồi của GET /api/tasks (US21, AC3).

Tiêu chí AC3: phản hồi dưới 100ms khi lọc/tìm kiếm.
Dữ liệu thử: 1000 Task của một người dùng (nhiều hơn rất nhiều so với thực tế).

Chạy:  python -m pytest tests/test_task_performance.py -v -s
(thêm -s để xem thời gian đo được của từng trường hợp)
"""
import sqlite3
import statistics
import sys
import time
from pathlib import Path

import pytest

# Cho phép `from main import app` dù pytest chạy ở đâu
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config.database as database  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402

MAX_RESPONSE_SECONDS = 0.100  # AC3: dưới 100ms
TASK_COUNT = 1000
REPEATS = 20  # đo nhiều lần rồi lấy trung vị để tránh nhiễu do máy bận

SCHEMA = """
CREATE TABLE users (
    user_id  INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 120
);
CREATE TABLE tasks (
    task_id   INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id   INTEGER NOT NULL,
    title     TEXT NOT NULL,
    description TEXT,
    due_date  TEXT,
    priority  TEXT NOT NULL DEFAULT 'Medium',
    status    TEXT NOT NULL DEFAULT 'Todo',
    completed_minutes INTEGER NOT NULL DEFAULT 0,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
CREATE INDEX idx_tasks_user_id  ON tasks(user_id);
CREATE INDEX idx_tasks_priority ON tasks(priority);
"""

TITLES = ["Ôn Toán", "Làm báo cáo", "Đọc sách", "Học Tiếng Anh", "Viết luận", "Ôn Vật lý"]
PRIORITIES = ["High", "Medium", "Low"]
STATUSES = ["Todo", "Doing", "Done"]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """CSDL tạm với TASK_COUNT Task của người dùng 1."""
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
        "INSERT INTO tasks (user_id, title, due_date, priority, status) "
        "VALUES (?, ?, ?, ?, ?)",
        rows,
    )
    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_PATH", str(db_file))
    return TestClient(app)


def median_response_time(client, **params):
    """Gọi API nhiều lần, trả về (thời gian trung vị tính bằng giây, phản hồi cuối)."""
    params.setdefault("user_id", 1)
    client.get("/api/tasks", params=params)  # gọi làm nóng, không tính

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
    ("loc trang thai", {"status": "Todo"}),
    ("loc uu tien", {"priority": "High"}),
    ("tim kiem khong dau", {"search": "on toan"}),
    ("tim kiem co dau", {"search": "Đọc sách"}),
    ("ket hop ca ba", {"status": "Todo", "priority": "High", "search": "hoc"}),
]


@pytest.mark.parametrize("name, params", SCENARIOS, ids=[s[0] for s in SCENARIOS])
def test_tasks_api_responds_under_100ms(client, name, params):
    seconds, response = median_response_time(client, **params)
    print(f"\n  [{name}] {seconds * 1000:.1f} ms "
          f"({response.json()['matched']}/{response.json()['total']} task)")
    assert seconds < MAX_RESPONSE_SECONDS, (
        f"'{name}' mat {seconds * 1000:.1f}ms, vuot gioi han "
        f"{MAX_RESPONSE_SECONDS * 1000:.0f}ms"
    )


def test_performance_data_is_really_filtered(client):
    """Đảm bảo bài đo không đo nhầm: bộ lọc thật sự thu nhỏ kết quả."""
    _, everything = median_response_time(client)
    _, narrowed = median_response_time(client, status="Todo", priority="High")
    assert everything.json()["matched"] == TASK_COUNT
    assert 0 < narrowed.json()["matched"] < TASK_COUNT