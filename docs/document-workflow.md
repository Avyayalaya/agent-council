---
title: Review and revise a document
layout: default
nav_order: 3
---
# Review and revise a document

Use the local `revise` command from Copilot CLI/Agency or a terminal to run one
bounded document workflow. It reviews the selected text, assesses its content
criteria, proposes a revision when required, reviews that revision and writes
the result beside the captured versions. **The original file is never
overwritten.** Applying a proposal or publishing it is a separate user/host action.

One recorded full path completed on Windows, Python 3.13 and the existing
`copilot_acp` profile with Copilot CLI `1.0.119` and explicit `claude-sonnet-5`.
The command uses the selected configuration directly; it does not switch
providers, import another account or upgrade a CLI. Other runtime/client
combinations are not qualified merely because they accept the same command.

## Start with one document and its brief

Install this source in a selected Python environment using the root README.
This CLI host requires the already authorized Copilot ACP text-only profile;
other runtime types are rejected before inference. Follow the version and
authentication requirements in `docs/copilot-acp.md`.
No MCP server is needed for this command.

Save a short UTF-8 `brief.md` explaining the audience, intended decision, scope
and important constraints. Supply source passages when claims depend on them.
A bare URL is not source content. The host can assemble this brief from the
current request; it must not invent preferences, goals or permission.

First inspect the actual interpreter/package path, selected runtime and budget:

```powershell
python -m agent_council revise .\article.md --config .\council.yaml --brief-file .\brief.md --record-dir .\local-task-records --source-file .\source-notes.md --dry-run
```

`--dry-run` reads the named inputs and returns scope/metadata only. It does not
construct a model runtime, make model calls or create records. Check
`engine_path` so an unrelated global installation is not mistaken for this one.
Use your environment's absolute Python path when the host has multiple Pythons.

When proposal generation and the model/data scope are authorized:

```powershell
python -m agent_council revise .\article.md --config .\council.yaml --brief-file .\brief.md --record-dir .\local-task-records --source-file .\source-notes.md --allow-proposals
```

The explicit flag permits this invocation's producer proposals within the
caller's actual authority. It is not authentication, a filesystem sandbox or a
way for an AI-provided boolean to bypass the host's tool approvals. A host must
only invoke it when the user has asked for revision, not review alone.

## What the workflow does

1. Capture the selected document and retain its original-byte hash.
2. Run the existing Council protocol on that version.
3. Assess each content criterion with the same configured runtime, recording
   the result as **reviewer judgment**, not independent verification. Compare
   the source bytes separately in local host code.
4. On an actionable REVISE, ask a text-only producer to return a complete
   proposed revision. Only required changes drive this handoff; optional
   suggestions are not mandatory edits.
5. Capture and review the proposal. Stop at a bounded result and write a report.

The first file to open is the printed `<record-dir>/<task-id>/report.md`.
`task.json` retains the criteria, versions, verdicts and check kinds.
`v001.txt` is the original capture; `v002.txt`, when present, is the revised
capture. `repair-001.txt` retains the producer proposal even if a later stale
or cancellation check stops the run. `host-check-*.json` and
`host-proposal-*.json` retain the actual host-model inputs and responses.
Keep this directory private when it contains private work.

**Complete means SHIP plus all essential criteria met within the recorded
checks.** A model-assessed criterion remains a model judgment even when marked
met. This is not a guarantee of factual truth, expert approval or business
outcomes. The writer still decides whether to use the result.

The command does not apply the proposed text to the original, publish, browse,
contact third parties or update voice/memory. Configured review-role context
still reaches Council. The producer receives the captured document, effective
brief, task/evidence and required revision brief; it does not harvest additional
files or automatically load private role corpora.

## Criteria and evidence

Without a requirements file, one labelled host-default content criterion asks
whether the document meets the supplied brief. This host uses that brief
directly rather than silently selecting a decision-brief standards pack for
every kind of writing.

For explicit requirements, pass `--requirements-file criteria.json`:

