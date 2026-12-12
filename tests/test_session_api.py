import asyncio
import sqlite3
from pathlib import Path

from fastapi import Request

from config import database
from src.api.task_routes import SessionCreate, create_study_session, daily_progress


def test_completed_focus_session_is_saved_and_updates_daily_progress(tmp_path, monkeypatch):
    db_path = tmp_path / "study_sessions.db"
    schema_path = Path(__file__).resolve().parents[1] / "sql" / "schema.sql"
    with sqlite3.connect(db_path) as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))
        conn.execute("DROP TABLE tasks")
        conn.execute(
            """
            CREATE TABLE tasks (
                task_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                due_date TEXT,
                priority TEXT NOT NULL DEFAULT 'Medium'
                    CHECK (priority IN ('High', 'Medium', 'Low')),
                status TEXT NOT NULL DEFAULT 'Pending'
                    CHECK (status IN ('Pending', 'In Progress', 'Completed')),
                completed_minutes INTEGER NOT NULL DEFAULT 0
                    CHECK (completed_minutes >= 0)
            )
            """
        )
        conn.execute(
            "INSERT INTO users (user_id, username, daily_goal_minutes) VALUES (1, 'learner', 60)"
        )
        conn.execute(
            "INSERT INTO tasks (task_id, user_id, title) VALUES (1, 1, 'Read chapter')"
        )
    monkeypatch.setattr(database, "DB_PATH", str(db_path))

    request = Request({
        "type": "http",
        "session": {"user_id": 1, "username": "learner"},
    })

    result = asyncio.run(
        create_study_session(
            request,
            SessionCreate(
                task_id=1,
                duration_minutes=25,
                energy_level=4,
                break_minutes=5,
            ),
        )
    )
    progress = asyncio.run(daily_progress(request))

    assert result["duration_minutes"] == 25
    assert progress["studied_minutes"] == 25
    assert progress["percent"] == 42
    with sqlite3.connect(db_path) as conn:
        assert conn.execute(
            "SELECT completed_minutes, status FROM tasks WHERE task_id = 1"
        ).fetchone() == (25, "In Progress")
        assert conn.execute(
            "SELECT energy_level, work_minutes, break_minutes FROM pacing_logs"
        ).fetchone() == (4, 25, 5)
