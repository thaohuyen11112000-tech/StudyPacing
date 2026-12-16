(() => {
  const originalTitle = document.title;
  let titleBlinkTimer = null;
  let currentSecondsLeft = null;
  let warningAudioCtx = null;

  function renderAlertTitle(secondsLeft) {
    const safeSec = Math.max(0, Math.floor(Number(secondsLeft) || 0));
    const toggle = Math.floor(Date.now() / 1000) % 2 === 0;
    document.title = toggle
      ? `⏳ Còn ${safeSec}s hết giờ nghỉ! - StudyPacing`
      : `🔔 Sắp hết giờ nghỉ - ${originalTitle}`;
  }

  function startTitleAlert(secondsLeft) {
    stopTitleAlert();
    currentSecondsLeft = secondsLeft;
    renderAlertTitle(currentSecondsLeft);
    titleBlinkTimer = setInterval(() => {
      renderAlertTitle(currentSecondsLeft);
    }, 1000);
  }

  function updateTitleCountdown(secondsLeft) {
    currentSecondsLeft = secondsLeft;
    if (titleBlinkTimer) {
      renderAlertTitle(currentSecondsLeft);
    }
  }

  function stopTitleAlert() {
    if (titleBlinkTimer) {
      clearInterval(titleBlinkTimer);
      titleBlinkTimer = null;
    }
    currentSecondsLeft = null;
    document.title = originalTitle;
  }

  function requestBreakNotificationPermission() {
    if (!("Notification" in window)) return;
    if (Notification.permission === "default") {
      Notification.requestPermission().catch(() => {});
    }
  }

  function showBreakTabNotification(secondsLeft) {
    if (!("Notification" in window) || Notification.permission !== "granted") return;
    const safeSec = Math.max(0, Math.floor(Number(secondsLeft) || 0));
    const options = {
      body: `Còn ${safeSec} giây nữa là hết giờ nghỉ. Chuẩn bị quay lại phiên học nhé!`,
      icon: "/static/logo.png",
      tag: "studypacing-break-warning",
    };

    try {
      const notif = new Notification("StudyPacing — Sắp hết giờ nghỉ!", options);
      setTimeout(() => {
        try {
          notif.close();
        } catch (_) {}
      }, 6000);
    } catch (_) {}
  }

  function isBellMutedByUI() {
    const bellToggle = document.getElementById("toggle-bell-sound");
    return Boolean(bellToggle && !bellToggle.checked);
  }

  function playBreakWarningSound() {
    if (isBellMutedByUI()) return;
    try {
      if (typeof window.playPomodoroChime === "function") {
        window.playPomodoroChime();
        return;
      }
      if (window.pomodoroSound && typeof window.pomodoroSound.playChime === "function") {
        window.pomodoroSound.playChime();
        return;
      }

      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      if (!warningAudioCtx) {
        warningAudioCtx = new AudioCtx();
      }
      if (warningAudioCtx.state === "suspended") {
        warningAudioCtx.resume().catch(() => {});
      }

      const now = warningAudioCtx.currentTime;
      [0, 0.22].forEach((offset) => {
        const osc = warningAudioCtx.createOscillator();
        const gain = warningAudioCtx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(880, now + offset);
        gain.gain.setValueAtTime(0.12, now + offset);
        gain.gain.exponentialRampToValueAtTime(0.0001, now + offset + 0.16);
        osc.connect(gain);
        gain.connect(warningAudioCtx.destination);
        osc.start(now + offset);
        osc.stop(now + offset + 0.17);
      });
    } catch (_) {}
  }

  window.StudyPacingBreakAlert = {
    originalTitle,
    startTitleAlert,
    updateTitleCountdown,
    stopTitleAlert,
    requestBreakNotificationPermission,
    showBreakTabNotification,
    playBreakWarningSound,
  };
})();

(() => {
  const alertApi = window.StudyPacingBreakAlert;
  if (!alertApi) return;

  const WARN_AT_SECONDS = 5;
  let warnedInCurrentBreak = false;

  function isBreakModeActive() {
    const activeTab = document.querySelector("#pomoModeTabs .pomo-mode-tab.active");
    if (!activeTab) return false;
    const mode = (activeTab.dataset.mode || "").toLowerCase();
    return mode === "short-break" || mode === "long-break" || mode.includes("break");
  }

  function isTimerActivelyRunning() {
    if (window.pomodoroTimer && typeof window.pomodoroTimer.isRunning === "boolean") {
      return window.pomodoroTimer.isRunning;
    }
    const statusEl = document.getElementById("pomoStatusText");
    return Boolean(statusEl && statusEl.textContent.toLowerCase().includes("đang đếm ngược"));
  }

  function readRemainingSeconds() {
    const clockEl = document.getElementById("pomoClockText");
    if (!clockEl) return null;
    const match = (clockEl.textContent || "").trim().match(/^(\d{1,3}):(\d{2})$/);
    if (!match) return null;
    return parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
  }

  function resetBreakWarningState() {
    warnedInCurrentBreak = false;
    alertApi.stopTitleAlert();
  }

  document.addEventListener("DOMContentLoaded", () => {
    const existingHint = document.getElementById("breakNotifPermissionHint");
    if (existingHint) existingHint.remove();

    document.addEventListener("click", (event) => {
      const btn = event.target.closest("button");
      if (!btn) return;

      const isModeTab = btn.classList.contains("pomo-mode-tab");
      const isBreakTab = isModeTab && (btn.dataset.mode || "").toLowerCase().includes("break");
      const isControlBtn =
        btn.id === "pomoBtnStart" ||
        btn.id === "btn-apply-pacing-break" ||
        isBreakTab;

      if (isModeTab) {
        resetBreakWarningState();
      }

      if (isControlBtn) {
        alertApi.requestBreakNotificationPermission();
      }
    });

    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && !isBreakModeActive()) {
        alertApi.stopTitleAlert();
      }
    });

    window.addEventListener("pomodoro:session-end", () => {
      resetBreakWarningState();
    });

    const resetBtn = document.getElementById("pomoBtnReset");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        resetBreakWarningState();
      });
    }

    setInterval(() => {
      if (!isBreakModeActive() || !isTimerActivelyRunning()) {
        if (warnedInCurrentBreak) {
          resetBreakWarningState();
        }
        return;
      }

      const secLeft = readRemainingSeconds();
      if (secLeft === null) return;

      if (secLeft === 0 || secLeft > WARN_AT_SECONDS) {
        resetBreakWarningState();
        return;
      }

      if (warnedInCurrentBreak) {
        alertApi.updateTitleCountdown(secLeft);
        return;
      }

      warnedInCurrentBreak = true;
      alertApi.playBreakWarningSound();
      alertApi.startTitleAlert(secLeft);
      if (document.hidden) {
        alertApi.showBreakTabNotification(secLeft);
      }
    }, 1000);
  });
})();