(() => {
  const WARNING_THRESHOLD_SEC = 30; // Cảnh báo khi còn 30 giây cuối của giờ nghỉ
  let lastWarnedSignature = null;
  let bannerEl = null;

  // Xin quyền thông báo đẩy khi người dùng bắt đầu tương tác
  document.addEventListener(
    "click",
    () => {
      if ("Notification" in window && Notification.permission === "default") {
        Notification.requestPermission().catch(() => {});
      }
    },
    { once: true }
  );

  // Phát tiếng chuông nhắc nhẹ 2 nhịp bằng Web Audio API
  function playGentleBreakChime() {
    try {
      const AudioCtx = window.AudioContext || window.webkitAudioContext;
      if (!AudioCtx) return;
      const ctx = new AudioCtx();
      const notes = [587.33, 880]; // Nốt D5 -> A5 thanh thoát
      notes.forEach((freq, idx) => {
        const osc = ctx.createOscillator();
        const gain = ctx.createGain();
        osc.type = "sine";
        osc.frequency.setValueAtTime(freq, ctx.currentTime + idx * 0.18);
        gain.gain.setValueAtTime(0.001, ctx.currentTime + idx * 0.18);
        gain.gain.exponentialRampToValueAtTime(0.14, ctx.currentTime + idx * 0.18 + 0.03);
        gain.gain.exponentialRampToValueAtTime(0.0001, ctx.currentTime + idx * 0.18 + 0.45);
        osc.connect(gain);
        gain.connect(ctx.destination);
        osc.start(ctx.currentTime + idx * 0.18);
        osc.stop(ctx.currentTime + idx * 0.18 + 0.46);
      });
    } catch (e) {}
  }

  // Hiển thị thông báo hệ điều hành nếu đang chuyển sang tab khác
  function triggerSystemNotification(secondsLeft) {
    if ("Notification" in window && Notification.permission === "granted" && document.hidden) {
      try {
        new Notification("⏰ Sắp hết giờ nghỉ rồi!", {
          body: `Chỉ còn ${secondsLeft} giây nữa là quay lại phiên tập trung StudyPacing nhé.`,
          icon: "/static/logo.png",
          tag: "studypacing-break-warning",
        });
      } catch (e) {}
    }
  }

  // Tạo & hiển thị Banner cảnh báo ngay trên giao diện
  function showBreakWarningBanner(secondsLeft) {
    if (!bannerEl) {
      bannerEl = document.createElement("div");
      bannerEl.id = "breakEndingToast";
      bannerEl.style.cssText = `
        position: fixed;
        top: 76px;
        left: 50%;
        transform: translateX(-50%);
        z-index: 100005;
        background: linear-gradient(135deg, #fffbeb, #fef3c7);
        color: #92400e;
        border: 1.5px solid #f59e0b;
        border-radius: 999px;
        padding: 10px 18px;
        box-shadow: 0 10px 25px rgba(245, 158, 11, 0.25);
        display: flex;
        align-items: center;
        gap: 12px;
        font-size: 0.9rem;
        font-weight: 600;
        max-width: 92vw;
      `;
      document.body.appendChild(bannerEl);
    }

    bannerEl.innerHTML = `
      <span>⏰ Sắp hết giờ nghỉ! Còn <strong id="breakWarnSec">${secondsLeft}s</strong> nữa là vào phiên học tiếp theo.</span>
      <button type="button" id="btnCloseBreakWarn"
              style="border:none; background:#f59e0b; color:#fff; border-radius:999px; padding:3px 11px; font-size:0.78rem; font-weight:700; cursor:pointer;">
        Đã rõ
      </button>
    `;
    bannerEl.style.display = "flex";

    const closeBtn = document.getElementById("btnCloseBreakWarn");
    if (closeBtn) {
      closeBtn.onclick = () => {
        bannerEl.style.display = "none";
      };
    }
  }

  function hideBreakWarningBanner() {
    if (bannerEl) {
      bannerEl.style.display = "none";
    }
  }

  // Nhận diện trạng thái đồng hồ đang đếm ngược giờ nghỉ
  function inspectTimerState() {
    const mainEl = document.querySelector("main");
    if (!mainEl) return;

    const fullText = (mainEl.innerText || "").toLowerCase();
    // Kiểm tra xem đồng hồ có đang chạy (có nút Tạm dừng) và đang ở chế độ Nghỉ không
    const isRunning = Array.from(mainEl.querySelectorAll("button")).some((b) =>
      b.textContent.trim().toLowerCase().includes("tạm dừng")
    );
    const isBreakMode =
      fullText.includes("nghỉ ngắn") ||
      fullText.includes("nghỉ dài") ||
      fullText.includes("giờ nghỉ") ||
      fullText.includes("short break") ||
      fullText.includes("long break");

    if (!isRunning || !isBreakMode) {
      hideBreakWarningBanner();
      if (!isRunning) lastWarnedSignature = null;
      return;
    }

    // Tìm chuỗi thời gian MM:SS đang hiển thị trên màn hình
    const timeMatch = (mainEl.innerText || "").match(/\b(\d{1,2}):(\d{2})\b/);
    if (!timeMatch) return;

    const minutes = parseInt(timeMatch[1], 10);
    const seconds = parseInt(timeMatch[2], 10);
    const totalSecondsLeft = minutes * 60 + seconds;

    if (totalSecondsLeft > 0 && totalSecondsLeft <= WARNING_THRESHOLD_SEC) {
      // Cập nhật số giây đếm ngược trực tiếp nếu banner đang mở
      const secSpan = document.getElementById("breakWarnSec");
      if (secSpan) secSpan.textContent = `${totalSecondsLeft}s`;

      // Chỉ phát chuông & bật thông báo 1 lần duy nhất cho mỗi lượt nghỉ
      const sessionSignature = `break-${Math.floor(Date.now() / 60000)}`;
      if (lastWarnedSignature !== sessionSignature) {
        lastWarnedSignature = sessionSignature;
        playGentleBreakChime();
        showBreakWarningBanner(totalSecondsLeft);
        triggerSystemNotification(totalSecondsLeft);
      }
    } else if (totalSecondsLeft === 0 || totalSecondsLeft > WARNING_THRESHOLD_SEC) {
      hideBreakWarningBanner();
    }
  }

  setInterval(inspectTimerState, 1000);
})();