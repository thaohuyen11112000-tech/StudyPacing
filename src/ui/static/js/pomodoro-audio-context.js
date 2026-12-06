(() => {
  let audioCtx = null;

  function getUnlockedAudioContext() {
    const AudioCtx = window.AudioContext || window.webkitAudioContext;
    if (!AudioCtx) return null;
    if (!audioCtx) {
      audioCtx = new AudioCtx();
    }
    if (audioCtx.state === "suspended") {
      audioCtx.resume().catch(() => {});
    }
    return audioCtx;
  }

  window.getPomodoroAudioContext = getUnlockedAudioContext;
  document.addEventListener("pointerdown", getUnlockedAudioContext, { once: true });
})();