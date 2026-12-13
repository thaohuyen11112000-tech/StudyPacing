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

  function showInstallGuideModal(platform) {
    const existing = document.getElementById("pwaUnifiedModal");
    if (existing) existing.remove();

    const isApple = platform === "ios";
    const title = isApple ? "📲 Cài đặt trên iPhone / iPad" : "📲 Cài đặt StudyPacing trên Máy tính";
    const bodyHtml = isApple
      ? `<p class="text-muted mb-2">Apple không cho phép tải file cài đặt từ ngoài App Store. Bạn chỉ mất 5 giây để thêm vào màn hình chính:</p>
         <ol class="ps-3 mb-0">
           <li>Mở web bằng trình duyệt <strong>Safari</strong>.</li>
           <li>Bấm nút <strong>Chia sẻ (Share)</strong> (ô vuông mũi tên lên ⬆️ hoặc dấu <strong>...</strong> góc dưới).</li>
           <li>Chọn <strong>Thêm vào MH chính (Add to Home Screen)</strong> ➔ bấm <strong>Thêm</strong>.</li>
         </ol>`
      : `<p class="text-muted mb-2">Cài đặt hoặc mở ứng dụng <strong>StudyPacing</strong> trên màn hình Desktop trong 1 cú click:</p>
         <ol class="ps-3 mb-0">
           <li>Nhìn sang góc phải thanh địa chỉ trình duyệt (Chrome hoặc Edge), bấm vào biểu tượng <strong>Cài đặt StudyPacing</strong> (hoặc nút <strong>Mở trong ứng dụng</strong> nếu đã cài sẵn).</li>
           <li>Hoặc bấm dấu <strong>ba chấm (⋮)</strong> góc trên bên phải ➔ <strong>Truyền, lưu và chia sẻ</strong> ➔ <strong>Cài đặt trang dưới dạng ứng dụng</strong>.</li>
         </ol>`;

    const modalHtml = `
      <div class="modal fade" id="pwaUnifiedModal" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content rounded-4 border-0 shadow-lg">
            <div class="modal-header border-0 pb-1">
              <h5 class="modal-title fw-bold" style="color: #0f4c3a;">${title}</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Đóng"></button>
            </div>
            <div class="modal-body pt-2 small" style="line-height: 1.8; color: #1e293b;">
              ${bodyHtml}
            </div>
            <div class="modal-footer border-0 pt-1">
              <button type="button" class="btn btn-success w-100 rounded-pill fw-semibold" data-bs-dismiss="modal">Đã hiểu</button>
            </div>
          </div>
        </div>
      </div>
    `;
    document.body.insertAdjacentHTML("beforeend", modalHtml);
    const modalEl = document.getElementById("pwaUnifiedModal");
    if (modalEl && window.bootstrap) {
      new bootstrap.Modal(modalEl).show();
    }
  }

  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-pwa-install-btn]");
    if (!btn) return;
    e.preventDefault();

    if (isAndroid) {
      triggerDirectDownload("/download/StudyPacing.apk", "StudyPacing.apk");
    } else if (isIOS) {
      showInstallGuideModal("ios");
    } else if (deferredPrompt) {
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      if (outcome === "accepted") {
        btn.classList.add("d-none");
      }
      deferredPrompt = null;
    } else {
      showInstallGuideModal("desktop");
    }
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    document.querySelectorAll("[data-pwa-install-btn]").forEach((btn) => {
      btn.classList.add("d-none");
    });
  });
})();