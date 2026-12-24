from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_preset_season_images_exist():
    seasons = ["spring", "summer", "autumn", "winter"]
    base = ROOT / "src" / "ui" / "static" / "images" / "background"
    for season in seasons:
        season_dir = base / season
        assert season_dir.is_dir(), f"Missing season dir: {season_dir}"
        images = sorted(
            p for p in season_dir.iterdir()
            if p.is_file() and p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
        )
        assert len(images) >= 5, f"Expected >= 5 images in {season}, got {len(images)}"


def test_background_scripts_and_api_contracts():
    ctrl = ROOT / "src" / "ui" / "static" / "js" / "pomodoro-background.js"
    events = ROOT / "src" / "ui" / "static" / "js" / "pomodoro-background-events.js"
    assert ctrl.is_file()
    assert events.is_file()

    ctrl_text = ctrl.read_text(encoding="utf-8")
    for token in [
        "pomodoroBackground",
        "season-static",
        "season-cycle",
        "all-seasons-cycle",
        "custom-static",
        "custom-folder",
        "localStorage",
        "createObjectURL",
    ]:
        assert token in ctrl_text, f"Missing {token} in pomodoro-background.js"

    events_text = events.read_text(encoding="utf-8")
    for token in [
        "bg-picker-trigger",
        "bg-picker-modal",
        "setCustomStaticFile",
        "setCustomFolderFiles",
        "webkitdirectory",
    ]:
        assert token in events_text, f"Missing {token} in pomodoro-background-events.js"


def test_index_html_script_order():
    index_html = ROOT / "src" / "ui" / "templates" / "index.html"
    content = index_html.read_text(encoding="utf-8")

    sound_idx = content.find("/static/js/pomodoro-sound.js")
    ctrl_idx = content.find("/static/js/pomodoro-background.js")
    events_idx = content.find("/static/js/pomodoro-background-events.js")

    assert sound_idx != -1
    assert ctrl_idx != -1
    assert events_idx != -1
    assert sound_idx < ctrl_idx < events_idx
