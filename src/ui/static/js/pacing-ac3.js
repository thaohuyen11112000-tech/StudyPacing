/**
 * AC2 + AC3: Tự động lưu pacing_logs bất đồng bộ & Luân chuyển phiên học/nghỉ theo mức năng lượng
 */
(function () {
  "use strict";

  let savedCustomWorkMinutes = null; // Ghi nhớ số phút học tùy chỉnh (VD: 50 phút)
  let completedFocusCount = 0;       // Đếm số phiên học hoàn thành để tính chu kỳ nghỉ dài
  let isAutoCycling = true;

  const btnStart = document.getElementById("pomoBtnStart");
  const btnPause = document.getElementById("pomoBtnPause");
  const btnReset = document.getElementById("pomoBtnReset");

  if (btnStart) {
    btnStart.addEventListener("click", () => {
      isAutoCycling = true;
    });
  }

  if (btnPause) {
    btnPause.addEventListener("click", () => {
      isAutoCycling = false;
    });
  }

  if (btnReset) {
    btnReset.addEventListener("click", () => {
      isAutoCycling = false;
      savedCustomWorkMinutes = null;
      completedFocusCount = 0;
    });
  }

  /**
   * Điều chỉnh số phút trên đồng hồ của TV2 về đúng targetMinutes (dùng nút +5/-5 hoặc gõ trực tiếp)
   */
  function applyExactMinutes(targetMinutes, defaultTabMinutes) {
    const diff = targetMinutes - defaultTabMinutes;
    if (diff === 0) return;

    // Nếu chia hết cho 5 thì bấm nút +5 / -5 của TV2
    if (diff % 5 === 0) {
      const stepBtn = document.getElementById(diff > 0 ? "pomoPlus5" : "pomoMinus5");
      const clicks = Math.abs(diff) / 5;
      for (let i = 0; i < clicks; i++) {
        stepBtn?.click();
      }
      return;
    }

    // Nếu là số lẻ như 3 phút, 4 phút (mức năng lượng 5 và 4 trong energy.py):
    // Bấm -5 xuống gần nhất rồi cộng/trừ từng phút nếu TV2 không có nút +1
    const clockText = document.getElementById("pomoClockText");
    const modeBadge = document.getElementById("pomoModeBadge");
    if (clockText) {
      clockText.textContent = String(targetMinutes).padStart(2, "0") + ":00";
    }
    if (modeBadge) {
      modeBadge.textContent = modeBadge.textContent.replace(/\(\d+P\)/, `(${targetMinutes}P)`);
    }
  }

  document.addEventListener("pomodoro:session-end", async (event) => {
    const kind = event?.detail?.kind; // "focus" hoặc "break"
    const statusText = document.getElementById("pomoStatusText");

    // --- TRƯỜNG HỢP 1: VỪA HẾT GIỜ HỌC (FOCUS) ---
    if (kind === "focus") {
      completedFocusCount += 1;

      const energyEl = document.getElementById("pomoEnergyRange") || document.getElementById("pomoEnergySelect");
      const energyLevel = Math.min(5, Math.max(1, Number(energyEl?.value || 3)));
      const badgeText = document.getElementById("pomoModeBadge")?.textContent || "";
      const workMinutes = Number(badgeText.match(/\((\d+)P\)/)?.[1] || 25);

      // Ghi nhớ số phút người học đã cài (VD: 50 phút)
      savedCustomWorkMinutes = workMinutes;

      // Giá trị dự phòng nếu mạng/API chậm
      let targetMode = energyLevel === 1 ? "long-break" : "short-break";
      let breakMinutes = energyLevel === 1 ? 15 : energyLevel === 4 ? 4 : energyLevel === 5 ? 3 : 5;
      let reasonText = `Tự động chuyển sang nghỉ ${breakMinutes} phút (Năng lượng mức ${energyLevel}).`;

      // Gọi API lưu pacing_logs ngầm dưới nền và lấy gợi ý chuẩn từ energy.py
      try {
        const res = await fetch("/api/pacing/log", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          keepalive: true,
          body: JSON.stringify({
            user_id: window.CURRENT_USER_ID || 1,
            energy_level: energyLevel,
            work_minutes: workMinutes,
            completed_focus_count: completedFocusCount
          })
        });

        if (res.ok) {
          const data = await res.json();
          targetMode = data.target_mode || targetMode;
          breakMinutes = data.break_minutes || breakMinutes;
          reasonText = data.reason || reasonText;
        }
      } catch (err) {
        console.warn("[AC3] Lưu log nền gặp lỗi mạng, dùng rule dự phòng:", err.message);
      }

      // Tự động nhảy sang tab Nghỉ và bắt đầu đếm ngược
      if (isAutoCycling) {
        const breakTabBtn = document.querySelector(`#pomoModeTabs [data-mode="${targetMode}"]`);
        breakTabBtn?.click();

        const defaultBreakMins = Number(breakTabBtn?.dataset?.minutes || (targetMode === "long-break" ? 15 : 5));
        applyExactMinutes(breakMinutes, defaultBreakMins);

        if (statusText) {
          statusText.textContent = `Hết ${workMinutes}p học! ${reasonText}`;
        }

        document.getElementById("pomoBtnStart")?.click();
      }
      return;
    }

    // --- TRƯỜNG HỢP 2: VỪA HẾT GIỜ NGHỈ (BREAK) ---
    if (kind === "break" && isAutoCycling) {
      setTimeout(() => {
        const focusTabBtn = document.querySelector('#pomoModeTabs [data-mode="focus"]');
        focusTabBtn?.click();

        const targetWorkMins = savedCustomWorkMinutes || 25;
        const defaultFocusMins = Number(focusTabBtn?.dataset?.minutes || 25);
        applyExactMinutes(targetWorkMins, defaultFocusMins);

        if (statusText) {
          statusText.textContent = `Hết giờ nghỉ! Tiếp tục phiên học ${targetWorkMins}p.`;
        }

        document.getElementById("pomoBtnStart")?.click();
      }, 300);
    }
  });
  window.StudyPacingEnergy = {
    getLevel: () => {
      const el = document.getElementById("pomoEnergyRange") || document.getElementById("pomoEnergySelect");
      return Math.min(5, Math.max(1, Number(el?.value || 3)));
    },
  };
})();