document.addEventListener("DOMContentLoaded", () => {
  const mainEl = document.querySelector("main");
  const pomodoroBox = mainEl
    ? Array.from(mainEl.children).find(
        (el) =>
          !["STYLE", "SCRIPT", "LINK"].includes(el.tagName) &&
          el.id !== "daily-goal" &&
          el.id !== "task-section"
      )
    : null;

  // =========================================================================
  // 1. TỰ ĐỘNG THÊM NÚT "▶ Học" VÀO CỘT THAO TÁC CỦA BẢNG BÀI TẬP
  // =========================================================================
  const taskBody = document.getElementById("task-body");

  const startTaskPomodoro = (taskId, taskTitle) => {
    if (!pomodoroBox) return;

    // Tìm dropdown chọn bài tập trong khung Pomodoro và chọn đúng task
    const taskSelect = pomodoroBox.querySelector("select");
    if (taskSelect) {
      let matched = false;
      for (const opt of taskSelect.options) {
        if (
          (taskId && String(opt.value) === String(taskId)) ||
          opt.text.trim().includes(taskTitle.trim())
        ) {
          taskSelect.value = opt.value;
          taskSelect.dispatchEvent(new Event("change", { bubbles: true }));
          matched = true;
          break;
        }
      }
      // Nếu dropdown chưa kịp cập nhật option mới, tạo tạm option để chọn ngay
      if (!matched && taskId) {
        const tempOpt = new Option(taskTitle, taskId, true, true);
        taskSelect.add(tempOpt);
        taskSelect.dispatchEvent(new Event("change", { bubbles: true }));
      }
    }

    // Tự động bấm nút "Bắt đầu" (kích hoạt luôn chế độ tràn màn hình)
    const startBtn = Array.from(pomodoroBox.querySelectorAll("button")).find((b) =>
      b.textContent.trim().toLowerCase().includes("bắt đầu")
    );
    if (startBtn) {
      startBtn.click();
    }
  };

  const injectQuickStartButtons = () => {
    if (!taskBody) return;
    const rows = taskBody.querySelectorAll("tr");
    rows.forEach((tr) => {
      const cells = tr.querySelectorAll("td");
      if (cells.length < 7) return; // Bỏ qua dòng thông báo "Đang tải..." hoặc "Chưa có bài tập"

      const actionCell = cells[cells.length - 1];
      if (actionCell.querySelector(".btn-quick-study")) return;

      const titleText = cells[1].textContent.trim();
      const checkbox = tr.querySelector('input[type="checkbox"]');
      const editBtn = actionCell.querySelector("button, a");
      const taskId =
        tr.dataset.id ||
        tr.dataset.taskId ||
        checkbox?.dataset.id ||
        editBtn?.dataset.id ||
        "";

      const quickBtn = document.createElement("button");
      quickBtn.type = "button";
      quickBtn.className = "btn btn-sm rounded-pill me-1 btn-quick-study";
      quickBtn.style.cssText =
        "background: linear-gradient(135deg, #10b981, #059669); color: #fff; border: none; font-size: 12px; font-weight: 600; padding: 3px 10px;";
      quickBtn.innerHTML = "▶ Học";
      quickBtn.title = "Bắt đầu phiên Pomodoro ngay với bài tập này";

      quickBtn.addEventListener("click", (e) => {
        e.stopPropagation();
        startTaskPomodoro(taskId, titleText);
      });

      actionCell.prepend(quickBtn);
    });
  };

  if (taskBody) {
    injectQuickStartButtons();
    const observer = new MutationObserver(injectQuickStartButtons);
    observer.observe(taskBody, { childList: true, subtree: true });
  }

  // =========================================================================
  // 2. GHI CHÚ NHANH "BÃI ĐỖ Ý TƯỞNG" (QUICK SCRATCHPAD)
  // =========================================================================
  const SCRATCHPAD_KEY = "studypacing_quick_scratchpad";

  const scratchpadHTML = `
    <button type="button" id="btnToggleScratchpad" title="Ghi nhanh ý tưởng chợt nảy ra để không bị xao nhãng">
      📝 Ghi chú nhanh
    </button>
    <div id="scratchpadPanel" class="shadow-lg">
      <div class="d-flex justify-content-between align-items-center mb-2">
        <strong style="font-size: 0.9rem; color: #0f4c3a;">📝 Bãi đỗ ý tưởng</strong>
        <div class="d-flex gap-1">
          <button type="button" id="btnClearScratchpad" class="btn btn-sm btn-outline-danger py-0 px-2" style="font-size: 11px;">Xóa hết</button>
          <button type="button" id="btnCloseScratchpad" class="btn btn-sm btn-light py-0 px-2" style="font-size: 12px;">✕</button>
        </div>
      </div>
      <p class="text-muted mb-2" style="font-size: 11.5px; line-height: 1.35;">
        Ghi nhanh việc vặt chợt nhớ ra tại đây để tiếp tục tập trung, hết giờ xem lại:
      </p>
      <textarea id="scratchpadTextarea" rows="5" class="form-control form-control-sm"
        placeholder="- Nhắn tin cho nhóm trưởng&#10;- Tìm tài liệu chương 4&#10;- Mua nước uống..."></textarea>
      <div class="text-end mt-1">
        <small id="scratchpadSavedStatus" class="text-success" style="font-size: 11px;">✓ Tự động lưu</small>
      </div>
    </div>
  `;
  document.body.insertAdjacentHTML("beforeend", scratchpadHTML);

  const btnToggleScratchpad = document.getElementById("btnToggleScratchpad");
  const scratchpadPanel = document.getElementById("scratchpadPanel");
  const scratchpadTextarea = document.getElementById("scratchpadTextarea");
  const btnCloseScratchpad = document.getElementById("btnCloseScratchpad");
  const btnClearScratchpad = document.getElementById("btnClearScratchpad");

  // Khôi phục nội dung đã lưu
  scratchpadTextarea.value = localStorage.getItem(SCRATCHPAD_KEY) || "";

  scratchpadTextarea.addEventListener("input", () => {
    localStorage.setItem(SCRATCHPAD_KEY, scratchpadTextarea.value);
  });

  btnToggleScratchpad.addEventListener("click", () => {
    const isOpen = scratchpadPanel.style.display === "block";
    scratchpadPanel.style.display = isOpen ? "none" : "block";
    if (!isOpen) scratchpadTextarea.focus();
  });

  btnCloseScratchpad.addEventListener("click", () => {
    scratchpadPanel.style.display = "none";
  });

  btnClearScratchpad.addEventListener("click", () => {
    scratchpadTextarea.value = "";
    localStorage.removeItem(SCRATCHPAD_KEY);
  });

  // =========================================================================
  // 3. NHẠC NỀN TẬP TRUNG QUA LINK YOUTUBE
  // =========================================================================
  const extractYouTubeId = (url) => {
    if (!url) return null;
    const regExp =
      /(?:youtube\.com\/(?:[^\/]+\/.+\/|(?:v|e(?:mbed)?|shorts|live)\/|.*[?&]v=)|youtu\.be\/)([^"&?\/\s]{11})/;
    const match = url.trim().match(regExp);
    return match ? match[1] : null;
  };

  if (pomodoroBox) {
    const ytWidget = document.createElement("div");
    ytWidget.id = "ytFocusMusicBar";
    ytWidget.innerHTML = `
      <div class="yt-bar-inner">
        <span class="yt-label">🎵 Nhạc nền YouTube:</span>
        <input type="text" id="ytLinkInput" placeholder="Dán link YouTube (Lo-fi, tiếng mưa...)" />
        <button type="button" id="btnPlayYt">Phát</button>
        <button type="button" id="btnStopYt" style="display:none;">Tắt nhạc</button>
      </div>
      <div id="ytPlayerWrapper" style="display:none;">
        <iframe id="ytIframe" width="280" height="72" src="" title="YouTube focus audio"
          frameborder="0" allow="autoplay; encrypted-media" allowfullscreen></iframe>
      </div>
    `;
    pomodoroBox.appendChild(ytWidget);

    const ytLinkInput = document.getElementById("ytLinkInput");
    const btnPlayYt = document.getElementById("btnPlayYt");
    const btnStopYt = document.getElementById("btnStopYt");
    const ytPlayerWrapper = document.getElementById("ytPlayerWrapper");
    const ytIframe = document.getElementById("ytIframe");

    btnPlayYt.addEventListener("click", () => {
      const videoId = extractYouTubeId(ytLinkInput.value);
      if (!videoId) {
        alert("Link YouTube chưa đúng định dạng. Bạn hãy copy đường dẫn video YouTube và dán vào nhé!");
        return;
      }
      ytIframe.src = `https://www.youtube.com/embed/${videoId}?autoplay=1&loop=1&playlist=${videoId}`;
      ytPlayerWrapper.style.display = "block";
      btnStopYt.style.display = "inline-block";
    });

    btnStopYt.addEventListener("click", () => {
      ytIframe.src = "";
      ytPlayerWrapper.style.display = "none";
      btnStopYt.style.display = "none";
    });
  }
});