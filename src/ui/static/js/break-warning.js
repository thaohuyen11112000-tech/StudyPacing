(() => {
  const WARN_AT_SECONDS = 5;
  let warnedKey = null;
  let bannerEl = null;

  function ensureNotificationPermission() {
    if (!("Notification" in window)) return;
    if (Notification.permission === "default") {
      Notification.requestPermission().catch(() => {});
    }
  }
  document.addEventListener("click", ensureNotificationPermission, true);

  function playWarningBeep() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      [659.25, 880].forEach((freq, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(freq, ctx.currentTime + idx * 0.16);
        gain.gain.setValueAtTime(0.001, ctx.currentTime + idx * 0.16);
        gain.gain.exponentialRampToValueAtTime(0.18, ctx.currentTime + idx * 0.16 + 0.02);
        gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + idx * 0.16 + 0.35);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(ctx.currentTime + idx * 0.16);
        osc.stop(ctx.currentTime + idx * 0.16 + 0.36);
      });
    } catch (e) {}
  }

  function showCrossTabPopup(secondsLeft, isBreak) {
    const title = isBreak
      ? `⏰ Còn ${secondsLeft} giây nữa là hết giờ nghỉ!`
      : `⏰ Còn ${secondsLeft} giây nữa là hoàn thành phiên học!`;
    const body = isBreak
      ? "Chuẩn bị quay lại không gian tập trung StudyPacing nhé!"
      : "Sắp xong rồi, giữ nhịp tập trung thêm vài giây cuối!";

    if ("Notification" in window && Notification.permission === "granted") {
      try {
        const notif = new Notification(title, {
          body,
          icon: "/static/logo.png",
          badge: "/static/logo.png",
          tag: "studypacing-5s-popup",
          renotify: true,
          requireInteraction: true,
        });
        notif.onclick = () => {
          window.focus();
          notif.close();
        };
      } catch (e) {}
    }

    const originalTitle = document.title;
    document.title = `⚠️ (${secondsLeft}s) Sắp hết giờ!`;
    setTimeout(() => {
      document.title = originalTitle;
    }, 4500);
  }

  function showInAppBanner(secondsLeft, isBreak) {
    if (!bannerEl) {
      bannerEl = document.createElement("div");
      bannerEl.id = "fiveSecWarningBanner";
      bannerEl.style.cssText = `
        position: fixed;
        top: 20px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 100010;
        background: linear-gradient(135deg, #fef3c7, #fde68a);
        color: #78350f;
        border: 2px solid #f59e0b;
        border-radius: 999px;
        padding: 10px 20px;
        box-shadow: 0 12px 28px rgba(245, 158, 11, 0.35);
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 0.92rem;
        font-weight: 700;
        max-width: 92vw;
      `;
      document.body.appendChild(bannerEl);
    }

    const msg = isBreak
      ? `⏰ Còn <span id="warnSecNum">${secondsLeft}</span>s nữa là hết giờ nghỉ!`
      : `⏰ Còn <span id="warnSecNum">${secondsLeft}</span>s nữa là hết giờ học!`;

    bannerEl.innerHTML = `
      <span>${msg}</span>
      <button type="button" id="btnDismiss5sWarn"
              style="border:none; background:#d97706; color:#fff; border-radius:999px; padding:3px 12px; font-size:0.78rem; font-weight:700; cursor:pointer;">
        OK
      </button>
    `;
    bannerEl.style.display = "flex";

    const btn = document.getElementById("btnDismiss5sWarn");
    if (btn) btn.onclick = () => (bannerEl.style.display = "none");
  }

  function hideInAppBanner() {
    if (bannerEl) bannerEl.style.display = "none";
  }

  function isTimerActivelyRunning() {
    if (window.pomodoroTimer && typeof window.pomodoroTimer.isRunning === "boolean") {
      return window.pomodoroTimer.isRunning;
    }
    const statusEl = document.getElementById("pomoStatusText");
    return Boolean(statusEl && statusEl.textContent.toLowerCase().includes("đang đếm ngược"));
  }

  function checkCountdown() {
    const clockEl = document.getElementById("pomoClockText");
    if (!clockEl || !isTimerActivelyRunning()) {
      hideInAppBanner();
      warnedKey = null;
      return;
    }

    const match = (clockEl.textContent || "").trim().match(/^(\d{1,3}):(\d{2})$/);
    if (!match) return;

    const totalSec = parseInt(match[1], 10) * 60 + parseInt(match[2], 10);
    const activeTab = document.querySelector("#pomoModeTabs .pomo-mode-tab.active");
    const mode = (activeTab?.dataset.mode || "").toLowerCase();
    const isBreak = mode.includes("break");

    if (totalSec > 0 && totalSec <= WARN_AT_SECONDS) {
      const numEl = document.getElementById("warnSecNum");
      if (numEl) numEl.textContent = totalSec;

      const currentRunKey = `${isBreak ? "break" : "focus"}-${Math.floor(Date.now() / 15000)}`;
      if (warnedKey !== currentRunKey) {
        warnedKey = currentRunKey;
        playWarningBeep();
        showInAppBanner(totalSec, isBreak);
        showCrossTabPopup(totalSec, isBreak);
      }
    } else {
      hideInAppBanner();
      if (totalSec > WARN_AT_SECONDS) {
        warnedKey = null;
      }
    }
  }

  setInterval(checkCountdown, 500);
})();