(() => {
  const isStandalone =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  if (isStandalone) {
    document.addEventListener("DOMContentLoaded", () => {
      document.querySelectorAll("[data-pwa-install-btn]").forEach((btn) => {
        btn.classList.add("d-none");
      });
    });
    return;
  }

  const ua = navigator.userAgent || "";
  const isIOS = /iPad|iPhone|iPod/.test(ua) || (navigator.platform === "MacIntel" && navigator.maxTouchPoints > 1);
  const isAndroid = /Android/i.test(ua);
  let deferredPrompt = null;

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
  });

  function triggerDirectDownload(url, filename) {
    const a = document.createElement("a");
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
  }

  function showIOSModal() {
    if (!document.getElementById("pwaIosModal")) {
      const modalHtml = `
        <div class="modal fade" id="pwaIosModal" tabindex="-1" aria-hidden="true">
          <div class="modal-dialog modal-dialog-centered">
            <div class="modal-content rounded-4 border-0 shadow">
              <div class="modal-header border-0 pb-1">
                <h5 class="modal-title fw-bold" style="color: #0f4c3a;">📲 Cài đặt trên iPhone / iPad</h5>
                <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Đóng"></button>
              </div>
              <div class="modal-body pt-2 small" style="line-height: 1.8; color: #1e293b;">
                <p class="text-muted mb-2">Apple không cho phép tải file cài đặt từ web. Bạn chỉ mất 5 giây để thêm vào màn hình chính:</p>
                <ol class="ps-3 mb-0">
                  <li>Mở web bằng trình duyệt <strong>Safari</strong>.</li>
                  <li>Bấm nút <strong>Chia sẻ (Share)</strong> (ô vuông mũi tên lên ⬆️ hoặc dấu <strong>...</strong> góc dưới).</li>
                  <li>Chọn <strong>Thêm vào MH chính (Add to Home Screen)</strong> ➔ bấm <strong>Thêm</strong>.</li>
                </ol>
              </div>
              <div class="modal-footer border-0 pt-1">
                <button type="button" class="btn btn-success w-100 rounded-pill fw-semibold" data-bs-dismiss="modal">Đã hiểu</button>
              </div>
            </div>
          </div>
        </div>
      `;
      document.body.insertAdjacentHTML("beforeend", modalHtml);
    }
    const modalEl = document.getElementById("pwaIosModal");
    if (modalEl && window.bootstrap) {
      new bootstrap.Modal(modalEl).show();
    }
  }

  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-pwa-install-btn]");
    if (!btn) return;

    if (isAndroid) {
      // Android: Bấm phát tải thẳng file StudyPacing.apk về máy ngay lập tức
      triggerDirectDownload("/download/StudyPacing.apk", "StudyPacing.apk");
    } else if (isIOS) {
      // iPhone/iPad: Hiện hướng dẫn Safari
      showIOSModal();
    } else if (deferredPrompt) {
      // Máy tính Windows: Bật hộp thoại cài đặt trực tiếp của Chrome/Edge
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      if (outcome === "accepted") {
        btn.classList.add("d-none");
      }
      deferredPrompt = null;
    } else {
      alert("Để cài đặt trên máy tính, bạn hãy bấm vào biểu tượng Cài đặt (hình màn hình có mũi tên tải xuống) ở góc phải thanh địa chỉ trình duyệt Chrome/Edge.");
    }
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    document.querySelectorAll("[data-pwa-install-btn]").forEach((btn) => {
      btn.classList.add("d-none");
    });
  });
})();