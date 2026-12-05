from nicegui import app, ui
from core.constants import DEFAULT_THEME, THEMES


class ThemeManager:
    """Quản lý 5 tông màu giao diện & lưu trạng thái người dùng trên web app."""

    STORAGE_KEY = "pomodoro_python_theme"

    def __init__(self) -> None:
        saved = app.storage.user.get(self.STORAGE_KEY, DEFAULT_THEME)
        self.active_theme: str = saved if saved in THEMES else DEFAULT_THEME

    def get_palette(self) -> dict:
        return THEMES[self.active_theme]

    def apply_theme(self, theme_key: str) -> dict:
        if theme_key not in THEMES:
            theme_key = DEFAULT_THEME
        self.active_theme = theme_key
        app.storage.user[self.STORAGE_KEY] = theme_key

        palette = THEMES[theme_key]
        css_vars = f"""
            document.documentElement.style.setProperty('--bg-grad', `{palette['bg_grad']}`);
            document.documentElement.style.setProperty('--surface', `{palette['surface']}`);
            document.documentElement.style.setProperty('--surface-border', `{palette['surface_border']}`);
            document.documentElement.style.setProperty('--chip-bg', `{palette['chip_bg']}`);
            document.documentElement.style.setProperty('--chip-active-bg', `{palette['chip_active_bg']}`);
            document.documentElement.style.setProperty('--text-main', `{palette['text_main']}`);
            document.documentElement.style.setProperty('--text-muted', `{palette['text_muted']}`);
            document.documentElement.style.setProperty('--track-color', `{palette['track_color']}`);
            document.documentElement.style.setProperty('--accent-start', `{palette['accent_start']}`);
            document.documentElement.style.setProperty('--accent-end', `{palette['accent_end']}`);
            document.documentElement.style.setProperty('--btn-text', `{palette['btn_text']}`);
            document.documentElement.style.setProperty('--pastel-orb-1', `{palette['pastel_orb_1']}`);
            document.documentElement.style.setProperty('--pastel-orb-2', `{palette['pastel_orb_2']}`);
            document.documentElement.style.setProperty('--pastel-orb-3', `{palette['pastel_orb_3']}`);
            document.documentElement.style.setProperty('--pastel-ring', `{palette['pastel_ring']}`);
            document.documentElement.style.setProperty('--pastel-dot', `{palette['pastel_dot']}`);
        """
        ui.run_javascript(css_vars)
        return palette