```json
[
  {
    "id": "recommendation",
    "text": "Recommend the next bounded pilot",
    "criterion": "The recommendation stays within supplied evidence and names unresolved questions",
    "essential": true,
    "kind": "content"
  }
]
```

`id`, `text` and `criterion` are required; `essential` defaults true and `kind`
defaults content. The file's origin is recorded as a caller declaration, not
proof that each sentence was written by the user. Extra fields—including
permission booleans, fabricated check results and origin overrides—are rejected.
The host always adds its source-preservation constraint.

An action criterion such as “no vendor was contacted” remains **unassessed**:
this document host cannot certify external actions from an article or model
statement. Such an essential criterion prevents completion even if Council
returns SHIP. Use the existing trusted Python callback interface when a real
host has the required execution evidence.

Repeat `--source-file` for selected UTF-8 support files. Their captured content
reaches the configured model and is retained in the task record. The selected
provider's data handling still applies; local orchestration is not local inference.

## Budgets, stops and errors

The default is one initial review and at most one producer revision plus
re-review. A clean initial review uses nine Council calls and one content-check
call. A full one-revision path can use **21 model calls before Council's existing
schema reprompts**. Each Council response can receive its existing single
schema reprompt. A malformed host-check or producer response also receives at
most one schema-repair prompt, with both attempts retained. Exhausted schema
failure or any runtime failure stops explicitly; there is no runtime retry or
whole-workflow retry. The one-revision upper bound is 42 responses if every
per-response schema repair is used, still within the total time budget.

`--max-repairs 2` permits at most two revisions/three reviews when explicitly
chosen. `--timeout-seconds` bounds the complete workflow; default 1200 seconds.
The runtime's own per-call timeout also applies. No repair starts without room
for its re-review. Ctrl+C cancels and retains available task records.

The existing task stops remain visible: HOLD/needs-decision, INCOMPLETE,
unmet or unassessed requirements, stale source, cancellation, exhausted budget,
repair limit and nonprogress. A changed source is not overwritten. SHIP with
unmet criteria does not trigger a speculative repair or become complete.

Exit 0 means complete within recorded checks; 1 means work/decision remains;
2 preserves a HOLD outcome; 3 means incomplete/cancelled/stale/budget exhausted;
4 means missing selected document; 5 means invalid preparation/configuration.
Unexpected programming failures still propagate. Use `--json` for the full
task record, which may contain private supplied context.

## Host integration

The `document-revision` Skill is an invocation recipe for an existing host with
its own permissions and selected Python installation. It is not a connected
browser service or a new MCP authorization surface. The current MCP
`council_task_review` remains one review, zero repairs and no deserialized
producer authority.

For Python integration, `DocumentHost` wraps the existing `TaskWorkflow`.
Use `document_task()` to construct the protected task, and construct
`RepairAuthority` only after the actual host decision. The host reuses
`Council.adapter` for both content judgments and text proposals. There are no
new default reviewer rounds or changes to verdict policy.

Offline tests exercise the complete path, sound-work restraint, unassessed
actions, invalid model outputs, stale-source preservation and cancellation.
Live qualification is a separate opt-in check, not implied by offline tests.

## Read the recorded example

The [fictional budget-note example](../examples/document-workflow/README.md)
retains the actual reviews, producer response, proposal and criterion checks.
At code revision `a3c5b7f7e82c507780be7b572373830091c7cbd6`, one run completed
REVISE -> proposal -> SHIP in 195.86 seconds and 21 model requests. Only the
incorrect `$50` subtotal changed to `$60`; the source stayed unchanged.
Earlier HOLD and malformed-check stops are disclosed in the same record.

The initial checker incorrectly marked the subtotal criterion `met` even while
its explanation described the error. Council's REVISE stopped that initial
version from completing; the final proposal was also inspected against the
closed fixture. **Schema validity does not establish judgment accuracy.**
The example qualifies one supervised operational path, not general fact
verification, broad reliability or unassisted customer use.
