(() => {
  const MIN_MINUTES = 1;
  const MAX_MINUTES = 180;

  window.__customFocusMinutes = window.__customFocusMinutes || null;
  window.__customFocusSeconds = window.__customFocusSeconds || null;

  function clampMinutes(rawValue) {
    const parsed = parseInt(rawValue, 10);
    if (Number.isNaN(parsed)) return null;
    return Math.min(MAX_MINUTES, Math.max(MIN_MINUTES, parsed));
  }

  function formatMMSS(totalSeconds) {
    const safeSec = Math.max(0, Math.floor(totalSeconds));
    const mins = Math.floor(safeSec / 60);
    const secs = safeSec % 60;
    return `${String(mins).padStart(2, "0")}:${String(secs).padStart(2, "0")}`;
  }

  function isFocusModeActive() {
    const activeTab = document.querySelector("#pomoModeTabs .pomo-mode-tab.active");
    if (!activeTab) return true;
    return activeTab.dataset.mode === "focus";
  }

  function syncFocusMinutes(minutes) {
    const seconds = minutes * 60;
    window.__customFocusMinutes = minutes;
    window.__customFocusSeconds = seconds;

    // Đồng bộ nếu pomodoro-timer.js có expose hàm hoặc đối tượng điều khiển
    if (window.pomodoroTimer && typeof window.pomodoroTimer.setFocusMinutes === "function") {
      window.pomodoroTimer.setFocusMinutes(minutes);
    } else if (typeof window.setFocusDurationMinutes === "function") {
      window.setFocusDurationMinutes(minutes);
    }

    // Cập nhật data-minutes trên tab Tập trung
    const focusTab = document.querySelector('#pomoModeTabs .pomo-mode-tab[data-mode="focus"]');
    if (focusTab) {
      focusTab.dataset.minutes = String(minutes);
    }

    // Cập nhật nhãn TẬP TRUNG (XXP) và đồng hồ trung tâm
    const badgeEl = document.getElementById("pomoModeBadge");
    if (badgeEl && isFocusModeActive()) {
      badgeEl.textContent = `TẬP TRUNG (${minutes}P)`;
    }

    const clockEl = document.getElementById("pomoClockText");
    if (clockEl && isFocusModeActive()) {
      clockEl.textContent = formatMMSS(seconds);
    }

    window.dispatchEvent(
      new CustomEvent("pomodoro:custom-minutes-changed", {
        detail: { minutes, seconds },
      })
    );
  }

  window.StudyPacingCustomMinutes = {
    MIN_MINUTES,
    MAX_MINUTES,
    clampMinutes,
    formatMMSS,
    isFocusModeActive,
    syncFocusMinutes,
  };
})();