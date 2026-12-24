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
      #bg-picker-trigger { margin-left: 8px; }
      #bg-picker-modal {
        position: fixed; right: 20px; bottom: 76px; width: 360px; max-width: calc(100vw - 32px);
        background: rgba(20, 24, 33, 0.96); color: #f3f4f6; border: 1px solid rgba(255,255,255,0.14);
        border-radius: 12px; padding: 14px; z-index: 1060; box-shadow: 0 12px 32px rgba(0,0,0,0.45);
        display: none; font-size: 13px;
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
      .bg-thumb { width: 100%; aspect-ratio: 16 / 10; object-fit: cover; border-radius: 6px; border: 2px solid transparent; cursor: pointer; }
      .bg-thumb.active { border-color: #38bdf8; }
      .bg-actions { display: flex; gap: 8px; flex-wrap: wrap; margin-top: 8px; }
      .bg-btn { padding: 6px 10px; border-radius: 8px; border: 1px solid rgba(255,255,255,0.18); background: rgba(255,255,255,0.08); color: #fff; cursor: pointer; }
      .bg-btn.primary { background: #16a34a; border-color: #16a34a; }
      .bg-btn.active { outline: 2px solid #38bdf8; outline-offset: 2px; }
      .bg-note { color: #94a3b8; font-size: 12px; margin-top: 6px; }
    `;
    document.head.appendChild(style);
  }

  function findSoundAnchor() {
  const isInsideSoundModal = (el) => Boolean(
    el.closest('.sound-subtabs, .modal, [role="dialog"], [role="tablist"], [role="tab"], [class*="sound-modal"], [class*="sounds-modal"], [class*="sound-panel"], [class*="drawer"]')
  );

  const direct = Array.from(document.querySelectorAll(
    '#sound-btn, [data-sound-trigger], [aria-label*="sound" i], [title*="sound" i], [aria-label*="âm" i], [title*="âm" i], .sound-btn, .audio-btn'
  )).find((el) => !isInsideSoundModal(el) && el.offsetParent !== null);
  if (direct) return direct;

  const topLeftBtn = Array.from(document.querySelectorAll('button, [role="button"]')).find((el) => {
    if (isInsideSoundModal(el) || el.offsetParent === null) return false;
    const r = el.getBoundingClientRect();
    return r.width > 0 && r.top < 260 && r.left < 250;
  });
  if (topLeftBtn) return topLeftBtn;

  const candidates = Array.from(document.querySelectorAll('button, a, [role="button"]'))
    .filter((el) => !isInsideSoundModal(el) && el.offsetParent !== null);
  return candidates.find((el) => /^sounds?$/i.test((el.textContent || '').trim()))
    || candidates.find((el) => /sound/i.test((el.textContent || '').trim()));
}

  function buildUI() {
    ensureStyles();

    if (!document.getElementById('bg-picker-trigger')) {
      const btn = document.createElement('button');
      btn.id = 'bg-picker-trigger';
      btn.type = 'button';
      btn.className = 'btn btn-sm btn-outline-light';
      btn.textContent = 'Background';

      const existingBtn = document.getElementById('bg-picker-trigger');
  if (existingBtn && existingBtn.closest('.sound-subtabs, .modal, [role="dialog"], [role="tablist"], [role="tab"]')) existingBtn.remove();
  const soundAnchor = findSoundAnchor();
      if (soundAnchor && soundAnchor.parentElement) {
        if (soundAnchor && soundAnchor.parentElement) {
    const anchorGroup = soundAnchor.closest('[class*="sound-controls"], [class*="audio-controls"], .d-flex, .flex') || soundAnchor;
    anchorGroup.insertAdjacentElement('afterend', btn);
  } else {
    document.body.appendChild(btn);
  }
      } else {
        document.body.appendChild(btn);
      }
    }

    if (!document.getElementById('bg-picker-modal')) {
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
          </div>
        </div>
        <div id="bg-panel-all" style="display:none;">
          <p class="bg-note">Xoay vòng 20 ảnh của 4 mùa, mỗi ảnh 10 giây.</p>
          <div class="bg-actions">
            <button type="button" class="bg-btn primary" id="bg-all-cycle-btn">Bật tự đổi 4 mùa (10s)</button>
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
          </div>
          <div class="bg-note" id="bg-custom-status">Ảnh đơn được nén lưu localStorage; thư mục chạy trong phiên hiện tại.</div>
        </div>
      `;
      document.body.appendChild(modal);
    }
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
      b.className = `bg-season-btn ${state.season === season ? 'active' : ''}`;
      b.textContent = SEASON_LABELS[season] || season;
      b.addEventListener('click', () => {
        if (state.mode === 'season-cycle') {
          api.setSeasonCycle(season);
        } else {
          api.setSeasonStatic(season, 0);
        }
        render();
      });
      seasonRow.appendChild(b);
    });

    const thumbs = document.getElementById('bg-thumbs');
    thumbs.innerHTML = '';
    const imgs = api.seasonImages[state.season] || [];
    imgs.forEach((src, idx) => {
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

    const cycleBtn = document.getElementById('bg-season-cycle-btn');
    cycleBtn.classList.toggle('active', state.mode === 'season-cycle');

    const customStatus = document.getElementById('bg-custom-status');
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

  function bindEvents() {
    const trigger = document.getElementById('bg-picker-trigger');
    const modal = document.getElementById('bg-picker-modal');
    const closeBtn = document.getElementById('bg-close-btn');

    trigger?.addEventListener('click', () => {
      modal.classList.toggle('open');
      if (modal.classList.contains('open')) render();
    });

    closeBtn?.addEventListener('click', () => modal.classList.remove('open'));

    modal?.querySelectorAll('.bg-tab').forEach((tab) => {
      tab.addEventListener('click', () => {
        const t = tab.dataset.tab;
        document.getElementById('bg-panel-seasons').style.display = t === 'seasons' ? '' : 'none';
        document.getElementById('bg-panel-all').style.display = t === 'all' ? '' : 'none';
        document.getElementById('bg-panel-custom').style.display = t === 'custom' ? '' : 'none';
        modal.querySelectorAll('.bg-tab').forEach((el) => el.classList.toggle('active', el === tab));
      });
    });

    document.getElementById('bg-season-cycle-btn')?.addEventListener('click', () => {
      const s = api.getState().season;
      api.setSeasonCycle(s);
      render();
    });

    document.getElementById('bg-all-cycle-btn')?.addEventListener('click', () => {
      api.setAllSeasonsCycle();
      render();
    });

    document.getElementById('bg-custom-file')?.addEventListener('change', async (e) => {
      const input = e.target;
      const file = input.files?.[0];
      if (!file) return;
      try {
        await api.setCustomStaticFile(file);
        render();
      } catch (err) {
        document.getElementById('bg-custom-status').textContent = err.message;
      } finally {
        input.value = '';
      }
    });

    document.getElementById('bg-custom-folder')?.addEventListener('change', (e) => {
      const input = e.target;
      if (!input.files?.length) return;
      api.setCustomFolderFiles(input.files);
      input.value = '';
      render();
    });
  }

  function init() {
    buildUI();
    bindEvents();
    render();
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init, { once: true });
  } else {
    init();
  }
})();

(function detachBgTrigger() {
  const detach = () => {
    const btn = document.getElementById('bg-picker-trigger');
    if (!btn) return;
    const dropBtn = document.querySelector('button[aria-label*="sound" i], button[title*="sound" i], button[aria-label*="âm" i], button[title*="âm" i]')
      || Array.from(document.querySelectorAll('button')).find((b) => {
        const r = b.getBoundingClientRect();
        return r.width > 0 && r.top < 260 && r.left < 120;
      });
    const cluster = dropBtn && dropBtn.parentElement;
    if (cluster && cluster.parentElement && btn.parentElement !== cluster.parentElement) {
      cluster.insertAdjacentElement('afterend', btn);
    }
    btn.style.marginLeft = '12px';
    btn.style.padding = '5px 12px';
    btn.style.borderRadius = '10px';
    btn.style.border = '1px solid rgba(255,255,255,0.28)';
    btn.style.background = 'rgba(15, 23, 42, 0.78)';
    btn.style.color = '#f8fafc';
    btn.style.fontSize = '12px';
    btn.style.fontWeight = '600';
    btn.style.display = 'inline-flex';
    btn.style.alignItems = 'center';
    btn.style.gap = '6px';
    btn.style.flexShrink = '0';
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => setTimeout(detach, 80));
  } else {
    setTimeout(detach, 80);
  }
})();
// standalone-bg-button-v2

