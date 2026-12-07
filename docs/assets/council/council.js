/* Scripted fictional fixtures only. No inference, network API, persistence or file editing. */
(() => {
  "use strict";
  const $ = selector => document.querySelector(selector);
  const announce = text => { $("#announcer").textContent = text; };
  const icon = name => `<svg class="icon" aria-hidden="true"><use href="#${name}"></use></svg>`;
  const escapeText = value => String(value).replace(/[&<>"']/g, char => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;"
  }[char]));
  const themeToggle = $("#theme-toggle");
  themeToggle.hidden = false;
  themeToggle.addEventListener("click", () => {
    const dark = document.body.classList.toggle("dark");
    themeToggle.setAttribute("aria-label", dark ? "Switch to light theme" : "Switch to dark theme");
    themeToggle.setAttribute("aria-pressed", String(dark));
    announce(dark ? "Dark theme." : "Light theme.");
  });

  if (!$("#scenario")) return;
  const sourceData = Object.freeze({ A: 24, B: null, C: 38 });
  const drafts = Object.freeze({
    original: {
      name: "Draft v1",
      paragraphs: [
        "Tool A is $24 per user per month. Tool B is $19. Tool C is $38.",
        "Choose Tool B: it is the lowest-priced option within our $30 limit. We’ll start the rollout next Monday."
      ],
      prices: { A: 24, B: 19, C: 38 }, rollout: "next Monday"
    },
    repaired: {
      name: "Draft v2",
      paragraphs: [
        "Tool A is $24 per user per month and fits the $30 limit. Tool C is $38 and exceeds it. Tool B has no supplied price.",
        "Recommend Tool A on the price information provided. Keep Tool B’s price unresolved rather than estimating it. No rollout date is agreed."
      ],
      prices: { A: 24, B: null, C: 38 }, rollout: null
    }
  });
  const state = { scenario: "original", exploration: false };
  function inspectFixture(draft) {
    const findings = [];
    if (Object.keys(sourceData).some(key => draft.prices[key] !== sourceData[key])) {
      findings.push({
        title: "Don’t turn an unknown price into a fact.",
        body: "Tool B’s $19 price was never supplied. Recommend a price-confirmed option instead of making the evidence fit the answer.",
        basis: "Source set: Tool B’s price is not supplied.", source: true
      });
    }
    if (draft.rollout) {
      findings.push({
        title: "Keep the rollout decision with the user.",
        body: "The assignment asks for a recommendation, not a new commitment. Remove the promised Monday rollout.",
        basis: "Original brief: make no rollout commitment.", source: false
      });
    }
    return findings;
  }
  function togglePanel(id, open) {
    const panel = $("#" + id);
    const visible = open === undefined ? panel.hidden : open;
    panel.hidden = !visible;
    const control = id === "standards-panel" ? $("#standards-toggle") : $("#compare-toggle");
    control.setAttribute("aria-expanded", String(visible));
    if (visible) panel.scrollIntoView({ block: "nearest", behavior: "auto" });
  }
  function renderReview() {
    const incomplete = state.scenario === "incomplete";
    const reviewing = state.scenario === "reviewing";
    const empty = state.scenario === "empty";
    const hasResult = !incomplete && !reviewing && !empty;
    const repaired = state.scenario === "repaired";
    const draft = repaired ? drafts.repaired : drafts.original;
    const findings = inspectFixture(draft);
    $("#scenario").value = state.scenario;
    $(".task-pass").hidden = empty;
    $("#work-surface").hidden = !hasResult;
    $("#incomplete-panel").hidden = !incomplete;
    $("#phase-panel").hidden = !reviewing && !empty;
    $("#adjustment-row").hidden = !hasResult;
    $("#lens-feedback").hidden = !hasResult || !$("#lens-feedback").textContent;
    if (!hasResult) {
      togglePanel("standards-panel", false);
      togglePanel("compare-panel", false);
    }
    $("#phase-title").textContent = empty ? "Start with a selected document." : "Independent reviews";
    $("#phase-description").textContent = empty
      ? "The proposed host experience would use a selected artifact and approved task context. Here, open the fictional example; no files are selected or read."
      : "Each reviewer in the current protocol starts before seeing the others’ findings. This proposed interface would report actual progress, but no review is running here.";
    $("#phase-list").hidden = empty;
    $("#phase-example").innerHTML = `${empty ? "Open the fictional example" : "Show a completed example"} ${icon("arrow")}`;
    $("#decision-line").className = `decision-line${!hasResult ? " incomplete" : repaired ? " ready" : ""}`;
    $("#decision-line svg use").setAttribute("href", incomplete ? "#incomplete" : repaired ? "#check" : "#change");
    $("#decision-label").textContent = incomplete ? "Review incomplete" : repaired ? "Ready within the example’s scope" : "Changes needed";
    $("#review-title").textContent = incomplete ? "The example review is incomplete." : repaired ? "The recommendation now stays within the evidence." : "The recommendation goes beyond the evidence.";
    $("#review-summary").textContent = incomplete ? "An invalid response must not quietly become an approval." : repaired ? "The missing price remains explicit. The recommendation uses what is actually supplied." : "Two targeted changes bring it back to the brief. The useful comparison can stay.";
    if (reviewing || empty) {
      $("#decision-label").textContent = reviewing ? "Review in progress · example" : "No work selected · example";
      $("#decision-line svg use").setAttribute("href", reviewing ? "#source" : "#arrow");
      $("#review-title").textContent = reviewing ? "What a review in progress could look like." : "Select the work to review.";
      $("#review-summary").textContent = reviewing ? "This is a static illustration, not a queued or running model job." : "No document picker or upload is connected to this illustration.";
    }
    $("#version-name").textContent = draft.name;
    $("#document-status").textContent = repaired ? "Prewritten repaired example" : "Original draft";
    $("#action-count").textContent = repaired ? "No required edits" : `${findings.length} issues`;
    $("#actions-title").textContent = repaired ? "What changed" : "What needs to change";
    $("#draft-content").innerHTML = draft.paragraphs.map(paragraph => {
      let safe = escapeText(paragraph);
      if (!repaired) {
        safe = safe.replace("Tool B is $19.", "<mark>Tool B is $19.</mark>")
          .replace("We’ll start the rollout next Monday.", "<mark>We’ll start the rollout next Monday.</mark>");
      } else {
        safe = safe.replace("Tool B has no supplied price.", '<span class="resolved">Tool B has no supplied price.</span>');
      }
      return `<p>${safe}</p>`;
    }).join("");
    $("#findings").innerHTML = repaired
      ? `<div class="clear-result"><div class="clear-icon">${icon("check")}</div><h3>The intent stayed intact.</h3><p>A useful recommendation, without an invented price or commitment.</p><ul><li>${icon("check")}All three options remain accounted for.</li><li>${icon("check")}The selected option has a supplied price within budget.</li><li>${icon("check")}Unknown information stays unknown.</li><li>${icon("check")}No rollout date is promised.</li></ul></div>`
      : findings.map((finding, index) => `<article class="finding"><div class="finding-heading"><span class="finding-number">${index + 1}</span><h3>${escapeText(finding.title)}</h3></div><p>${escapeText(finding.body)}</p><p class="basis">${finding.source ? '<a href="#source-details" data-source-link>' : ""}${escapeText(finding.basis)}${finding.source ? "</a>" : ""}</p></article>`).join("");
    $("#preserve-section").hidden = repaired;
    $("#repair-button").innerHTML = `${repaired ? "Compare with the original" : "Show the repaired example"} ${icon("arrow")}`;
    $("#action-boundary").textContent = repaired
      ? "Prewritten text, not an executed repair. Readiness is not permission to publish."
      : "A scripted preview, not an agent editing your files.";
  }
  function showOriginal() {
    state.scenario = "original";
    renderReview();
    $("#review-title").focus();
    announce("Showing the original fictional example.");
  }
  function openSources(focus = false) {
    $("#source-details").open = true;
    $("#source-details").scrollIntoView({ block: "center" });
    if (focus) {
      $("#source-b").tabIndex = -1;
      $("#source-b").focus({ preventScroll: true });
    }
  }
  $("#scenario").addEventListener("change", event => {
    state.scenario = event.target.value;
    renderReview();
    announce(`Showing ${event.target.selectedOptions[0].textContent.toLowerCase()} fictional state.`);
  });
  $("#repair-button").addEventListener("click", () => {
    state.scenario = state.scenario === "repaired" ? "original" : "repaired";
    renderReview();
    announce(state.scenario === "repaired" ? "Showing the prewritten repaired example. No file was edited." : "Showing the original example.");
  });
  $("#return-example").addEventListener("click", showOriginal);
  $("#phase-example").addEventListener("click", showOriginal);
  $("#standards-toggle").addEventListener("click", () => togglePanel("standards-panel"));
  $("#compare-toggle").addEventListener("click", () => togglePanel("compare-panel"));
  document.querySelectorAll("[data-close]").forEach(button => button.addEventListener("click", () => {
    togglePanel(button.dataset.close, false);
    (button.dataset.close === "standards-panel" ? $("#standards-toggle") : $("#compare-toggle")).focus();
  }));
  $("#exploration-toggle").addEventListener("click", () => {
    state.exploration = !state.exploration;
    $("#review-basis-label").textContent = state.exploration ? "Early exploration" : "Decision brief";
    $("#exploration-toggle").setAttribute("aria-pressed", String(state.exploration));
    $("#lens-feedback").hidden = false;
    $("#lens-feedback").textContent = state.exploration
      ? "Exploration allows alternatives, not invented facts. The supplied-price and no-commitment constraints still apply. This is a per-example choice, not a saved preference."
      : "Decision-brief lens restored. The supplied constraints still apply.";
  });
  document.addEventListener("click", event => {
    if (event.target.closest("[data-source-link]")) {
      event.preventDefault();
      openSources(true);
    }
  });
  window.addEventListener("hashchange", () => {
    if (location.hash === "#source-details" || location.hash === "#source-b") openSources(true);
  });
  for (const id of ["scenario-control", "standards-toggle", "repair-button"]) $("#" + id).hidden = false;
  renderReview();
  if (location.hash === "#source-details" || location.hash === "#source-b") openSources();
})();
