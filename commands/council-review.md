---
description: Review a text file with four reviewers and separate synthesis. Returns SHIP / REVISE / HOLD / INCOMPLETE.
---

# Council Review

Run the Agent Council against a text artifact using `council_review` from this plugin's MCP server, `plugin:agent-council:agent-council`. Do not select an identically named tool from another server. Four reviewers read independently, cross-read once, and pass their findings to a separate Adjudicator. Code enforces the verdict.

## Pre-conditions

The bundled MCP server needs Python on PATH and `mcp>=1.0` installed in that interpreter. The plugin supplies its own Council source; a global Council package is not required. Its default configuration selects authenticated `claude_cli` / `sonnet` with a labelled neutral review brief and no personal templates. Use a user-supplied configuration when available. Do not silently switch providers, install dependencies, or change credentials.

For custom/generated configs, validate with the interpreter that launches this
server, not a separate ambient YAML parser. The example uses the built-in YAML
subset; richer YAML needs the existing optional `yaml` extra in that environment.

## Invocation

If the user mentions a file path, resolve it to an absolute path and call `council_review(artifact_path=<absolute path>, tier=1)`. Pass the user's selected `config` path if supplied. Pass relevant supplied purpose, audience, constraints and support as `review_brief`; do not invent missing support or personal preferences.

Without an explicit brief, let the selected config default apply. Do not require a personal corpus or setup questionnaire. A supplied per-run brief replaces config `review_brief` but does not remove role-specific context. After the review, adjustments are optional, not prerequisites to showing value. Do not claim personal voice, goals or source verification were assessed when their material was absent.

If they say "this file" or "current artifact" without naming one: ask which file they mean. Do not assume.

Prepare the input independently of the output JSON schema: asking reviewers for
JSON does not make their input visual, executable or source-verified. This entry
reviews captured text; name any uninspectable visual or other modality.
Where claims depend on sources, tests or fixtures, include directly relevant,
already-permitted passages in the supplied brief/context. Give a bounded
inventory of supplied passages versus linked-only/unavailable support, with
revision/date and check scope. Do not harvest directories, run tests, browse or
gain new access merely to prepare a review. Missing reviewer access limits the
assessment; it does not automatically require hedging an accurate artifact.

Use tier 1 unless the user explicitly says otherwise. If the MCP tool is unavailable, report the missing server/dependency and refer to `mcp/README.md`; do not substitute a standalone Skill or an ambient Council executable and present it as this run.

## Output

Keep the original verdict (`SHIP` / `REVISE` / `HOLD` / `INCOMPLETE`), span/hash, adjudicator's returned reasoning and each deliberator's submitted findings visible. Label the rationale as model explanation plus any runtime enforcement commentary, not a policy computation. Do not infer a base policy outcome from prose or missing fields in this legacy response. These are submitted review records, not hidden thinking.

Before the final handoff, apply [the public operator-audit guide](../docs/auditing-output.md) to the captured artifact/version, effective brief and supplied support. Use only the selected run's archive/capture within existing host approval. If unavailable, disclose the gap; do not silently substitute the current file, retrieve sources or search a private corpus. No extra Council round, provider call or extension is required.

Audit actual audience/purpose, coherence, genuine examples, grounding, necessary versus optional edits, supplied voice, hierarchy and useful next action. Check proposed repairs and claimed strengths as well as objections. Quote the criticized passage and counter-context before accepting a contradiction: omissions, declarations and comments are not contradictory execution evidence. Inspect rendered evidence for visual claims or leave them unassessed.

Check replacement facts, versions/pins, commitments and qualifiers, and praise,
against supplied support before recommending application. Revise or withhold
unsupported replacements rather than automatically weakening accurate originals.
Dated personal goals are background unless their currency and applicability to
this task are established; old scores do not establish present priorities.

Keep a separate labelled **Host assessment (self/assisted)** of consequential findings, repairs and strengths as supported/unsupported/uncertain, with grounds and reader impact. This assessment must not replace or relabel the original Council verdict. Missing context is not a proven defect; do not invent criticism or treat reviewer agreement as verification.

For `REVISE`, show the submitted required brief separately from the audited supported changes; identify unsupported/uncertain suggestions rather than blindly recommending them. Keep optional ideas and supported choices to preserve separate. If `HOLD`, surface blockers and the host evidence assessment for the user's decision; do not initiate repairs or propose an automatic fix. If `SHIP` with concerns, keep the original pass visible without equating it with task completion.

For `INCOMPLETE`, explain the returned failure and do not imply approval. A verdict does not authorise publishing or edits.

After a returned verdict, mention that review records were written to the configured logging/archive paths. Do not claim persistence if the tool failed before returning.

End with the useful next action and consequential evidence gaps. This command remains review-only: do not edit files, rerun, publish or act on model permission text unless the user separately authorises that action. The verified bundled MCP identity above remains required for the original run.
