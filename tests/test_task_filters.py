
"""
test_task_filters.py - Kiểm thử bộ lọc và tìm kiếm của GET /api/tasks (US21, TV3).

Chạy: python -m pytest tests/test_task_filters.py -v
Cần: python -m pip install pytest httpx

Mỗi test dùng một CSDL tạm riêng, KHÔNG đụng vào file studypacing.db thật.
"""

import sqlite3
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import config.database as database  # noqa: E402
import src.api.task_routes as task_routes  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402
from main import app  # noqa: E402


SCHEMA = """
CREATE TABLE users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL UNIQUE,
    daily_goal_minutes INTEGER NOT NULL DEFAULT 120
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
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE
);
"""


SEED_TASKS = [
    (1, "Ôn Toán", "2026-12-10", "High", "In Progress"),
    (1, "Làm báo cáo", "2026-12-08", "Medium", "Pending"),
    (1, "Đọc sách", "2026-12-20", "Low", "Completed"),
    (1, "Học Tiếng Anh", "2026-12-15", "High", "Pending"),
    (2, "Bài của người khác", "2026-12-01", "High", "Pending"),
]


@pytest.fixture()
def client(tmp_path, monkeypatch):
    """Tạo CSDL tạm và giả lập người dùng đã đăng nhập."""

    db_file = tmp_path / "test_tasks.db"
    conn = sqlite3.connect(db_file)

    conn.executescript(SCHEMA)

    conn.execute("INSERT INTO users (username) VALUES ('an')")
    conn.execute("INSERT INTO users (username) VALUES ('binh')")

    conn.executemany(
        "INSERT INTO tasks (user_id, title, due_date, priority, status) "
        "VALUES (?, ?, ?, ?, ?)",
        SEED_TASKS,
    )

    conn.commit()
    conn.close()

    monkeypatch.setattr(database, "DB_PATH", str(db_file))
    monkeypatch.setattr(
        task_routes, "_resolve_user_id", lambda request: 1
    )

    return TestClient(app)


def fetch_tasks(client, **params):
    """Gọi GET /api/tasks với người dùng đã đăng nhập."""
    return client.get("/api/tasks", params=params)


def titles(response):
    return [task["title"] for task in response.json()["tasks"]]


# ---------- Không lọc ----------

def test_no_filter_returns_only_current_user_tasks(client):
    response = fetch_tasks(client)

    assert response.status_code == 200
    assert len(titles(response)) == 4
    assert "Bài của người khác" not in titles(response)


def test_tasks_sorted_high_then_medium_then_low(client):
    priorities = [
        task["priority"]
        for task in fetch_tasks(client).json()["tasks"]
    ]

    assert priorities == ["High", "High", "Medium", "Low"]


def test_same_priority_sorted_by_nearest_due_date(client):
    assert titles(fetch_tasks(client))[:2] == [
        "Ôn Toán",
        "Học Tiếng Anh",
    ]


# ---------- Lọc theo trạng thái ----------

@pytest.mark.parametrize(
    "status, expected",
    [
        ("Pending", ["Học Tiếng Anh", "Làm báo cáo"]),
        ("In Progress", ["Ôn Toán"]),
        ("Completed", ["Đọc sách"]),
    ],
)
def test_filter_by_status(client, status, expected):
    assert titles(fetch_tasks(client, status=status)) == expected


def test_invalid_status_returns_422(client):
    assert fetch_tasks(client, status="Xong").status_code == 422


# ---------- Lọc theo độ ưu tiên ----------

@pytest.mark.parametrize(
    "priority, expected",
    [
        ("High", ["Ôn Toán", "Học Tiếng Anh"]),
        ("Medium", ["Làm báo cáo"]),
        ("Low", ["Đọc sách"]),
    ],
)
def test_filter_by_priority(client, priority, expected):
    assert titles(fetch_tasks(client, priority=priority)) == expected


def test_invalid_priority_returns_422(client):
    assert fetch_tasks(client, priority="Urgent").status_code == 422


def test_combined_status_and_priority(client):
    response = fetch_tasks(
        client, status="Pending", priority="High"
    )

    assert titles(response) == ["Học Tiếng Anh"]


# ---------- Tìm kiếm theo tên ----------

@pytest.mark.parametrize(
    "keyword, expected",
    [
        ("on toan", ["Ôn Toán"]),
        ("ÔN", ["Ôn Toán"]),
        ("BAO CAO", ["Làm báo cáo"]),
        ("doc", ["Đọc sách"]),
        ("đọc", ["Đọc sách"]),
        ("tieng anh", ["Học Tiếng Anh"]),
    ],
)
def test_search_ignores_case_and_vietnamese_accents(
    client, keyword, expected
):
    assert titles(fetch_tasks(client, search=keyword)) == expected


def test_search_no_match_returns_empty_list(client):
    response = fetch_tasks(client, search="xyz")

    assert response.status_code == 200
    assert titles(response) == []


def test_search_blank_is_ignored(client):
    assert len(titles(fetch_tasks(client, search="   "))) == 4


def test_search_percent_is_plain_text_not_wildcard(client):
    assert titles(fetch_tasks(client, search="%")) == []


def test_search_combined_with_filters(client):
    response = fetch_tasks(
        client, search="hoc", priority="High"
    )

    assert titles(response) == ["Học Tiếng Anh"]

    response = fetch_tasks(
        client, search="hoc", priority="Low"
    )

    assert titles(response) == []


def test_search_does_not_leak_other_users_tasks(client):
    assert titles(
        fetch_tasks(client, search="nguoi khac")
    ) == []


# ---------- Số lượng kết quả ----------

def test_counts_total_stays_and_matched_follows_filter(client):
    body = fetch_tasks(client, priority="High").json()

    assert body["total"] == 4
    assert body["matched"] == 2

    body = fetch_tasks(client, search="xyz").json()

    assert body["total"] == 4
    assert body["matched"] == 0
