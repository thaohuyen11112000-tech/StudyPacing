(() => {
  const IMAGE_CANDIDATES = [
    '/static/images/guide/studypacing-guide.png',
    '/static/images/guide/studypacing-guide.jpg',
    '/static/images/guide/studypacing-guide.webp',
  ];
  const MODAL_ID = 'spGuideModal';

  function hideDuplicateGuideButton() {
    const navbarGuide = document.querySelector(
      'header [data-open-guide], nav [data-open-guide], .navbar [data-open-guide]'
    );
    const localGuide = document.getElementById('pomoGuideBtn');
    if (navbarGuide && localGuide) {
      localGuide.style.display = 'none';
    }
  }

  function hideLegacyGuideModals() {
    document.querySelectorAll('[id*="guide" i], [class*="guide" i], .modal').forEach((el) => {
      if (el.id === MODAL_ID || el.closest(`#${MODAL_ID}`)) return;
      const text = (el.textContent || '');
      if (text.includes('pomodoro-background.js') || text.includes('nhánh TV6')) {
        el.remove();
      }
    });
  }

  function resolveGuideImage(card, imgEl) {
    let idx = 0;

    const tryNext = () => {
      if (idx >= IMAGE_CANDIDATES.length) {
        card.classList.add('is-fallback');
        card.style.backgroundImage = '';
        if (imgEl) imgEl.style.display = 'none';
        return;
      }

      const url = IMAGE_CANDIDATES[idx++];
      const probe = new Image();
      probe.onload = () => {
        card.classList.remove('is-fallback');
        card.style.backgroundImage = `url("${url}")`;
        if (imgEl) {
          imgEl.src = url;
          imgEl.style.display = 'block';
        }
      };
      probe.onerror = tryNext;
      probe.src = url;
    };

    tryNext();
  }

  function ensureModal() {
    let modal = document.getElementById(MODAL_ID);
    if (modal) return modal;

    modal = document.createElement('div');
    modal.id = MODAL_ID;
    modal.className = 'sp-guide-backdrop';
    modal.setAttribute('role', 'dialog');
    modal.setAttribute('aria-modal', 'true');
    modal.setAttribute('aria-label', 'Hướng dẫn sử dụng StudyPacing');

    modal.innerHTML = `
      <div class="sp-guide-card" id="spGuideCard">
        <img id="spGuideImg" alt="Hướng dẫn sử dụng StudyPacing" style="display:none;width:100%;height:100%;object-fit:fill;" />
        <button type="button" class="sp-guide-close" id="spGuideClose" aria-label="Đóng">&times;</button>
        <div class="sp-guide-fallback-text">
          <p><strong>1 phiên = 1 lần đếm ngược:</strong> Đặt độ dài ở <em>Số phút muốn học</em>; học lâu nên tự chia block 45–50p và nghỉ 10–15p.</p>
          <p><strong>Nghỉ ngắn &amp; Nghỉ dài:</strong> Chuyển tab chế độ hoặc bấm <em>Gợi ý Pacing</em> theo mức trạng thái (1–5).</p>
          <p><strong>Sounds &amp; YouTube:</strong> Góc trái đồng hồ hỗ trợ Soundscapes, Custom mix, YouTube và file/link nhạc.</p>
          <p><strong>Background:</strong> Đổi ảnh nền 4 mùa, tự xoay vòng 10s hoặc tải ảnh/thư mục từ máy.</p>
        </div>
        <button type="button" class="sp-guide-confirm" id="spGuideOk">Đã hiểu</button>
      </div>
    `;

    document.body.appendChild(modal);

    const card = modal.querySelector('#spGuideCard');
    const imgEl = modal.querySelector('#spGuideImg');
    if (card) {
      resolveGuideImage(card, imgEl);
    }

    const close = () => modal.classList.remove('is-open');
    modal.querySelector('#spGuideClose')?.addEventListener('click', close);
    modal.querySelector('#spGuideOk')?.addEventListener('click', close);
    modal.addEventListener('click', (e) => {
      if (e.target === modal) close();
    });

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && modal.classList.contains('is-open')) close();
    });

    return modal;
  }

  function openGuide() {
    hideLegacyGuideModals();
    const modal = ensureModal();
    modal.classList.add('is-open');
  }

  window.openStudyPacingGuide = openGuide;

  const onReady = () => {
    hideDuplicateGuideButton();
    hideLegacyGuideModals();
  };

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', onReady, { once: true });
  } else {
    onReady();
  }

  document.addEventListener(
    'click',
    (e) => {
      const target = e.target instanceof Element ? e.target : null;
      if (!target) return;
      if (target.closest('[data-open-guide], #openGuideBtn, #pomoGuideBtn')) {
        e.preventDefault();
        e.stopPropagation();
        openGuide();
      }
    },
    true
  );
})();