(() => {
  const originalTitle = document.title;
  let titleBlinkTimer = null;
  let currentSecondsLeft = null;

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
let warningAudioCtx = null;

  function requestBreakNotificationPermission() {
    if (!("Notification" in window)) return;
    if (Notification.permission === "default") {
      Notification.requestPermission().catch(() => {});
    }
  }

  function showBreakTabNotification(secondsLeft) {
    if (!("Notification" in window)) return;
    if (Notification.permission !== "granted") return;
    const safeSec = Math.max(0, Math.floor(Number(secondsLeft) || 0));
    try {
      const notif = new Notification("StudyPacing — Sắp hết giờ nghỉ!", {
        body: `Còn ${safeSec} giây nữa là hết giờ nghỉ. Chuẩn bị quay lại phiên học nhé!`,
        icon: "/static/logo.png",
        tag: "studypacing-break-warning",
      });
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

  const WARN_AT_SECONDS = 15; // Cảnh báo khi giờ nghỉ còn 15 giây
  let warnedInCurrentBreak = false;

  function isBreakModeActive() {
    const activeTab = document.querySelector("#pomoModeTabs .pomo-mode-tab.active");
    if (!activeTab) return false;
    const mode = (activeTab.dataset.mode || "").toLowerCase();
    return mode === "short-break" || mode === "long-break" || mode.includes("break");
  }

  function readRemainingSeconds() {
    const clockEl = document.getElementById("pomoClockText");
    if (!clockEl) return null;
    const match = (clockEl.textContent || "").trim().match(/^(\d{1,3}):(\d{2})$/);
    if (!match) return null;
    return parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
  }

  document.addEventListener("DOMContentLoaded", () => {
    // Xin quyền Notification khi người dùng bấm Bắt đầu hoặc chọn tab Nghỉ
    document.addEventListener("click", (event) => {
      const btn = event.target.closest("button");
      if (!btn) return;
      const isControlBtn =
        btn.id === "pomoBtnStart" ||
        btn.id === "btn-apply-pacing-break" ||
        (btn.classList.contains("pomo-mode-tab") && (btn.dataset.mode || "").includes("break"));
      if (isControlBtn) {
        alertApi.requestBreakNotificationPermission();
      }
    });

    // Tắt nhấp nháy tiêu đề nếu người dùng quay lại tab và đã rời khỏi chế độ nghỉ
    document.addEventListener("visibilitychange", () => {
      if (!document.hidden && !isBreakModeActive()) {
        alertApi.stopTitleAlert();
      }
    });

    // Dừng cảnh báo khi phiên kết thúc hoặc bấm Đặt lại
    window.addEventListener("pomodoro:session-end", () => {
      warnedInCurrentBreak = false;
      alertApi.stopTitleAlert();
    });

    const resetBtn = document.getElementById("pomoBtnReset");
    if (resetBtn) {
      resetBtn.addEventListener("click", () => {
        warnedInCurrentBreak = false;
        alertApi.stopTitleAlert();
      });
    }

    // Kiểm tra đồng hồ mỗi giây khi đang ở chế độ nghỉ
    setInterval(() => {
      if (!isBreakModeActive()) {
        if (warnedInCurrentBreak) {
          warnedInCurrentBreak = false;
          alertApi.stopTitleAlert();
        }
        return;
      }

      const secLeft = readRemainingSeconds();
      if (secLeft === null) return;

      if (secLeft === 0) {
        warnedInCurrentBreak = false;
        alertApi.stopTitleAlert();
        return;
      }

      if (secLeft > WARN_AT_SECONDS) {
        warnedInCurrentBreak = false;
        return;
      }

      // Cập nhật số giây đếm ngược trên tiêu đề tab nếu đã bật cảnh báo
      if (warnedInCurrentBreak) {
        alertApi.updateTitleCountdown(secLeft);
        return;
      }

      // Kích hoạt cảnh báo 1 lần khi chạm ngưỡng <= 15s
      warnedInCurrentBreak = true;
      alertApi.playBreakWarningSound();
      alertApi.startTitleAlert(secLeft);
      if (document.hidden) {
        alertApi.showBreakTabNotification(secLeft);
      }
    }, 1000);
  });
})();