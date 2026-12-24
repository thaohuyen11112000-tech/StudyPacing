(() => {
  const STORAGE_KEY = 'studypacing.pomodoro.background.v1';
  const CYCLE_INTERVAL_MS = 10000;

  const SEASONS = ['spring', 'summer', 'autumn', 'winter'];
  const SEASON_IMAGES = {
    spring: [1, 2, 3, 4, 5].map((n) => `/static/images/background/spring/${n}.jpg`),
    summer: [1, 2, 3, 4, 5].map((n) => `/static/images/background/summer/${n}.jpg`),
    autumn: [1, 2, 3, 4, 5].map((n) => `/static/images/background/autumn/${n}.jpg`),
    winter: [1, 2, 3, 4, 5].map((n) => `/static/images/background/winter/${n}.jpg`),
  };

  const DEFAULT_STATE = {
    mode: 'season-static', // 'season-static' | 'season-cycle' | 'all-seasons-cycle' | 'custom-static' | 'custom-folder'
    season: 'spring',
    imageIndex: 0,
    customImageDataUrl: null,
  };

  let state = loadState();
  let timerId = null;
  let cycleIndex = 0;
  let customFolderUrls = [];
  const preloaded = new Map();

  function loadState() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { ...DEFAULT_STATE };
      const parsed = JSON.parse(raw);
      return {
        ...DEFAULT_STATE,
        ...parsed,
        season: SEASON_IMAGES[parsed.season] ? parsed.season : DEFAULT_STATE.season,
        imageIndex: Number.isInteger(parsed.imageIndex) ? parsed.imageIndex : 0,
      };
    } catch {
      return { ...DEFAULT_STATE };
    }
  }

  function saveState() {
    try {
      const toSave = {
        mode: state.mode,
        season: state.season,
        imageIndex: state.imageIndex,
        customImageDataUrl: state.customImageDataUrl,
      };
      localStorage.setItem(STORAGE_KEY, JSON.stringify(toSave));
    } catch (err) {
      console.warn('[pomodoro-background] Không lưu được localStorage:', err);
    }
  }

  function clearCycleTimer() {
    if (timerId !== null) {
      clearInterval(timerId);
      timerId = null;
    }
  }

  function revokeCustomFolderUrls() {
    customFolderUrls.forEach((url) => URL.revokeObjectURL(url));
    customFolderUrls = [];
  }

  function preloadImage(src) {
    if (!src || src.startsWith('data:') || src.startsWith('blob:')) return;
    if (preloaded.has(src)) return;
    const img = new Image();
    img.decoding = 'async';
    img.src = src;
    preloaded.set(src, img);
  }

  function applyBackgroundUrl(url) {
    if (!url) return;
    const body = document.body;
    if (!body) return;

    body.style.backgroundImage = `url("${url}")`;
    body.style.backgroundSize = 'cover';
    body.style.backgroundPosition = 'center';
    body.style.backgroundRepeat = 'no-repeat';
    body.style.backgroundAttachment = 'fixed';
  }

  function getAllSeasonImages() {
    return SEASONS.flatMap((season) => SEASON_IMAGES[season] || []);
  }

  function startCycle(list) {
    clearCycleTimer();
    if (!Array.isArray(list) || list.length === 0) return;

    cycleIndex = 0;
    applyBackgroundUrl(list[cycleIndex]);
    preloadImage(list[(cycleIndex + 1) % list.length]);

    timerId = setInterval(() => {
      cycleIndex = (cycleIndex + 1) % list.length;
      applyBackgroundUrl(list[cycleIndex]);
      preloadImage(list[(cycleIndex + 1) % list.length]);
    }, CYCLE_INTERVAL_MS);
  }

  function applyCurrentMode() {
    clearCycleTimer();

    switch (state.mode) {
      case 'season-cycle': {
        const list = SEASON_IMAGES[state.season] || SEASON_IMAGES.spring;
        startCycle(list);
        break;
      }
      case 'all-seasons-cycle': {
        startCycle(getAllSeasonImages());
        break;
      }
      case 'custom-static': {
        if (state.customImageDataUrl) {
          applyBackgroundUrl(state.customImageDataUrl);
        } else {
          applyBackgroundUrl(SEASON_IMAGES.spring[0]);
        }
        break;
      }
      case 'custom-folder': {
        if (customFolderUrls.length > 0) {
          startCycle(customFolderUrls);
        } else if (state.customImageDataUrl) {
          applyBackgroundUrl(state.customImageDataUrl);
        } else {
          applyBackgroundUrl(SEASON_IMAGES.spring[0]);
        }
        break;
      }
      case 'season-static':
      default: {
        state.mode = 'season-static';
        const list = SEASON_IMAGES[state.season] || SEASON_IMAGES.spring;
        const idx = ((state.imageIndex % list.length) + list.length) % list.length;
        state.imageIndex = idx;
        applyBackgroundUrl(list[idx]);
        preloadImage(list[(idx + 1) % list.length]);
        break;
      }
    }
  }

  function compressFileToDataUrl(file, maxWidth = 1600, quality = 0.82) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onerror = () => reject(new Error('Không đọc được file ảnh'));
      reader.onload = () => {
        const img = new Image();
        img.onerror = () => reject(new Error('File không phải ảnh hợp lệ'));
        img.onload = () => {
          const scale = Math.min(1, maxWidth / img.width);
          const width = Math.max(1, Math.round(img.width * scale));
          const height = Math.max(1, Math.round(img.height * scale));

          const canvas = document.createElement('canvas');
          canvas.width = width;
          canvas.height = height;
          const ctx = canvas.getContext('2d');
          if (!ctx) {
            resolve(String(reader.result));
            return;
          }
          ctx.drawImage(img, 0, 0, width, height);
          try {
            resolve(canvas.toDataURL('image/jpeg', quality));
          } catch {
            resolve(String(reader.result));
          }
        };
        img.src = String(reader.result);
      };
      reader.readAsDataURL(file);
    });
  }

  const api = {
    seasons: SEASONS,
    seasonImages: SEASON_IMAGES,
    getState: () => ({ ...state, hasFolderLoaded: customFolderUrls.length > 0 }),

    setSeasonStatic(season, imageIndex = 0) {
      if (!SEASON_IMAGES[season]) return;
      revokeCustomFolderUrls();
      state.mode = 'season-static';
      state.season = season;
      state.imageIndex = imageIndex;
      saveState();
      applyCurrentMode();
    },

    setSeasonCycle(season) {
      if (!SEASON_IMAGES[season]) return;
      revokeCustomFolderUrls();
      state.mode = 'season-cycle';
      state.season = season;
      saveState();
      applyCurrentMode();
    },

    setAllSeasonsCycle() {
      revokeCustomFolderUrls();
      state.mode = 'all-seasons-cycle';
      saveState();
      applyCurrentMode();
    },

    async setCustomStaticFile(file) {
      if (!file) return;
      revokeCustomFolderUrls();
      const dataUrl = await compressFileToDataUrl(file);
      state.mode = 'custom-static';
      state.customImageDataUrl = dataUrl;
      saveState();
      applyCurrentMode();
    },

    setCustomFolderFiles(fileList) {
      const files = Array.from(fileList || [])
        .filter((f) => f.type && f.type.startsWith('image/'))
        .sort((a, b) => (a.webkitRelativePath || a.name).localeCompare(b.webkitRelativePath || b.name));

      if (files.length === 0) return;

      revokeCustomFolderUrls();
      customFolderUrls = files.map((file) => URL.createObjectURL(file));
      state.mode = 'custom-folder';
      saveState();
      applyCurrentMode();
    },

    init() {
      applyCurrentMode();
    },
  };

  window.pomodoroBackground = api;

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => api.init(), { once: true });
  } else {
    api.init();
  }
})();