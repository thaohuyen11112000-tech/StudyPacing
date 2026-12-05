import time
from typing import Callable, Optional


class PomodoroTimerEngine:
    """Bộ đếm ngược thời gian thực bằng Python cho AC1."""

    def __init__(
        self,
        default_minutes: int = 25,
        on_tick: Optional[Callable[[str, float], None]] = None,
        on_state_change: Optional[Callable[[str], None]] = None,
        on_complete: Optional[Callable[[], None]] = None,
    ) -> None:
        self.default_minutes = default_minutes
        self.on_tick = on_tick or (lambda _t, _p: None)
        self.on_state_change = on_state_change or (lambda _s: None)
        self.on_complete = on_complete or (lambda: None)

        self.total_seconds: float = default_minutes * 60.0
        self.remaining_seconds: float = self.total_seconds
        self.status: str = "idle"  # 'idle' | 'running' | 'paused' | 'finished'
        self._last_tick: Optional[float] = None

    def start(self) -> None:
        if self.status == "running":
            return
        if self.remaining_seconds <= 0:
            self.remaining_seconds = self.total_seconds

        self.status = "running"
        self._last_tick = time.monotonic()
        self.on_state_change(self.status)

    def pause(self) -> None:
        if self.status != "running":
            return
        self.step()
        self.status = "paused"
        self._last_tick = None
        self.on_state_change(self.status)
        self._emit_tick()

    def reset(self, minutes: Optional[int] = None) -> None:
        if minutes is not None:
            self.default_minutes = minutes
        self.total_seconds = max(1.0, self.default_minutes * 60.0)
        self.remaining_seconds = self.total_seconds
        self.status = "idle"
        self._last_tick = None
        self.on_state_change(self.status)
        self._emit_tick()

    def step(self) -> None:
        if self.status != "running" or self._last_tick is None:
            return

        now = time.monotonic()
        delta = now - self._last_tick
        self._last_tick = now
        self.remaining_seconds = max(0.0, self.remaining_seconds - delta)
        self._emit_tick()

        if self.remaining_seconds <= 0:
            self.status = "finished"
            self._last_tick = None
            self.on_state_change(self.status)
            self.on_complete()

    def _emit_tick(self) -> None:
        progress = self.remaining_seconds / self.total_seconds if self.total_seconds > 0 else 0.0
        self.on_tick(self.format_time(self.remaining_seconds), progress)

    @staticmethod
    def format_time(seconds: float) -> str:
        whole = int(seconds + 0.9999) if seconds > 0 else 0
        mins, secs = divmod(whole, 60)
        return f"{mins:02d}:{secs:02d}"