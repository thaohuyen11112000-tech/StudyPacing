(() => {
  // Điền link Google Drive / GitHub Releases của file StudyPacing.apk vào đây (nếu muốn gắn nút tải trực tiếp cho Android)
  const ANDROID_APK_URL = "";

  const isStandalone =
    window.matchMedia("(display-mode: standalone)").matches ||
    window.navigator.standalone === true;

  // Ẩn nút cài đặt nếu người dùng đã mở từ App độc lập ngoài màn hình chính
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

    const defaultTab = isIOS ? "ios" : isAndroid ? "android" : "desktop";

    const apkDownloadBlock = ANDROID_APK_URL
      ? `<div class="mb-3">
           <a href="${ANDROID_APK_URL}" target="_blank" rel="noopener" class="btn btn-success btn-sm w-100 rounded-pill fw-semibold py-2">
             ⬇️ Tải trực tiếp file cài đặt StudyPacing.apk
           </a>
         </div>`
      : "";

    const modalHtml = `
      <div class="modal fade" id="pwaGuideModal" tabindex="-1" aria-hidden="true">
        <div class="modal-dialog modal-dialog-centered">
          <div class="modal-content rounded-4 border-0 shadow">
            <div class="modal-header border-0 pb-1">
              <h5 class="modal-title fw-bold" style="color: #0f4c3a;">📲 Cài đặt ứng dụng StudyPacing</h5>
              <button type="button" class="btn-close" data-bs-dismiss="modal" aria-label="Đóng"></button>
            </div>
            <div class="modal-body pt-2">
              <p class="text-muted small mb-3">
                Chọn thiết bị của bạn để đưa <strong>StudyPacing</strong> ra màn hình chính và dùng toàn màn hình như ứng dụng thật:
              </p>

              <!-- 3 Tab chọn thiết bị -->
              <ul class="nav nav-pills nav-fill mb-3 p-1 rounded-pill" style="background-color: #f1f5f9;" role="tablist">
                <li class="nav-item" role="presentation">
                  <button class="nav-link rounded-pill py-1 small fw-semibold ${defaultTab === "android" ? "active" : ""}"
                          data-bs-toggle="pill" data-bs-target="#pwa-tab-android" type="button">
                    Android
                  </button>
                </li>
                <li class="nav-item" role="presentation">
                  <button class="nav-link rounded-pill py-1 small fw-semibold ${defaultTab === "ios" ? "active" : ""}"
                          data-bs-toggle="pill" data-bs-target="#pwa-tab-ios" type="button">
                    iPhone / iPad
                  </button>
                </li>
                <li class="nav-item" role="presentation">
                  <button class="nav-link rounded-pill py-1 small fw-semibold ${defaultTab === "desktop" ? "active" : ""}"
                          data-bs-toggle="pill" data-bs-target="#pwa-tab-desktop" type="button">
                    Máy tính
                  </button>
                </li>
              </ul>

              <div class="tab-content small" style="line-height: 1.8; color: #1e293b;">
                <!-- Tab Android -->
                <div class="tab-pane fade ${defaultTab === "android" ? "show active" : ""}" id="pwa-tab-android" role="tabpanel">
                  ${apkDownloadBlock}
                  <ol class="ps-3 mb-0">
                    <li>Mở trang web bằng trình duyệt <strong>Google Chrome</strong>.</li>
                    <li>Bấm biểu tượng <strong>ba chấm (⋮)</strong> ở góc trên bên phải màn hình.</li>
                    <li>Chọn <strong>Cài đặt ứng dụng (Install app)</strong> ➔ bấm <strong>Cài đặt</strong>.</li>
                  </ol>
                </div>

                <!-- Tab iOS -->
                <div class="tab-pane fade ${defaultTab === "ios" ? "show active" : ""}" id="pwa-tab-ios" role="tabpanel">
                  <div class="alert alert-warning py-2 px-3 small mb-2 rounded-3">
                    Apple chỉ hỗ trợ cài ứng dụng web qua trình duyệt <strong>Safari</strong>.
                  </div>
                  <ol class="ps-3 mb-0">
                    <li>Mở link <strong>studypacing.onrender.com</strong> bằng <strong>Safari</strong> (nếu đang mở trong Zalo, Messenger hoặc Cốc Cốc).</li>
                    <li>Bấm nút <strong>Chia sẻ (Share)</strong> (biểu tượng ô vuông mũi tên lên ⬆️, hoặc bấm dấu <strong>...</strong> ở góc dưới thanh địa chỉ).</li>
                    <li>Cuộn xuống chọn <strong>Thêm vào MH chính (Add to Home Screen)</strong> ➔ bấm <strong>Thêm</strong>.</li>
                  </ol>
                </div>

                <!-- Tab Máy tính -->
                <div class="tab-pane fade ${defaultTab === "desktop" ? "show active" : ""}" id="pwa-tab-desktop" role="tabpanel">
                  <ol class="ps-3 mb-0">
                    <li>Mở trang web bằng <strong>Google Chrome</strong> hoặc <strong>Microsoft Edge</strong>.</li>
                    <li>Nhìn sang góc phải của thanh địa chỉ URL, bấm vào biểu tượng <strong>Cài đặt StudyPacing</strong> (hình màn hình có mũi tên tải xuống).</li>
                    <li>Hoặc bấm dấu <strong>ba chấm (⋮)</strong> góc trên bên phải ➔ <strong>Truyền, lưu và chia sẻ</strong> ➔ <strong>Cài đặt trang dưới dạng ứng dụng</strong>.</li>
                  </ol>
                </div>
              </div>
            </div>
            <div class="modal-footer border-0 pt-1">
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

    // Nếu trình duyệt hỗ trợ bật hộp thoại cài 1 chạm thì kích hoạt ngay
    if (deferredPrompt) {
      deferredPrompt.prompt();
      const { outcome } = await deferredPrompt.userChoice;
      if (outcome === "accepted") {
        btn.classList.add("d-none");
      }
      deferredPrompt = null;
      return;
    }

    // Ngược lại mở bảng hướng dẫn 3 nền tảng (Android / iOS / Máy tính)
    createInstallGuideModal();
    const modalEl = document.getElementById("pwaGuideModal");
    if (modalEl && window.bootstrap) {
      new bootstrap.Modal(modalEl).show();
    }
  });

  window.addEventListener("appinstalled", () => {
    deferredPrompt = null;
    document.querySelectorAll("[data-pwa-install-btn]").forEach((btn) => {
      btn.classList.add("d-none");
    });
  });
})();