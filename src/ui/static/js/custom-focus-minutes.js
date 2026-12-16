(() => {
  const MIN_MINUTES = 1;
  const MAX_MINUTES = 180;

  window._customFocusMinutes = window._customFocusMinutes || null;
  window._customFocusSeconds = window._customFocusSeconds || null;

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

  function isTimerRunning() {
    if (window.pomodoroTimer && typeof window.pomodoroTimer.isRunning === "boolean") {
      return window.pomodoroTimer.isRunning;
    }
    const startBtn = document.getElementById("pomoBtnStart");
    if (!startBtn) return false;
    return Boolean(startBtn.disabled);
  }

  function applyMinutesToTimer(minutes, { forceClockSync = false, onlyIfAtStartBoundary = false } = {}) {
    const seconds = minutes * 60;
    window._customFocusMinutes = minutes;
    window._customFocusSeconds = seconds;

    const focusTab = document.querySelector('#pomoModeTabs .pomo-mode-tab[data-mode="focus"]');
    if (focusTab) {
      focusTab.dataset.minutes = String(minutes);
    }

    if (!isTimerRunning() || forceClockSync) {
      if (window.pomodoroTimer && typeof window.pomodoroTimer.setFocusMinutes === "function") {
        window.pomodoroTimer.setFocusMinutes(minutes);
      } else {
        document.dispatchEvent(
          new CustomEvent("pomodoro:set-focus-minutes", {
            detail: { minutes, seconds }
          })
        );
      }
    }

    const badgeEl = document.getElementById("pomoModeBadge");
    if (badgeEl && isFocusModeActive()) {
      badgeEl.textContent = `TẬP TRUNG (${minutes}P)`;
    }

    const clockEl = document.getElementById("pomoClockText");
    if (clockEl && isFocusModeActive() && (!isTimerRunning() || forceClockSync)) {
      const currentText = (clockEl.textContent || "").trim();
      if (!onlyIfAtStartBoundary || /^\d{1,3}:\d{2}$/.test(currentText)) {
        clockEl.textContent = formatMMSS(seconds);
      }
    }

    window.dispatchEvent(
      new CustomEvent("pomodoro:custom-minutes-changed", {
        detail: { minutes, seconds },
      })
    );
  }

  function handleCustomMinutesChange({ normalizeInput = true } = {}) {
    const input = document.getElementById("customFocusMinutesInput");
    if (!input || input.value.trim() === "") return;

    const validMinutes = clampMinutes(input.value);
    if (validMinutes === null) return;

    if (normalizeInput) {
      input.value = String(validMinutes);
    }
    applyMinutesToTimer(validMinutes, { forceClockSync: false, onlyIfAtStartBoundary: false });
  }

  function handleStartButtonSync() {
    const input = document.getElementById("customFocusMinutesInput");
    if (!input || input.value.trim() === "") return;
    if (!isFocusModeActive()) return;

    const validMinutes = clampMinutes(input.value);
    if (validMinutes === null) return;

    input.value = String(validMinutes);
    applyMinutesToTimer(validMinutes, { forceClockSync: true, onlyIfAtStartBoundary: false });
  }

  function handleModeTabSwitchSync() {
    if (!window._customFocusMinutes || !isFocusModeActive()) return;
    const validMinutes = clampMinutes(window._customFocusMinutes);
    if (validMinutes === null) return;
    applyMinutesToTimer(validMinutes, { forceClockSync: false, onlyIfAtStartBoundary: true });
  }

  document.addEventListener("DOMContentLoaded", () => {
    const input = document.getElementById("customFocusMinutesInput");
    if (input) {
      input.addEventListener("input", () => handleCustomMinutesChange({ normalizeInput: false }));
      input.addEventListener("change", () => handleCustomMinutesChange({ normalizeInput: true }));
      input.addEventListener("keydown", (event) => {
        if (event.key === "Enter") {
          event.preventDefault();
          handleCustomMinutesChange({ normalizeInput: true });
        }
      });
    }

    const startBtn = document.getElementById("pomoBtnStart");
    if (startBtn) {
      startBtn.addEventListener("click", handleStartButtonSync, true);
    }

    const resetBtn = document.getElementById("pomoBtnReset");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        setTimeout(handleModeTabSwitchSync, 30);
      });
    }

    document.addEventListener("click", (event) => {
      const tabBtn = event.target.closest("#pomoModeTabs .pomo-mode-tab");
      if (!tabBtn) return;
      setTimeout(handleModeTabSwitchSync, 50);
    });
  });
})();