(() => {
  const box = document.getElementById("pacing-suggestion-box");
  const minutesEl = document.getElementById("pacing-suggestion-minutes");
  const reasonEl = document.getElementById("pacing-suggestion-reason");
  const applyBtn = document.getElementById("pacing-suggestion-apply");
  const energySelect = document.getElementById("pomoEnergySelect");

  if (!box || !minutesEl || !reasonEl || !applyBtn || !energySelect) return;

  let suggestedMinutes = 5;

  function getFallbackSuggestion(energyLevel) {
    if (energyLevel === 1) {
      return {
        minutes: 15,
        reason: "Bạn kiệt sức: nghỉ 15 phút để phục hồi.",
      };
    }
    if (energyLevel === 2) {
      return {
        minutes: 10,
        reason: "Bạn đang mệt mỏi: nghỉ 10–15 phút để phục hồi.",
      };
    }
    if (energyLevel === 3) {
      return {
        minutes: 5,
        reason: "Mức bình thường: nghỉ 5 phút để duy trì tập trung.",
      };
    }
    return {
      minutes: 5,
      reason: "Bạn sung sức: nghỉ 5 phút hoặc tiếp tục chuỗi học.",
    };
  }

  function renderSuggestion(energyLevel) {
    const fallback = getFallbackSuggestion(energyLevel);
    suggestedMinutes = fallback.minutes;
    minutesEl.textContent =
      energyLevel <= 2
        ? `Gợi ý nghỉ ${suggestedMinutes} phút`
        : suggestedMinutes === 5
          ? "Nghỉ 5 phút"
          : `Gợi ý nghỉ ${suggestedMinutes} phút`;
    reasonEl.textContent = fallback.reason;
    window.pacingBreakMinutes = suggestedMinutes;
    box.classList.remove("d-none");

    fetch(`/api/pacing/suggestion?energy_level=${energyLevel}`)
      .then((response) => {
        if (!response.ok) throw new Error("Không thể tải gợi ý pacing");
        return response.json();
      })
      .then((data) => {
        suggestedMinutes = Number(data.minutes);
        window.pacingBreakMinutes = suggestedMinutes;
        minutesEl.textContent = `Nghỉ ${suggestedMinutes} phút`;
        reasonEl.textContent = data.reason;
      })
      .catch(() => {});
  }

  applyBtn.addEventListener("click", () => {
    window.pacingBreakMinutes = suggestedMinutes;

    const modeTab = document.querySelector(
      suggestedMinutes >= 15
        ? '#pomoModeTabs [data-mode="long-break"]'
        : '#pomoModeTabs [data-mode="short-break"]'
    );
    if (modeTab) modeTab.click();

    const status = document.getElementById("pomoStatusText");
    if (status) {
      status.textContent =
        `Đã áp dụng gợi ý nghỉ ${suggestedMinutes} phút`;
    }
  });

  energySelect.addEventListener("change", () => {
    renderSuggestion(Number(energySelect.value));
  });

  window.pacingBreakMinutes = 5;
  renderSuggestion(Number(energySelect.value));
})();