(function unifyBgAndSoundFrame() {
  const sync = () => {
    const btn = document.getElementById('bg-picker-trigger');
    if (!btn) return;
    const dropBtn = document.querySelector('button[aria-label*="sound" i], button[title*="sound" i], button[aria-label*="âm" i], button[title*="âm" i]')
      || Array.from(document.querySelectorAll('button')).find((b) => {
        const r = b.getBoundingClientRect();
        return r.width > 0 && r.top < 260 && r.left < 140;
      });
    const cluster = dropBtn && dropBtn.parentElement;
    if (!cluster || !cluster.parentElement) return;

    let row = document.getElementById('bg-sound-unified-row');
    if (!row) {
      row = document.createElement('div');
      row.id = 'bg-sound-unified-row';
      cluster.parentElement.insertBefore(row, cluster);
    }
    if (cluster.parentElement !== row) row.appendChild(cluster);
    if (btn.parentElement !== row) row.appendChild(btn);

    row.style.display = 'inline-flex';
    row.style.alignItems = 'center';
    row.style.gap = '10px';
    row.style.flexWrap = 'nowrap';
    row.style.verticalAlign = 'middle';

    const cs = getComputedStyle(cluster);
    const h = Math.max(Math.round(cluster.getBoundingClientRect().height || 0), 32);

    cluster.style.display = 'inline-flex';
    cluster.style.alignItems = 'center';
    cluster.style.gap = '6px';
    cluster.style.height = h + 'px';
    cluster.style.margin = '0';
    cluster.style.flexShrink = '0';

    btn.style.height = h + 'px';
    btn.style.minHeight = h + 'px';
    btn.style.padding = '0 12px';
    btn.style.margin = '0';
    btn.style.borderRadius = cs.borderRadius && cs.borderRadius !== '0px' ? cs.borderRadius : '10px';
    btn.style.border = cs.border && cs.border !== 'none' ? cs.border : '1px solid rgba(255,255,255,0.22)';
    btn.style.background = cs.backgroundColor && cs.backgroundColor !== 'rgba(0, 0, 0, 0)' ? cs.backgroundColor : 'rgba(15, 23, 42, 0.72)';
    btn.style.color = cs.color || '#f8fafc';
    btn.style.fontSize = '12px';
    btn.style.fontWeight = '600';
    btn.style.lineHeight = '1';
    btn.style.display = 'inline-flex';
    btn.style.alignItems = 'center';
    btn.style.gap = '6px';
    btn.style.whiteSpace = 'nowrap';
    btn.style.flexShrink = '0';
    btn.style.boxShadow = 'none';
  };
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => setTimeout(sync, 100));
  } else {
    setTimeout(sync, 100);
  }
  setTimeout(sync, 350);
})();
// unified-bg-sound-frame-v3
