(() => {
  const section = document.getElementById("pomo-ui-section");
  if (!section) return;

  const THEME_STORAGE_KEY = "studypacing_pomodoro_theme_v1";
  const DEFAULT_THEME = "midnight-indigo";
  const chips = section.querySelectorAll(".pomo-theme-chip");

  function readSavedTheme() {
    try {
      return localStorage.getItem(THEME_STORAGE_KEY) || "";
    } catch {
      return "";
    }
  }

  function applyTheme(themeName, { save = true } = {}) {
    const safeTheme = themeName || DEFAULT_THEME;
    section.setAttribute("data-pomo-theme", safeTheme);
    chips.forEach((c) => {
      c.classList.toggle("active", c.dataset.pomoTheme === safeTheme);
    });
    if (save) {
      try {
        localStorage.setItem(THEME_STORAGE_KEY, safeTheme);
      } catch {}
    }
  }

  function restoreThemeIfNoCustomBg() {
    const savedTheme = readSavedTheme();
    if (!savedTheme) return;
    if (section.classList.contains("has-custom-bg")) return;
    if (section.getAttribute("data-pomo-theme") !== savedTheme) {
      applyTheme(savedTheme, { save: false });
    }
  }

  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const theme = chip.dataset.pomoTheme || DEFAULT_THEME;
      applyTheme(theme, { save: true });
    });
  });

  document.addEventListener("pomodoro:background-change", (e) => {
    const mode = e && e.detail && e.detail.mode;
    if (mode === "none") {
      restoreThemeIfNoCustomBg();
    }
  });

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", restoreThemeIfNoCustomBg, { once: true });
  } else {
    restoreThemeIfNoCustomBg();
  }
  window.addEventListener("load", restoreThemeIfNoCustomBg, { once: true });
})();