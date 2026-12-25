(() => {
  const clockText = document.getElementById("pomoClockText");
  const modeBadge = document.getElementById("pomoModeBadge");
  const statusText = document.getElementById("pomoStatusText");
  const progressCircle = document.getElementById("pomoProgressCircle");
  const btnStart = document.getElementById("pomoBtnStart");
  const btnPause = document.getElementById("pomoBtnPause");
  const btnReset = document.getElementById("pomoBtnReset");
  const btnMinus5 = document.getElementById("pomoMinus5");
  const btnPlus5 = document.getElementById("pomoPlus5");
  const modeButtons = document.querySelectorAll("#pomoModeTabs [data-mode]");
  const energySelect = document.getElementById("pomoEnergySelect");

  if (!clockText || !btnStart || !btnPause || !btnReset) return;

  const CIRCUMFERENCE = 2 * Math.PI * 122;
  const MODE_NAMES = {
    "focus": "TẬP TRUNG",
    "short-break": "NGHỈ NGẮN",
    "long-break": "NGHỈ DÀI"
  };
  const STORAGE_KEY = "studypacing_pomodoro_timer_v1";

  let currentMode = "focus";
  let baseMinutes = 25;
  let totalSeconds = 25 * 60;
  let remainingSeconds = totalSeconds;
  let timerId = null;
  let targetEndTime = null;

  function formatTime(sec) {
    const safeSec = Math.max(0, Math.floor(sec));
    const m = Math.floor(safeSec / 60);
    const s = safeSec % 60;
    return String(m).padStart(2, "0") + ":" + String(s).padStart(2, "0");
  }

  function updateBadge() {
    if (!modeBadge) return;
    const mins = Math.round(totalSeconds / 60);
    modeBadge.textContent = `${MODE_NAMES[currentMode] || "TẬP TRUNG"} (${mins}P)`;
  }

  function updateDisplay() {
    clockText.textContent = formatTime(remainingSeconds);
    if (progressCircle) {
      const ratio = totalSeconds > 0 ? remainingSeconds / totalSeconds : 0;
      const offset = CIRCUMFERENCE * (1 - ratio);
      progressCircle.style.strokeDasharray = String(CIRCUMFERENCE);
      progressCircle.style.strokeDashoffset = String(offset);
    }
  }

  function persistState(statusOverride = null) {
    try {
      const isRunning = timerId !== null && targetEndTime !== null;
      const status =
        statusOverride !== null
          ? statusOverride
          : statusText
            ? statusText.textContent
            : "Sẵn sàng";

      localStorage.setItem(
        STORAGE_KEY,
        JSON.stringify({
          currentMode,
          baseMinutes,
          totalSeconds,
          remainingSeconds,
          isRunning,
          targetEndTime: isRunning ? targetEndTime : null,
          status,
          savedAt: Date.now()
        })
      );
    } catch (err) {
      // Bỏ qua nếu trình duyệt chặn localStorage
    }
  }

  function clearPersistedState() {
    try {
      localStorage.removeItem(STORAGE_KEY);
    } catch (err) {
      // Bỏ qua nếu trình duyệt chặn localStorage
    }
  }

  function syncRemainingFromClock() {
    if (targetEndTime === null) return remainingSeconds;
    remainingSeconds = Math.max(0, Math.ceil((targetEndTime - Date.now()) / 1000));
    return remainingSeconds;
  }

  function stopTimer({ syncClock = true, persist = true, status = null } = {}) {
    if (syncClock && targetEndTime !== null) {
      syncRemainingFromClock();
    }
    targetEndTime = null;
    if (timerId !== null) {
      clearInterval(timerId);
      timerId = null;
    }
    if (persist) {
      persistState(status);
    }
  }

  function setActiveModeTab(mode) {
    modeButtons.forEach((button) => {
      button.classList.toggle("active", button.dataset.mode === mode);
    });
  }

  function startCountdownInterval() {
    if (timerId !== null) return;
    timerId = setInterval(tickCountdown, 1000);
  }

  function switchMode(mode, minutes) {
    stopTimer({ syncClock: false, persist: false });
    currentMode = mode;
    baseMinutes = minutes;
    totalSeconds = minutes * 60;
    remainingSeconds = totalSeconds;
    setActiveModeTab(mode);
    updateBadge();
    if (statusText) statusText.textContent = "Sẵn sàng";
    updateDisplay();
    persistState("Sẵn sàng");
  }

  function setFocusMinutes(minutes, { forceIfNotRunning = true } = {}) {
    const parsed = Number(minutes);
    if (!Number.isFinite(parsed) || parsed < 1 || parsed > 180) return;
    const mins = Math.floor(parsed);
    if (currentMode !== "focus") return;
    if (timerId !== null && !forceIfNotRunning) return;

    stopTimer({ syncClock: false, persist: false });
    baseMinutes = mins;
    totalSeconds = mins * 60;
    remainingSeconds = totalSeconds;
    updateBadge();
    updateDisplay();
    persistState(statusText ? statusText.textContent : "Sẵn sàng");
  }

  function adjustMinutes(delta) {
    if (timerId !== null) return;
    const currentMins = Math.round(totalSeconds / 60);
    const nextMins = Math.min(180, Math.max(1, currentMins + delta));
    baseMinutes = nextMins;
    totalSeconds = nextMins * 60;
    remainingSeconds = totalSeconds;
    updateBadge();
    updateDisplay();
    persistState(statusText ? statusText.textContent : "Sẵn sàng");
  }

  window.pomodoroTimer = {
    get isRunning() {
      return timerId !== null;
    },
    get currentMode() {
      return currentMode;
    },
    setFocusMinutes(mins) {
      setFocusMinutes(mins, { forceIfNotRunning: true });
    }
  };

  document.addEventListener("pomodoro:set-focus-minutes", (event) => {
    const mins = Number(event.detail && event.detail.minutes);
    if (Number.isFinite(mins) && mins >= 1 && mins <= 180) {
      setFocusMinutes(mins, { forceIfNotRunning: true });
    }
  });

  document.addEventListener("pacing:apply-break", (event) => {
    const minutes = Number(event.detail && event.detail.minutes);
    if (!Number.isFinite(minutes) || minutes < 1) return;

    const mode = minutes >= 15 ? "long-break" : "short-break";
    setActiveModeTab(mode);
    switchMode(mode, minutes);
  });

  async function handleSessionComplete() {
    stopTimer({ syncClock: false, persist: false });
    remainingSeconds = 0;
    updateDisplay();
    clearPersistedState();

    const kind = currentMode === "focus" ? "focus" : "break";
    document.dispatchEvent(
      new CustomEvent("pomodoro:session-end", { detail: { kind }, bubbles: true })
    );

    if (currentMode === "focus") {
      if (statusText) statusText.textContent = "Hoàn thành phiên học!";
      const studiedMinutes = Math.max(1, Math.round(totalSeconds / 60));
      const energyLevel = energySelect ? Number(energySelect.value) : 3;
      const taskSelect = document.getElementById("pomoTaskSelect");
      const selectedTaskId = taskSelect && taskSelect.value ? Number(taskSelect.value) : null;

      try {
        const response = await fetch("/api/sessions", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            task_id: selectedTaskId,
            duration_minutes: studiedMinutes,
            energy_level: energyLevel,
            break_minutes: window.pacingBreakMinutes || 5
          })
        });
        if (!response.ok) {
          const error = await response.json();
          throw new Error(error.detail || `HTTP ${response.status}`);
        }
      } catch (err) {
        console.error("Không thể lưu phiên học:", err);
        if (statusText) statusText.textContent = "Không lưu được phiên học. Vui lòng kiểm tra kết nối và tải lại trang.";
        return;
      }

      document.dispatchEvent(new CustomEvent("session-completed"));
    } else {
      if (statusText) statusText.textContent = "Hết giờ nghỉ! Sẵn sàng học tiếp.";
    }
  }

  function tickCountdown() {
    if (timerId === null || targetEndTime === null) return;
    syncRemainingFromClock();
    updateDisplay();
    persistState("Đang đếm ngược...");
    if (remainingSeconds <= 0) {
      handleSessionComplete();
    }
  }

  btnStart.addEventListener("click", () => {
    if (timerId !== null) return;
    if (remainingSeconds <= 0) remainingSeconds = totalSeconds;
    targetEndTime = Date.now() + remainingSeconds * 1000;
    if (statusText) statusText.textContent = "Đang đếm ngược...";
    updateDisplay();
    startCountdownInterval();
    persistState("Đang đếm ngược...");
  });

  btnPause.addEventListener("click", () => {
    if (timerId === null) return;
    stopTimer({ syncClock: true, persist: false });
    updateDisplay();
    if (statusText) statusText.textContent = "Đã tạm dừng";
    persistState("Đã tạm dừng");
  });

  btnReset.addEventListener("click", () => {
    stopTimer({ syncClock: false, persist: false });
    totalSeconds = baseMinutes * 60;
    remainingSeconds = totalSeconds;
    updateBadge();
    if (statusText) statusText.textContent = "Sẵn sàng";
    updateDisplay();
    clearPersistedState();
  });

  document.addEventListener("visibilitychange", () => {
    if (!document.hidden && timerId !== null) {
      tickCountdown();
    }
  });

  window.addEventListener("pagehide", () => {
    if (timerId !== null) {
      syncRemainingFromClock();
      persistState("Đang đếm ngược...");
    } else {
      persistState();
    }
  });

  if (btnMinus5) btnMinus5.addEventListener("click", () => adjustMinutes(-5));
  if (btnPlus5) btnPlus5.addEventListener("click", () => adjustMinutes(5));

  modeButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
      const mode = btn.dataset.mode || "focus";
      const mins = Number(btn.dataset.minutes) || 25;
      setActiveModeTab(mode);
      switchMode(mode, mins);
    });
  });

  function restoreState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return false;
      const saved = JSON.parse(raw);
      if (!saved || typeof saved.remainingSeconds !== "number") return false;

      currentMode = MODE_NAMES[saved.currentMode] ? saved.currentMode : "focus";
      baseMinutes = Number.isFinite(Number(saved.baseMinutes)) ? Number(saved.baseMinutes) : 25;
      totalSeconds = Number.isFinite(Number(saved.totalSeconds)) ? Number(saved.totalSeconds) : baseMinutes * 60;
      remainingSeconds = Math.max(0, Math.min(totalSeconds, saved.remainingSeconds));

      setActiveModeTab(currentMode);
      updateBadge();

      if (saved.isRunning && typeof saved.targetEndTime === "number") {
        targetEndTime = saved.targetEndTime;
        syncRemainingFromClock();
        updateDisplay();
        if (remainingSeconds <= 0) {
          handleSessionComplete();
          return true;
        }
        if (statusText) statusText.textContent = "Đang đếm ngược...";
        startCountdownInterval();
        persistState("Đang đếm ngược...");
        return true;
      }

      if (statusText && typeof saved.status === "string") {
        statusText.textContent = saved.status;
      }
      updateDisplay();
      return true;
    } catch (err) {
      return false;
    }
  }

  if (!restoreState()) {
    updateBadge();
    updateDisplay();
  }
})();