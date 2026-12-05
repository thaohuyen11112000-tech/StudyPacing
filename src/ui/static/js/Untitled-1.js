(() => {
  const section = document.getElementById("pomo-ui-section");
  if (!section) return;

  const chips = section.querySelectorAll(".pomo-theme-chip");
  chips.forEach((chip) => {
    chip.addEventListener("click", () => {
      const theme = chip.dataset.pomoTheme || "midnight-indigo";
      section.setAttribute("data-pomo-theme", theme);
      chips.forEach((c) => c.classList.toggle("active", c === chip));
    });
  });
})();