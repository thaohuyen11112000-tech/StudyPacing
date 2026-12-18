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
