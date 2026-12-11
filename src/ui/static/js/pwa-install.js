(() => {
  const isStandalone =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  // Nếu đang mở từ App đã cài ngoài màn hình chính thì mới ẩn nút cài đặt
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

  function createInstallGuideModal() {
    if (document.getElementById("pwaGuideModal")) return;

    let guideSteps = "";
    if (isIOS) {
      guideSteps = `
        <div class="alert alert-warning py-2 small mb-2">
          <strong>Lưu ý trên iPhone/iPad:</strong> Apple chỉ cho phép cài App từ trình duyệt <strong>Safari</strong>.
        </div>
        <ol class="ps-3 mb-0 small" style="line-height: 1.8; color: #1e293b;">
          <li>Mở link <strong>studypacing.onrender.com</strong> bằng trình duyệt <strong>Safari</strong> (nếu đang mở trong Zalo, Messenger hoặc Cốc Cốc).</li>
          <li>Bấm nút <strong>Chia sẻ (Share)</strong> (biểu tượng ô vuông mũi tên lên ⬆️, hoặc bấm dấu <strong>...</strong> ở góc dưới thanh địa chỉ).</li>
          <li>Cuộn xuống chọn <strong>Thêm vào MH chính (Add to Home Screen)</strong> ➔ bấm <strong>Thêm</strong>.</li>
        </ol>
      `;
    } else if (isAndroid) {
      guideSteps = `
        <ol class="ps-3 mb-0 small" style="line-height: 1.8; color: #1e293b;">
          <li>Mở trang web bằng trình duyệt <strong>Chrome</strong>.</li>
          <li>Bấm vào biểu tượng <strong>ba chấm (⋮)</strong> ở góc trên bên phải màn hình.</li>
          <li>Chọn <strong>Cài đặt ứng dụng (Install app)</strong> hoặc <strong>Thêm vào màn hình chính</strong>.</li>
        </ol>
      `;
    } else {
      guideSteps = `
        <ol class="ps-3 mb-0 small" style="line-height: 1.8; color: #1e293b;">
          <li>Mở trang web bằng <strong>Google Chrome</strong> hoặc <strong>Microsoft Edge</strong>.</li>
          <li>Nhìn sang góc phải của thanh địa chỉ URL, bấm vào biểu tượng <strong>Cài đặt StudyPacing</strong> (hình màn hình có mũi tên tải xuống).</li>
          <li>Hoặc bấm dấu <strong>ba chấm (⋮)</strong> góc trên bên phải ➔ <strong>Truyền, lưu và chia sẻ</strong> ➔ <strong>Cài đặt trang dưới dạng ứng dụng</strong>.</li>
        </ol>
      `;
    }

    const modalHtml = `
      <div class="modal fade" id="pwaGuideModal" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content rounded-4 border-0 shadow">
            <div class="modal-header border-0 pb-0">
              <h5 class="modal-title fw-bold" style="color: #0f4c3a;">Cài đặt ứng dụng StudyPacing</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Đóng"></button>
            </div>
            <div class="modal-body pt-2">
              <p class="text-muted small mb-2">
                Đưa <strong>StudyPacing</strong> ra màn hình chính để mở nhanh và dùng toàn màn hình như ứng dụng độc lập:
              </p>
              ${guideSteps}
            </div>
            <div class="modal-footer border-0 pt-0">
              <button type="button" class="btn btn-success w-100 rounded-pill fw-semibold" data-bs-dismiss="modal">
                Đã hiểu
              </button>
            </div>
          </div>
        </div>
      </div>
    `;
    document.body.insertAdjacentHTML("beforeend", modalHtml);
  }

  window.addEventListener("beforeinstallprompt", (e) => {
    e.preventDefault();
    deferredPrompt = e;
  });

  document.addEventListener("click", async (e) => {
    const btn = e.target.closest("[data-pwa-install-btn]");
    if (!btn) return;

    if (deferredPrompt) {
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      if (outcome === "accepted") {
        btn.classList.add("d-none");
      }
      deferredPrompt = null;
    } else {
      createInstallGuideModal();
      const modalEl = document.getElementById("pwaGuideModal");
      if (modalEl && window.bootstrap) {
        new bootstrap.Modal(modalEl).show();
      }
    }
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    document.querySelectorAll("[data-pwa-install-btn]").forEach((btn) => {
      btn.classList.add("d-none");
    });
  });
})();