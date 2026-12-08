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

  function openLinkedRecord() {
    const id = location.hash.slice(1);
    const target = document.getElementById(id);
    if (target instanceof HTMLDetailsElement) target.open = true;
  }
  openLinkedRecord();
  window.addEventListener("hashchange", openLinkedRecord);

  const root = document.querySelector("#council-loop");
  if (!root) return;
  const panel = document.querySelector("#loop-panel");
  const paper = document.querySelector("#loop-paper");
  const next = document.querySelector("#loop-next");
  const back = document.querySelector("#loop-back");
  const order = ["article", "review", "share", "decide", "revise"];
  const labels = {article: "Article", review: "Review", share: "Share", decide: "Decide", revise: "Revise", voice: "Your voice"};
  const nextLabels = ["See the reviews", "Share the findings", "See the decision", "See the revision"];
  const state = {stage: "article", role: "evidence", exchange: "precision", change: "claim", proposal: "", accepted: false};
  const featured = {
    skeptic: {index: 2, passage: "A shorter handling time means customers get their problems solved sooner."},
    evidence: {index: 0, passage: "Average handling time fell by 40 percent, without a drop in quality."},
    voice_identity: {index: 0, passage: "This is a paradigm shift"},
    strategy: {index: 0, passage: "extend the assistant to all support queues next month."}
  };
  const exchanges = {
    precision: {role: "skeptic", index: 0, title: "The notes report a median", summary: "Skeptic picks up Evidence's measurement distinction and checks it against source S1.", passage: featured.evidence.passage},
    outcome: {role: "evidence", index: 3, title: "The pilot did not measure customer resolution time", summary: "Evidence adds Skeptic's customer-outcome concern as a standalone finding.", passage: featured.skeptic.passage}
  };
  const changes = {
    claim: {before: "Average handling time fell by 40 percent, without a drop in quality.", after: "Quality remains an open question.", passage: "Quality remains an open question."},
    scope: {before: "extend the assistant to all support queues next month.", after: "I would continue with a bounded billing pilot rather than recommend an all-queue rollout.", passage: "I would continue with a bounded billing pilot"},
    voice: {before: "This is a paradigm shift in the way support teams unlock value.", after: "People still have to notice the exception.", passage: "People still have to notice the exception."}
  };
  let data;
  try {
    data = JSON.parse(document.querySelector("#recorded-review").textContent);
    for (const [id, item] of Object.entries(featured)) {
      const role = data.roles.find(record => record.id === id);
      if (!role?.r1?.findings?.[item.index]) throw new Error(`Missing recorded first review: ${id}`);
    }
    for (const item of Object.values(exchanges)) {
      if (!data.roles.find(role => role.id === item.role)?.r2?.findings?.[item.index]) {
        throw new Error("Missing recorded cross-read finding");
      }
    }
  } catch (error) {
    const message = document.querySelector("#loop-error");
    message.hidden = false;
    message.textContent = "The recorded review could not be loaded. Use the complete text trail below; no review has been started.";
    console.error("Council loop data failed", error);
    return;
  }

  const text = (selector, value) => { panel.querySelector(selector).textContent = value; };
  const link = (selector, anchor) => { panel.querySelector(selector).href = root.dataset.trail + anchor; };
  const normalize = value => value.replace(/[‘’]/g, "'").replace(/[“”]/g, '"').replace(/\s+/g, " ").trim();
  function showDocument(revised, passage = "") {
    paper.replaceChildren(document.querySelector(revised ? "#revision-copy" : "#draft-copy").content.cloneNode(true));
    document.querySelector("#document-version").textContent = revised ? "Proposed revision · v2 · not re-reviewed" : "Original · v1";
    paper.scrollTop = 0;
    const target = passage && [...paper.querySelectorAll("p")].find(p => normalize(p.textContent).includes(normalize(passage)));
    if (target) {
      target.classList.add("active-passage");
      paper.scrollTop = target.getBoundingClientRect().top - paper.getBoundingClientRect().top + paper.scrollTop - 20;
    }
    document.querySelector("#passage-note").textContent = target
      ? "Highlighted passage connects to the selected comment."
      : "The full article stays here as you explore the review.";
  }
  function selected(selector, key, value) {
    panel.querySelectorAll(selector).forEach(button => button.setAttribute("aria-pressed", String(button.dataset[key] === value)));
  }
  function renderReview() {
    const role = data.roles.find(item => item.id === state.role);
    const item = featured[state.role];
    const finding = role.r1.findings[item.index];
    selected("[data-role]", "role", state.role);
    text("#comment-role", `${role.name} · recorded R1`);
    text("#comment-score", `${role.r1.score}/5 · ${role.r1.would_block ? "blocks" : "does not block"}`);
    text("#comment-concern", finding.concern);
    text("#comment-resolution", finding.resolution);
    text("#comment-basis", finding.basis);
    text("#comment-full", `Read all ${role.r1.findings.length} ${role.name} findings`);
    link("#comment-full", `#r1-${role.id}`);
    showDocument(false, item.passage);
  }
  function renderExchange() {
    const item = exchanges[state.exchange];
    const role = data.roles.find(record => record.id === item.role);
    selected("[data-exchange]", "exchange", state.exchange);
    text("#exchange-title", item.title);
    text("#exchange-summary", item.summary);
    text("#exchange-reviewer", `${role.name} · recorded R2`);
    text("#exchange-concern", role.r2.findings[item.index].concern);
    link("#exchange-full", `#r2-${role.id}`);
    showDocument(false, item.passage);
  }
  function renderChange() {
    const item = changes[state.change];
    selected("[data-change]", "change", state.change);
    text("#change-before", item.before);
    text("#change-after", item.after);
    showDocument(true, item.passage);
  }
  function voiceMessage() {
    text("#voice-preview", state.accepted
      ? `Preview v2 adds: “${state.proposal}” Nothing has been saved.`
      : "V1 unchanged. A proposed preference needs your approval before a real file update.");
  }
  function render(stage, announce = true) {
    const oldHeight = panel.getBoundingClientRect().height;
    state.stage = stage;
    panel.replaceChildren(document.querySelector(`#panel-${stage}`).content.cloneNode(true));
    root.querySelectorAll("[data-stage]").forEach(item => {
      if (item.dataset.stage === stage) item.setAttribute("aria-current", "step");
      else item.removeAttribute("aria-current");
    });
    const index = order.indexOf(stage);
    document.querySelector("#loop-position").textContent = index < 0 ? "Optional next step · voice context" : `${labels[stage]} · ${index + 1} of 5`;
    back.hidden = index === 0;
    next.hidden = index < 0 || index === order.length - 1;
    if (!next.hidden) next.textContent = nextLabels[index] + " →";
    if (stage === "review") renderReview();
    else if (stage === "share") renderExchange();
    else if (stage === "revise") renderChange();
    else if (stage === "decide") {
      showDocument(false, featured.evidence.passage);
      link("#decision-full", "#decision");
    } else if (stage === "voice") {
      showDocument(true, changes.voice.passage);
      link("#voice-full", "#your-voice");
      if (state.proposal) panel.querySelector("#voice-proposal").value = state.proposal;
      if (state.accepted) voiceMessage();
    } else showDocument(false);
    if (announce) announcer.textContent = `${labels[stage]} selected. ${panel.querySelector("h2").textContent}`;
    if ((document.activeElement === next && next.hidden) || (document.activeElement === back && back.hidden)) {
      panel.querySelector("h2").tabIndex = -1;
      panel.querySelector("h2").focus({preventScroll: true});
    }
    // Keep rapid step changes readable without simulating a model operation.
    if (oldHeight && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
      panel.animate([{opacity: .5}, {opacity: 1}], {duration: 160});
    }
  }
  function go(stage) {
    if (!labels[stage]) return;
    if (location.hash !== "#" + stage) history.pushState(null, "", "#" + stage);
    render(stage);
  }
  root.addEventListener("click", event => {
    const navigation = event.target.closest("[data-stage], [data-go]");
    if (navigation) {
      event.preventDefault();
      go(navigation.dataset.stage || navigation.dataset.go);
      return;
    }
    const role = event.target.closest("[data-role]");
    if (role) { state.role = role.dataset.role; renderReview(); announcer.textContent = `${role.textContent} first review selected.`; }
    const exchange = event.target.closest("[data-exchange]");
    if (exchange) { state.exchange = exchange.dataset.exchange; renderExchange(); announcer.textContent = "Recorded exchange selected."; }
    const change = event.target.closest("[data-change]");
    if (change) { state.change = change.dataset.change; renderChange(); announcer.textContent = "Author change selected. Revision not re-reviewed."; }
    if (event.target.closest("#preview-preference")) {
      const input = panel.querySelector("#voice-proposal");
      const value = input.value.trim();
      input.setCustomValidity(value ? "" : "Write a proposed preference, or choose Keep v1.");
      if (!input.reportValidity()) return;
      state.proposal = value;
      state.accepted = true;
      voiceMessage();
    }
    if (event.target.closest("#keep-voice")) {
      state.accepted = false;
      voiceMessage();
    }
  });
  root.addEventListener("input", event => {
    if (event.target.id === "voice-proposal") {
      event.target.setCustomValidity("");
      state.proposal = event.target.value;
      state.accepted = false;
      voiceMessage();
    }
  });
  next.addEventListener("click", () => go(order[order.indexOf(state.stage) + 1]));
  back.addEventListener("click", () => go(state.stage === "voice" ? "revise" : order[order.indexOf(state.stage) - 1]));
  const aliases = {"first-reviews": "review", "cross-read": "share", decision: "decide", revision: "revise", "your-voice": "voice", "source-details": "article"};
  function fromHash() {
    const key = location.hash.slice(1);
    render(labels[key] ? key : aliases[key] || "article");
  }
  window.addEventListener("hashchange", fromHash);
  window.addEventListener("popstate", fromHash);
  fromHash();
})();
