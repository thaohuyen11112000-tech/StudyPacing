(() => {
  function playPomodoroChime(kind = "focus") {
    const ctx = window.getPomodoroAudioContext ? window.getPomodoroAudioContext() : null;
    if (!ctx) return;

    const now = ctx.currentTime;
    const notes = kind === "break" ? [587.33, 739.99, 880] : [659.25, 783.99, 1046.5];

    notes.forEach((freq, idx) => {
      const start = now + idx * 0.18;
      const duration = 0.45;
      const osc = ctx.createOscillator();
      const gain = ctx.createGain();

      osc.type = "sine";
      osc.frequency.setValueAtTime(freq, start);

      gain.gain.setValueAtTime(0.0001, start);
      gain.gain.exponentialRampToValueAtTime(0.18, start + 0.02);
      gain.gain.exponentialRampToValueAtTime(0.0001, start + duration);

      osc.connect(gain);
      gain.connect(ctx.destination);

      osc.start(start);
      osc.stop(start + duration + 0.02);
    });
  }

  window.playPomodoroChime = playPomodoroChime;
})();