// Run with a Playwright page already open on the locally built /walkthrough/.
// This checks presentation only: no provider calls, uploads or profile writes.
async (page) => {
  const url = new URL(page.url());
  if (!url.pathname.endsWith("/walkthrough/")) throw new Error("Open the built walkthrough first.");
  url.hash = "";
  const results = [];
  const errors = [];
  const writes = [];
  const onError = error => errors.push(String(error));
  const onRequest = request => { if (!["GET", "HEAD"].includes(request.method())) writes.push(request.method()); };
  page.on("pageerror", onError);
  page.on("request", onRequest);
  const assert = (condition, message) => { if (!condition) throw new Error(message); };
  try {
    for (const viewport of [{width: 1365, height: 900}, {width: 390, height: 844}]) {
      await page.setViewportSize(viewport);
      await page.goto(url.href);
      await page.waitForSelector("#loop-next:not([hidden])");
      await page.locator('[data-stage="review"]').click();
      for (const [role, index] of [["skeptic", 2], ["evidence", 0], ["voice_identity", 0], ["strategy", 0]]) {
        await page.locator(`[data-role="${role}"]`).click();
        const expected = await page.evaluate(({role, index}) => JSON.parse(document.querySelector("#recorded-review").textContent).roles.find(r => r.id === role).r1.findings[index].concern, {role, index});
        assert(await page.locator("#comment-concern").textContent() === expected, `Wrong recorded comment for ${role}`);
        assert(await page.locator("#loop-paper .active-passage").count() === 1, `Missing ${role} passage`);
        const visible = await page.locator("#loop-paper .active-passage").evaluate(el => {
          const p = el.closest("#loop-paper").getBoundingClientRect(), r = el.getBoundingClientRect();
          return r.top >= p.top - 1 && r.top < p.bottom;
        });
        assert(visible, `Selected ${role} passage did not scroll into the article pane`);
      }
      await page.locator("#loop-next").click();
      for (const exchange of ["precision", "outcome"]) {
        await page.locator(`[data-exchange="${exchange}"]`).click();
        assert(await page.locator("#exchange-concern").textContent(), "Missing cross-read response");
        assert(await page.locator("#loop-paper .active-passage").count() === 1, "Missing shared-finding passage");
      }
      await page.locator("#loop-next").click();
      assert((await page.locator(".loop-verdict").textContent()).includes("REVISE"), "Wrong final recorded verdict");
      await page.locator("#loop-next").click();
      assert(await page.locator("#loop-next").isHidden(), "Unrecorded next review must not be simulated");
      assert((await page.locator(".loop-stop").textContent()).includes("not recorded"), "Missing stopping boundary");
      for (const change of ["claim", "scope", "voice"]) {
        await page.locator(`[data-change="${change}"]`).click();
        assert((await page.locator("#document-version").textContent()).includes("v2"), "Wrong article version");
        assert(await page.locator("#loop-paper .active-passage").count() === 1, "Missing revised passage");
      }
      await page.locator('[data-stage="voice"]').click();
      await page.locator("#voice-proposal").fill("  ");
      await page.locator("#preview-preference").click();
      assert(await page.locator("#voice-proposal").evaluate(el => !el.checkValidity()), "Empty preference incorrectly accepted");
      await page.locator("#voice-proposal").fill("<em>Keep the human check concrete.</em>");
      await page.locator("#preview-preference").click();
      assert((await page.locator("#voice-preview").textContent()).includes("<em>Keep"), "Preference should remain literal text");
      assert(await page.locator("#voice-preview em").count() === 0, "Preference was interpreted as markup");
      await page.locator("#keep-voice").click();
      assert((await page.locator("#voice-preview").textContent()).includes("V1 unchanged"), "Rejection did not preserve v1");
      await page.reload();
      assert(!(await page.locator("#voice-proposal").inputValue()).includes("<em>"), "Transient preference survived reload");
      await page.locator('[data-stage="article"]').focus();
      await page.keyboard.press("Enter");
      assert((await page.locator("#loop-position").textContent()).includes("Article"), "Keyboard stage navigation failed");
      assert(await page.locator("#loop-back").isHidden(), "First stage has no previous step");
      assert(!(await page.evaluate(() => document.documentElement.scrollWidth > innerWidth)), "Page overflows horizontally");
      results.push({viewport, stages: 5, reviewers: 4, exchanges: 2, revisionChoices: 3, voicePreview: "approved/rejected/empty/literal/reset checked"});
    }
    const noJs = await page.context().browser().newContext({javaScriptEnabled: false});
    try {
      const fallback = await noJs.newPage();
      await fallback.goto(url.href);
      await fallback.getByRole("link", {name: "Read the complete article and every review without JavaScript."}).click();
      await fallback.locator("#r1-evidence > summary").click();
      assert((await fallback.locator("#r1-evidence .trace-finding").count()) === 4, "No-JS complete trail is unavailable");
    } finally { await noJs.close(); }
    assert(errors.length === 0, errors.join("\n"));
    assert(writes.length === 0, "Presentation made a network write");
    return {results, errors, networkWrites: writes, noJsTrail: "passed"};
  } finally {
    page.removeListener("pageerror", onError);
    page.removeListener("request", onRequest);
  }
};
