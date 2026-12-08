---
title: Task workflow
layout: default
nav_order: 4
---

# Task records and bounded producer handoffs

**Available on public main as an opt-in Python integration layer.**
The local [document workflow](https://avyayalaya.github.io/agent-council/docs/document-workflow.html) provides a concrete host for
content checks and bounded text proposals; custom integrations still own their
callbacks and authority. Bounded public review cohorts have completed; broader quality and reliability
limits remain in [the runtime evidence](copilot-acp.md#evidence-boundary).
The existing `Council.run()`, CLI `review` and MCP `council_review` behavior is
unchanged. This opt-in Python wrapper adds task accounting and a local readable
report. It does not give the review runtime tools or turn a verdict into permission.

## Run first

From a clone with its `src` on `PYTHONPATH`, use your existing loaded config and
the public Python entry:

```python
import asyncio
from pathlib import Path
from agent_council import Council
from agent_council.config import load_config
from agent_council.task import Requirement, TaskSpec, TaskWorkflow

config_path = Path("council.yaml").resolve()
task = TaskSpec(
    intent="Compare the supplied alternatives without inventing missing facts",
    requirements=(
        Requirement("coverage", "Cover all supplied alternatives", "user:assignment",
                    "Every supplied alternative has a comparison entry"),
    ),
)
async def main():
    record = await TaskWorkflow(
        Council(load_config(config_path), config_path.parent),
        Path("local-task-records"),  # write location selected by the trusted host
    ).run(Path("comparison.md"), task)
    print(record["state"], Path("local-task-records") / task.task_id / "report.md")

asyncio.run(main())
```

This runs the normal configured Council immediately, captures the selected
artifact and writes `<record_dir>/<task_id>/task.json` and `report.md`.
No questionnaire or producer is required. With no host checks, criteria are
explicitly **unassessed**, even if Council says SHIP; this first run cannot
certify assignment completion. Normal runtime authentication and provider
cost/data-sharing rules still apply. Use only a separately authorised runtime;
the Copilot qualification limitations remain in [the runtime guide](copilot-acp.md).

MCP clients can use
`council_task_review(artifact_path, intent=None, requirements=None, constraints=None,
evidence=None, config=None, review_brief=None)`. It returns `{"task": ..., "report": ...}`.
Requirement/constraint objects have `id`, `text`, `origin`, `criterion`,
optional `essential` (defaults true) and `kind` (`content` or `action`).
Source objects have `id`, `passage`, `origin`, `reference`; a URL alone is not
supplied passage content. Omitted intent uses a labelled default.

This MCP entry performs **one review only**, with no producer, completion-check
callback or repair authority. Model-supplied status or permission fields do
not become checks or authority. Unknown requirement fields are rejected.
The host chooses `COUNCIL_TASK_DIR`; otherwise records go into `council_tasks`
beside the configured Council log. The host's existing tool/path approval
boundary still governs reads, writes and configuration selection. There is no
new path approval, external-action or publication grant.

## Completion, authority and repair are different

`TaskWorkflow(council, record_dir, *, checker=None, producer=None, authority=None)`
accepts **trusted host-owned async callbacks**, not shell strings or deserialized
model permissions. The checker receives `CheckRequest(task, version_id,
artifact_sha256, text)` and returns `CheckResult` objects:

```python
from agent_council.task import CheckResult, RepairAuthority, RunBudget

async def check(request):
    # A deliberately narrow check; use a suitable host check for real coverage.
    covered = all(name in request.text for name in ("Aster", "Birch", "Cobalt"))
    return [CheckResult(
        "coverage", "met" if covered else "unmet", "deterministic",
        "three-fixture-names", "Checked these three literal names, not factual accuracy",
    )]

async def repair(request):
    # Your already-authorised producing agent returns text, not a command/path.
    # Forward only inside its existing data-sharing/tool boundary.
    return await your_existing_producer(
        request.text, request.required_changes, request.task
    )

workflow = TaskWorkflow(
    council, Path("local-task-records"), checker=check, producer=repair,
    authority=RepairAuthority("host:approved-document-edit", Path("comparison.md"), 2),
)
record = await workflow.run(
    Path("comparison.md"), task,
    budget=RunBudget(max_reviews=3, max_repairs=2, timeout_seconds=300),
)
```

`your_existing_producer` and `council` are caller-owned objects, not bundled
services. Run this second example inside your async host. Construct
`RepairAuthority` only after the host's actual permission
decision; a model writing the same string cannot establish it. Its exact target
and explicit one/two-cycle allowance must match. A task's optional
`permission_scope` is only a declared reference and must match that host object.

Only REVISE with a nonempty repair brief supplied by accepted synthesis can
reach the producer. A generated missing-brief limitation is not a repair
instruction: it stops at `needs_decision`. `RepairRequest` contains the
same task/context, captured text/hash, required repair brief, cycle and authority
reference, not the optional suggestion list. Findings remain data and are never
executed. The callback returns a proposed full text. The wrapper preserves it
and reviews the new capture; it **never overwrites the original source**.
Applying an accepted proposal is a separate host action, with its own stale
check and write approval. The callback is trusted Python: this wrapper cannot
sandbox a host integration that independently writes files or contacts vendors.

The initial review plus at most two explicitly authorised repair/review cycles
are bounded by `RunBudget` and the narrower authority. No repair starts unless
another review is budgeted. INCOMPLETE never causes a whole-run retry or a
producer rewrite; existing per-response schema retry rules remain unchanged.

Stops are explicit: `complete`, `requirements_unmet`, `awaiting_authority`,
`needs_decision`, `incomplete`, `stale`, `cancelled`, `budget_exhausted`,
`repair_limit`, or `no_progress`. Exact-byte identical/repeated proposals
stop without a second review. Formatting changes, including paragraph breaks,
are rechecked rather than presumed meaningless. A recheck with unchanged essential status and
required brief also stops. These are conservative deterministic nonprogress
signals, not a semantic proof of usefulness.

Pass `cancel=asyncio.Event()` to stop during an awaited host/model operation.
Ordinary task cancellation records `cancelled` then propagates
`CancelledError`; the event returns a cancelled record. Time/cancellation
limits require callbacks to cooperate with asyncio cancellation and runtimes
to perform cleanup. There is no forced termination of arbitrary host code.
Unexpected callback/setup/write errors propagate; where possible a partial
`incomplete` task record is retained, never success-shaped exception fallback.

## What counts as evidence

Requirement IDs and declared origins survive every version. Explicit
constraints remain essential. Classify external-action criteria as `action`;
the wrapper does not infer a requirement's meaning from its prose.
Checks are bound by the wrapper to the exact captured version. Missing checks
are unassessed; duplicates, unknown IDs and malformed checks fail explicitly.
Provided `source_id` and `reference` values must be nonempty UTF-8 text, not
whitespace, another type or invalid Unicode. `None` remains absence where
allowed; `host_trace` always requires a meaningful reference. This validation
does not authenticate a trace or change the trusted-host boundary.

| Kind | Meaning and limit |
|---|---|
| `deterministic` | The trusted host checker returned this named check result on this version; not a model's claim to have executed a command. |
| `supplied_source` | References an actual `TaskSpec.evidence` passage ID. This is supplied support interpreted by the host, not independent source verification. |
| `reviewer` | An explicitly supplied host assessment, labelled judgment, not an execution receipt. Model verdicts alone do not automatically populate it. |
| `host_trace` | Names a trace/enforced-boundary reference. Required to mark an `action` criterion met; prose or reviewer agreement cannot substitute. Trustworthiness/completeness remains the host's responsibility. |
| `not_checked` | Unassessed, never completion evidence. |

SHIP completes a task only when there is at least one essential criterion and
**all** essential requirements/constraints have current met checks. SHIP with a
missing criterion stops at `requirements_unmet`, not an invented repair. Optional
criteria and generated suggestions are not completion gates. A requirement
that an unknown price must become known therefore remains unmet/unassessed;
Council does not fabricate a price or contact a vendor.

`StandardPack` records are a separate collection: stable ID/version, intended
use, original criteria, example, limitations and provenance/reuse statement.
The labelled default is `decision-brief@1`; Python hosts can explicitly select
`research-synthesis@1`, `execution-plan@1` or supply their own packs through
`TaskSpec.standards`, with `standards_origin="host-selected"` (or a more
specific declared origin). Default selection is labelled `default`; it does not
become a user requirement. These original MIT-licensed summaries claim no external
endorsement. They never supply factual evidence. Explicit task constraints and
the effective brief take precedence; the wrapper appends task context to the
explicit brief (or config fallback), without discarding role context.
An explicit empty `review_brief=""` suppresses the configured fallback while
retaining appended task context; invalid types and non-UTF-8 text are rejected
before reviewer calls. This empty-override behavior belongs to the task wrapper;
it does not change validation in the legacy review entry points.

## Durable versions and the public report

`TaskSpec.task_id` is stable for the run, generated if omitted. Supplied IDs
are simple identifiers, not paths. A task directory is exclusively created;
reusing an existing ID fails instead of rewriting history or resetting its
budget. Crash recovery/resume and cross-process scheduling are not implemented.

The task record includes intent/origin, requirements, constraints, standards,
supplied evidence, declared/host-established authority, budget/attempt states,
and captured versions linked by parent ID, Council span and existing archive.
Each capture stores both the exact original bytes' SHA-256 and Council's
normalized UTF-8 text hash; the latter matches `Verdict.artifact_sha256`.
Generated proposals are retained even on a subsequent stale/cancellation stop.
Archive availability is recorded rather than presumed; core archive warnings
are not concealed. Task JSON is replaced atomically within its directory.

Read `report.md` first. Or render any selected saved record, without inference:

```powershell
python -m agent_council.task_report .\local-task-records\task-ID\task.json
```

`render_task_report(record)` is the reusable public renderer. It separates
essential/optional criteria, review-required changes, optional suggestions and
choices to preserve; labels model reasoning separately; reports actual valid
R1 quorum, R2 participation/fallback and failures; and keeps typed R2
concessions/escalations as structured JSON rather than Python-dict strings.
If the latest proposal was not reviewed, the last reviewed version is named
separately. Missing source detail is not invented.
The saved model dissent summary is rendered separately with literal escaping.
An absent summary is labelled not supplied, not proof of consensus.

New records also include `round_changes`: valid R1/R2 submitted scores and block
flags, `score_delta` (R2 minus R1) and `block_changed`. Deltas require two valid,
comparable rounds; invalid or unrun rounds have null values, not false approval.
Participation reports valid R1/R2 counts separately from participating R2 and
valid-R1 fallback counts. Valid R2 still cannot rescue invalid R1 for quorum.

Optional `r1_reprompts` / `r2_reprompts` and `r1_outcome` / `r2_outcome` are
captured by the orchestrator, as are `adjudicator_reprompts` and
`adjudicator_outcome`. A count is schema reprompts issued (zero or one), not
whole-run retries. Outcomes are `valid`, `valid_after_retry`, `schema_failed`
(retry exhausted), `runtime_failed` (initial call failed), or
`retry_runtime_failed`. Unrun rounds and legacy metadata are null/not recorded.
The report does not reread logs or infer transitions from model prose, nor does
it backfill old records. Model reasoning/concessions/escalations remain separate
submitted assessments; numbers alone do not prove agreement or correctness.

New review views record `base_policy` (the configured `VerdictPolicy.apply`
outcome/reason), `model_recommendation` and intact `model_reasoning` separately
from final code-enforced `verdict` and `reasoning`. Base policy is before
synthesis merge/final failure enforcement: it can be SHIP while the final result
is stricter REVISE or failed INCOMPLETE. The existing permitted non-irreducible
HOLD-to-REVISE exception is unchanged. Final reasoning may include model prose;
it is not the base computation. Old saved records without these fields render
them as not recorded, without reconstruction. See
[auditing Council output](auditing-output.html) for the separate host assessment
of objections, suggested repairs and strengths; no additional review round is added.

Declared adapter/model and a config hash identify the selected profile, not
provider-reported model/effort/usage. Those per-invocation observations are
unavailable here. Artifact-type prior verdicts still reach core synthesis under
its existing rules, but are **not** task history or completion evidence.
Records/archives retain selected text/context locally; choose storage consistent
with your privacy requirements. Task records contain raw artifact versions and
supplied evidence: use private storage outside version control, or explicitly
ignore custom locations in the consuming project. This repository ignores
generated directories named `council_tasks/` and `local-task-records/`; these
rules do not configure other projects, protect already tracked files or secure
the storage itself. Existing paths are not relocated.
No automatic publication is implemented.

## Offline contract proof

From the clone, with `src` on `PYTHONPATH`:

```powershell
$env:PYTHONPATH = "$PWD\src"
python -m unittest tests.test_task_workflow -v
```

The explicitly fictional [fixture](https://github.com/Avyayalaya/agent-council/blob/main/tests/fixtures/vendor_comparison.json)
compares Aster ($20/month), Birch (price unavailable), and Cobalt ($40/month)
against a $25 budget, using dated supplied snapshots. Fake reviewers and a
caller-owned fake producer exercise the real Council protocol, log and archive.
No live vendor/source lookup, vendor contact or provider call is made.
The tests cover sound work without repair; one/two authorised repair/rechecks;
SHIP with missing criteria; stale targets; nonprogress/budget/cancellation;
INCOMPLETE; missing authority; and R2 that cannot rescue invalid R1 quorum.
They establish protocol/accounting behavior, not real-model quality or parity
with an internal host. The separately owned three-artifact audit remains needed.
