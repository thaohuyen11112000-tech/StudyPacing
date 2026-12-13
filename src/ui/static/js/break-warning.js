(() => {
  const WARN_AT_SECONDS = 5; // Cảnh báo khi còn đúng 5 giây cuối
  let warnedKey = null;
  let bannerEl = null;

  // 1. Xin quyền thông báo đẩy ngay khi người dùng bấm nút bất kỳ trên trang
  function ensureNotificationPermission() {
    if (!("Notification" in window)) return;
    if (Notification.permission === "default") {
      Notification.requestPermission().catch(() => {});
    }
  }
  document.addEventListener("click", ensureNotificationPermission, true);

  // 2. Phát âm thanh nhắc nhẹ 2 nhịp bằng Web Audio API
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

  // 3. Bật Popup thông báo nổi đè lên MỌI tab / cửa sổ khác (Windows/Android/Mac)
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
          requireInteraction: true, // Giữ popup nổi trên màn hình mọi tab cho tới khi bấm
        });
        notif.onclick = () => {
          window.focus();
          notif.close();
        };
      } catch (e) {}
    }

    // Kèm hiệu ứng nhấp nháy tiêu đề tab trình duyệt để dễ nhìn thấy ngay
    const originalTitle = document.title;
    document.title = `⚠️ (${secondsLeft}s) Sắp hết giờ!`;
    setTimeout(() => {
      document.title = originalTitle;
    }, 6000);
  }

  // 4. Banner cảnh báo nổi ngay trong giao diện StudyPacing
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

  // 5. Quét đồng hồ mỗi 400ms để bắt chính xác khoảnh khắc <= 5 giây cuối
  function checkCountdown() {
    const mainEl = document.querySelector("main");
    if (!mainEl) return;

    const buttons = Array.from(mainEl.querySelectorAll("button"));
    const isRunning = buttons.some((b) =>
      b.textContent.trim().toLowerCase().includes("tạm dừng")
    );

    if (!isRunning) {
      hideInAppBanner();
      warnedKey = null;
      return;
    }

    const fullText = (mainEl.innerText || "").toLowerCase();
    const isBreak =
      fullText.includes("nghỉ") ||
      fullText.includes("break") ||
      fullText.includes("thư giãn");

    const match = (mainEl.innerText || "").match(/\b(\d{1,2}):(\d{2})\b/);
    if (!match) return;

    const totalSec = parseInt(match[1], 10) * 60 + parseInt(match[2], 10);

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
    } else if (totalSec === 0 || totalSec > WARN_AT_SECONDS) {
      hideInAppBanner();
    }
  }

  setInterval(checkCountdown, 400);
})();