(() => {
  const trigger = (kind = "focus") => {
    if (typeof window.playPomodoroChime === "function") {
      window.playPomodoroChime(kind);
    }
  };

  window.playPomodoroSound = trigger;
  document.addEventListener("pomodoro:session-end", (e) => {
    trigger(e.detail?.kind || "focus");
  });
})();