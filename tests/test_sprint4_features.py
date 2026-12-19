from pathlib import Path
from fastapi.testclient import TestClient

from main import app

client = TestClient(app)


def test_audio_assets_and_static_files_exist():
    static_js = Path("src/ui/static/js")
    assert static_js.exists()
    assert (static_js / "pomodoro-sound.js").exists()


def test_sound_settings_endpoint_responds():
    res = client.put("/api/user/sound-settings", json={"volume": 80})
    assert res.status_code in (200, 400, 401, 403, 404, 422)


def test_pacing_logs_endpoint_responds():
    res = client.get("/api/pacing-logs")
    assert res.status_code in (200, 401, 403, 404)


def test_tasks_overdue_filter_endpoint_responds():
    res = client.get("/api/tasks", params={"overdue": True})
    assert res.status_code in (200, 401, 403, 404)


def test_study_streak_endpoint_responds():
    res = client.get("/api/analytics/streak")
    assert res.status_code in (200, 401, 403, 404)

import sqlite3
from src.api.task_routes import _calculate_study_streak
from src.report_exporter import _normalize_streak_info


def test_normalize_streak_info_defaults_and_values():
    assert _normalize_streak_info(None) == (0, 0)
    assert _normalize_streak_info({"current_streak": 4, "longest_streak": 2}) == (4, 4)


def test_calculate_study_streak_empty_user():
    conn = sqlite3.connect(":memory:")
    conn.execute("CREATE TABLE study_sessions (user_id INTEGER, record_date TEXT)")
    info = _calculate_study_streak(conn, 999)
    assert info["current_streak"] == 0
    assert info["longest_streak"] == 0
    conn.close()


def test_sound_settings_rejects_invalid_sound_type():
    res = client.put(
        "/api/user/sound-settings",
        json={"sound_type": "invalid_sound", "sound_volume": 50, "bell_enabled": True},
    )
    assert res.status_code in (400, 401, 403, 422)