(() => {
  const api = window.pomodoroBackground;
  if (!api) return;

  const SEASON_LABELS = {
    spring: 'Xuân',
    summer: 'Hạ',
    autumn: 'Thu',
    winter: 'Đông',
  };

  function ensureStyles() {
    if (document.getElementById('bg-picker-styles')) return;
    const style = document.createElement('style');
    style.id = 'bg-picker-styles';
    style.textContent = `
      #bg-picker-modal {
        position: fixed;
        top: 68px;
        left: 20px;
        width: 360px;
        max-width: calc(100vw - 24px);
        background: rgba(20, 28, 42, 0.96);
        backdrop-filter: blur(16px);
        color: #f3f4f6;
        border: 1px solid rgba(255, 255, 255, 0.16);
        border-radius: 16px;
        padding: 14px;
        z-index: 100015;
        box-shadow: 0 16px 40px rgba(0, 0, 0, 0.45);
        display: none;
        font-size: 13px;
      }
      #bg-picker-modal.open { display: block; }
      .bg-modal-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }
      .bg-modal-close { background: none; border: none; color: #cbd5e1; font-size: 20px; line-height: 1; cursor: pointer; }
      .bg-tabs { display: flex; gap: 6px; margin-bottom: 12px; }
      .bg-tab { flex: 1; padding: 6px 8px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.15); background: transparent; color: #e2e8f0; cursor: pointer; }
      .bg-tab.active { background: #2563eb; border-color: #2563eb; color: #fff; }
      .bg-season-row { display: flex; gap: 6px; margin-bottom: 10px; }
      .bg-season-btn { flex: 1; padding: 5px; border-radius: 6px; border: 1px solid rgba(255,255,255,0.15); background: rgba(255,255,255,0.05); color: #e2e8f0; cursor: pointer; }
      .bg-season-btn.active { background: #0ea5e9; border-color: #0ea5e9; color: #fff; }
      .bg-thumbs { display: grid; grid-template-columns: repeat(5, 1fr); gap: 6px; margin: 10px 0; }
      .bg-thumb { width: 100%; aspect-ratio: 16/10; object-fit: cover; border-radius: 6px; border: 2px solid transparent; cursor: pointer; }
      .bg-thumb.active { border-color: #38bdf8; }
      .bg-actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
      .bg-btn { padding: 6px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.18); background: rgba(255,255,255,0.08); color: #fff; cursor: pointer; }
      .bg-btn.primary { background: #16a34a; border-color: #16a34a; }
      .bg-btn.danger { background: rgba(225, 29, 72, 0.25); border-color: rgba(251, 113, 133, 0.45); }
      .bg-btn.active { outline: 2px solid #38bdf8; outline-offset: 2px; }
      .bg-note { color: #94a3b8; font-size: 12px; margin-top: 6px; }
    `;
    document.head.appendChild(style);
  }

  function buildModal() {
    ensureStyles();
    if (document.getElementById('bg-picker-modal')) return document.getElementById('bg-picker-modal');
    const modal = document.createElement('div');
    modal.id = 'bg-picker-modal';
    modal.innerHTML = `
      <div class="bg-modal-header">
        <strong>Background</strong>
        <button type="button" class="bg-modal-close" id="bg-close-btn" aria-label="Close">&times;</button>
      </div>
      <div class="bg-tabs">
        <button type="button" class="bg-tab" data-tab="seasons">Seasons</button>
        <button type="button" class="bg-tab" data-tab="all">All Seasons</button>
        <button type="button" class="bg-tab" data-tab="custom">Custom</button>
      </div>
      <div id="bg-panel-seasons">
        <div class="bg-season-row" id="bg-season-buttons"></div>
        <div class="bg-thumbs" id="bg-thumbs"></div>
        <div class="bg-actions">
          <button type="button" class="bg-btn primary" id="bg-season-cycle-btn">Tự đổi mùa này (10s)</button>
          <button type="button" class="bg-btn danger" id="bg-clear-btn">Tắt nền</button>
        </div>
      </div>
      <div id="bg-panel-all" style="display:none;">
        <p class="bg-note">Xoay vòng 20 ảnh của 4 mùa, mỗi ảnh 10 giây.</p>
        <div class="bg-actions">
          <button type="button" class="bg-btn primary" id="bg-all-cycle-btn">Bật tự đổi 4 mùa (10s)</button>
          <button type="button" class="bg-btn danger" id="bg-clear-btn-all">Tắt nền</button>
        </div>
      </div>
      <div id="bg-panel-custom" style="display:none;">
        <div class="bg-actions">
          <label class="bg-btn">
            Chọn 1 ảnh cố định
            <input type="file" id="bg-custom-file" accept="image/*" hidden>
          </label>
          <label class="bg-btn">
            Chọn thư mục (10s)
            <input type="file" id="bg-custom-folder" accept="image/*" webkitdirectory multiple hidden>
          </label>
          <button type="button" class="bg-btn danger" id="bg-clear-btn-custom">Tắt nền</button>
        </div>
        <div class="bg-note" id="bg-custom-status">Ảnh đơn được nén lưu localStorage; thư mục chạy trong phiên hiện tại.</div>
      </div>
    `;
    document.body.appendChild(modal);
    return modal;
  }

  function positionModalBelowTrigger() {
    const trigger = document.getElementById('bg-picker-trigger');
    const modal = document.getElementById('bg-picker-modal');
    if (!trigger || !modal) return;
    const rect = trigger.getBoundingClientRect();
    modal.style.top = `${Math.max(12, Math.round(rect.bottom + 8))}px`;
    modal.style.left = `${Math.max(12, Math.min(window.innerWidth - 372, Math.round(rect.left)))}px`;
  }

  function render() {
    const state = api.getState();
    const modal = document.getElementById('bg-picker-modal');
    if (!modal) return;

    const activeTab =
      state.mode === 'all-seasons-cycle'
        ? 'all'
        : state.mode === 'custom-static' || state.mode === 'custom-folder'
          ? 'custom'
          : 'seasons';

    modal.querySelectorAll('.bg-tab').forEach((tab) => {
      tab.classList.toggle('active', tab.dataset.tab === activeTab);
    });
    document.getElementById('bg-panel-seasons').style.display = activeTab === 'seasons' ? '' : 'none';
    document.getElementById('bg-panel-all').style.display = activeTab === 'all' ? '' : 'none';
    document.getElementById('bg-panel-custom').style.display = activeTab === 'custom' ? '' : 'none';

    const seasonRow = document.getElementById('bg-season-buttons');
    seasonRow.innerHTML = '';
    api.seasons.forEach((season) => {
      const b = document.createElement('button');
      b.type = 'button';
      b.className = `bg-season-btn ${state.mode !== 'none' && state.season === season ? 'active' : ''}`;
      b.textContent = SEASON_LABELS[season] || season;
      b.addEventListener('click', () => {
        if (state.mode === 'season-cycle') api.setSeasonCycle(season);
        else api.setSeasonStatic(season, 0);
        render();
      });
      seasonRow.appendChild(b);
    });

    const thumbs = document.getElementById('bg-thumbs');
    thumbs.innerHTML = '';
    (api.seasonImages[state.season] || []).forEach((src, idx) => {
      const img = document.createElement('img');
      img.src = src;
      img.alt = `${state.season} ${idx + 1}`;
      img.className = `bg-thumb ${state.mode === 'season-static' && state.imageIndex === idx ? 'active' : ''}`;
      img.addEventListener('click', () => {
        api.setSeasonStatic(state.season, idx);
        render();
      });
      thumbs.appendChild(img);
    });

    document.getElementById('bg-season-cycle-btn')?.classList.toggle('active', state.mode === 'season-cycle');
    const customStatus = document.getElementById('bg-custom-status');
    if (customStatus) {
      if (state.mode === 'custom-folder') {
        customStatus.textContent = state.hasFolderLoaded
          ? 'Đang xoay vòng thư mục ảnh (10s).'
          : 'Hãy chọn lại thư mục ảnh sau khi tải lại trang.';
      } else if (state.mode === 'custom-static' && state.customImageDataUrl) {
        customStatus.textContent = 'Đang dùng 1 ảnh tùy chỉnh (đã lưu localStorage).';
      } else {
        customStatus.textContent = 'Ảnh đơn được nén lưu localStorage; thư mục chạy trong phiên hiện tại.';
      }
    }
  }

  function bindEvents() {
    const modal = buildModal();
    if (!modal) return;
    const closeBtn = modal.querySelector('#bg-close-btn');

    document.addEventListener('click', (e) => {
      const target = e.target instanceof Element ? e.target : null;
      if (!target) return;

      const trigger = target.closest('#bg-picker-trigger');
      if (trigger) {
        e.preventDefault();
        e.stopPropagation();
        const isOpen = modal.classList.toggle('open');
        trigger.classList.toggle('is-open', isOpen);
        if (isOpen) {
          positionModalBelowTrigger();
          render();
        }
        return;
      }

      if (modal.classList.contains('open') && !target.closest('#bg-picker-modal')) {
        modal.classList.remove('open');
        document.getElementById('bg-picker-trigger')?.classList.remove('is-open');
      }
    });

    closeBtn?.addEventListener('click', () => {
      modal.classList.remove('open');
      document.getElementById('bg-picker-trigger')?.classList.remove('is-open');
    });

    modal.querySelectorAll('.bg-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        const t = tab.dataset.tab;
        document.getElementById('bg-panel-seasons').style.display = t === 'seasons' ? '' : 'none';
        document.getElementById('bg-panel-all').style.display = t === 'all' ? '' : 'none';
        document.getElementById('bg-panel-custom').style.display = t === 'custom' ? '' : 'none';
        modal.querySelectorAll('.bg-tab').forEach((el) => el.classList.toggle('active', el === tab));
      });
    });

    modal.querySelector('#bg-season-cycle-btn')?.addEventListener('click', () => {
      api.setSeasonCycle(api.getState().season);
      render();
    });

    modal.querySelector('#bg-all-cycle-btn')?.addEventListener('click', () => {
      api.setAllSeasonsCycle();
      render();
    });

    ['#bg-clear-btn', '#bg-clear-btn-all', '#bg-clear-btn-custom'].forEach((sel) => {
      modal.querySelector(sel)?.addEventListener('click', () => {
        api.clearCustomBackground?.();
        render();
      });
    });

    modal.querySelector('#bg-custom-file')?.addEventListener('change', async (e) => {
      const input = e.target;
      const file = input.files?.[0];
      if (!file) return;
      try {
        await api.setCustomStaticFile(file);
        render();
      } catch (err) {
        const statusEl = modal.querySelector('#bg-custom-status');
        if (statusEl) statusEl.textContent = err.message;
      } finally {
        input.value = '';
      }
    });

    modal.querySelector('#bg-custom-folder')?.addEventListener('change', (e) => {
      const input = e.target;
      if (!input.files?.length) return;
      api.setCustomFolderFiles(input.files);
      input.value = '';
      render();
    });

    document.addEventListener('pomodoro:background-change', () => {
      if (modal.classList.contains('open')) render();
    });

    window.addEventListener('resize', () => {
      if (modal.classList.contains('open')) positionModalBelowTrigger();
    });
  }

  function init() {
    buildModal();
    bindEvents();
    render();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();