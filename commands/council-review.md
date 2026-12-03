---
description: Review a text file with four reviewers and separate synthesis. Returns SHIP / REVISE / HOLD / INCOMPLETE.
---

# Council Review

Run the Agent Council against a text artifact using `council_review` from this plugin's MCP server, `plugin:agent-council:agent-council`. Do not select an identically named tool from another server. Four reviewers read independently, cross-read once, and pass their findings to a separate Adjudicator. Code enforces the verdict.

## Pre-conditions

The bundled MCP server needs Python on PATH and `mcp>=1.0` installed in that interpreter. The plugin supplies its own Council source; a global Council package is not required. Its default configuration selects authenticated `claude_cli` / `sonnet` with a labelled neutral review brief and no personal templates. Use a user-supplied configuration when available. Do not silently switch providers, install dependencies, or change credentials.

## Invocation

If the user mentions a file path, resolve it to an absolute path and call `council_review(artifact_path=<absolute path>, tier=1)`. Pass the user's selected `config` path if supplied. Pass relevant supplied purpose, audience, constraints and support as `review_brief`; do not invent missing support or personal preferences.

Without an explicit brief, let the selected config default apply. Do not require a personal corpus or setup questionnaire. A supplied per-run brief replaces config `review_brief` but does not remove role-specific context. After the review, adjustments are optional, not prerequisites to showing value. Do not claim personal voice, goals or source verification were assessed when their material was absent.

If they say "this file" or "current artifact" without naming one: ask which file they mean. Do not assume.

Use tier 1 unless the user explicitly says otherwise. If the MCP tool is unavailable, report the missing server/dependency and refer to `mcp/README.md`; do not substitute a standalone Skill or an ambient Council executable and present it as this run.

## Output

Print the verdict (`SHIP` / `REVISE` / `HOLD` / `INCOMPLETE`), the adjudicator's returned reasoning, and each deliberator's submitted findings. If `REVISE`, surface the revision brief as a numbered list the user can act on. Keep optional suggestions and choices to preserve separate. These are submitted review records, not hidden thinking.

If the verdict is `HOLD`, do NOT propose fixes — the Council blocked for a reason; surface the blockers and let the user decide.

If the verdict is `SHIP` with concerns, list the concerns inline but make clear the artifact passed.

For `INCOMPLETE`, explain the returned failure and do not imply approval. A verdict does not authorise publishing or edits.

After a returned verdict, mention that review records were written to the configured logging/archive paths. Do not claim persistence if the tool failed before returning.
