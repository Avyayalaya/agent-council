/* Read-only presentation. No inference, uploads, file editing or saved preferences. */
(() => {
  "use strict";
  const toggle = document.querySelector("#theme-toggle");
  const announcer = document.querySelector("#announcer");
  if (!toggle || !announcer) return;
  toggle.hidden = false;
  toggle.addEventListener("click", () => {
    const dark = document.body.classList.toggle("dark");
    toggle.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    toggle.setAttribute("aria-pressed", String(dark));
    announcer.textContent = dark ? "Dark theme." : "Light theme.";
  });
})();
