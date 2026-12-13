(() => {
  const originalTitle = document.title;
  let titleBlinkTimer = null;
  let currentSecondsLeft = null;

  function renderAlertTitle(secondsLeft) {
    const safeSec = Math.max(0, Math.floor(Number(secondsLeft) || 0));
    const toggle = Math.floor(Date.now() / 1000) % 2 === 0;
    document.title = toggle
      ? `⏳ Còn ${safeSec}s hết giờ nghỉ! - StudyPacing`
      : `🔔 Sắp hết giờ nghỉ - ${originalTitle}`;
  }

  function startTitleAlert(secondsLeft) {
    currentSecondsLeft = secondsLeft;
    stopTitleAlert();
    renderAlertTitle(currentSecondsLeft);
    titleBlinkTimer = setInterval(() => {
      renderAlertTitle(currentSecondsLeft);
    }, 1000);
  }

  function updateTitleCountdown(secondsLeft) {
    currentSecondsLeft = secondsLeft;
    if (titleBlinkTimer) {
      renderAlertTitle(currentSecondsLeft);
    }
  }

  function stopTitleAlert() {
    if (titleBlinkTimer) {
      clearInterval(titleBlinkTimer);
      titleBlinkTimer = null;
    }
    currentSecondsLeft = null;
    document.title = originalTitle;
  }

  window.StudyPacingBreakAlert = {
    originalTitle,
    startTitleAlert,
    updateTitleCountdown,
    stopTitleAlert,
  };
})();