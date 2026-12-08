# AGENTS.md — Agent Council capability manifest

This file declares the Council to other AI systems and orchestrators. Three layers: **identity**, **evaluability**, **composability**. They are all in this file.

---

## Identity

**Name:** `agent_council` (Python package); `agent-council` (CLI binary).
**Python package version:** 0.1.1. Plugin releases are tracked separately in [CHANGELOG.md](CHANGELOG.md).
**One-paragraph capability:**

> Agent Council reviews authored, AI-generated or co-created text. Four role-conditioned reviewers (Skeptic, Evidence, Voice, Strategy) run independently, then receive the full available first-round findings for one cross-read round. A separate Adjudicator synthesizes both rounds and remaining disagreements; code enforces SHIP, REVISE, HOLD or INCOMPLETE. The core has no required SDK or API key; adapters use supported CLIs, LM Studio HTTP, or an offline mock. Provider authentication remains the caller's responsibility. Council targets tier-1 artifacts before persistence or publication.

**What it does well:**

- Provides distinct review responsibilities for voice, evidence, argument and strategic fit.
- Surfaces dissent transparently — every deliberator's score, blocking flag, and irreducible flag is logged.
- Reuses context across runs: up to five prior verdicts on the same `artifact_type` are loaded into synthesis. This does not establish learning or improved judgment.
- Stays portable — adding a new LLM CLI is one new file in `runtimes/`.

**What it is not:**

- The review engine gates supplied artifacts. The opt-in local document host
  separately asks a configured text-only producer role for revision proposals;
  it does not overwrite the source or publish.
- It has four reviewer roles and a separate synthesis role. Runtime validation checks common output fields, not every role-specific finding or prompt-level context requirement.
- It does not browse or retrieve sources. Evidence review assesses supplied support and identifies gaps; a cited URL alone is not verified source content.
- Core Council is not continuous debate or an automatic edit/review loop. The default runs two review rounds plus synthesis; `rounds: 1` skips R2. The opt-in `TaskWorkflow` can hand off at most two host-authorised producer repairs and recheck captured versions; it never applies edits or publishes.
- It is not a replacement for the operator's own review. It is the gate before the operator's review, not after.

**When to invoke:**

- An artifact is tier-1 (external, irreversible, identity-shaping, or a memory write).
- The artifact has cleared its producing agent's quality gate but has not yet been published / committed / persisted.
- The operator wants structured dissent before shipping — not just "looks good."

**When NOT to invoke:**

- The artifact is tier-2 (internal drafts, dashboards, infra, dispatch updates, registry edits). The sweep skips these; an explicit `review` or `Council.run()` still runs and records the supplied tier.
- The artifact is a single sentence or a tweet of <100 chars. The deliberators have nothing to bite into.
- The artifact is in a language the deliberators are not configured for. V1 is English-only.

---

## Evaluability

The Council ships with a reproducible test fixture and a passing end-to-end test.

**Sample artifact:** `tests/sample_artifact.md` — a ~600-word mock LinkedIn-style post with seeded violations (V1 "not X but Y" construction, V3 hype word "recontextualize," one T5 underspecified pricing claim, one weakly-addressed counter-position).

**Example invocation:**

```bash
python -m agent_council review tests/sample_artifact.md \
  --tier=1 \
  --config=tests/council.example.yaml
```

**Expected verdict (using `mock_cli` runtime):** `REVISE`. Two of four deliberators block (Skeptic, Voice & Identity); none flag irreducible. The Adjudicator's revision brief contains four numbered items addressing the seeded violations.

**Test suite:**

```bash
python -m unittest tests.test_orchestrator tests.test_modularity_invariant -v
```

These test modules cover:

1. `test_config_loads_and_validates` — YAML config parses and structural validation passes.
2. `test_end_to_end_verdict_shape` — full 2-round protocol returns a typed Verdict.
3. `test_jsonl_log_persisted` — Rule 35 v2 schema written with `v:2`, `span_id`, `persisted:true`.
4. `test_archive_written` — nine transcript files + artifact snapshot land under `council_archive/<span_id>/` for the default two-round panel.
5. `test_elapsed_time_under_five_minutes` — mock-runtime SLA.
6. `test_no_emitting_agent_prompt_references_council` — modularity invariant; greps any host operator system's `agents/*/prompt.md` (if present) and asserts zero Council references. Skipped when run outside a host system.
7. `test_council_package_has_no_external_imports` — walks `src/agent_council/` AST and asserts no imports outside stdlib + the package + declared optional deps.

Additional focused modules cover invalid-review accounting, synthesis errors, policy/explanation consistency, R2 changes and prior-verdict context. Use `python -m unittest discover tests -v` for the suite, with this checkout's `src` on `PYTHONPATH`.

**Evidence status:** Mock/scripted tests establish protocol behavior, not a quality advantage over a single judge. Benchmark scaffolding exists under `src/agent_council/bench/`, but published comparative results and the root benchmark fixtures are not supplied. A measured improvement, effect size or completed paper is not claimed; empirical evaluation remains planned.

---

## Composability

### CLI surface

```
python -m agent_council review <artifact> --tier=N --config=<path>
python -m agent_council revise <artifact> --config=<path> --brief-file=<path> --record-dir=<path> --allow-proposals
python -m agent_council sweep --since=24h --config=<path>
python -m agent_council audit  --log=<path>
python -m agent_council health --config=<path>
python -m agent_council validate-config <path>
```

### Exit codes

| Code | Verdict | Meaning |
|------|---------|---------|
| 0 | SHIP | Policy and synthesis permit shipping; no participating hard/soft blocks and all present scores clear the configured bar. |
| 1 | REVISE | Changes needed; includes below-bar scores, blocks below the HOLD threshold, or the permitted non-irreducible HOLD downgrade. |
| 2 | HOLD | Enforced blocking/irreducible concern or stricter synthesis recommendation. |
| 3 | INCOMPLETE | Fewer than the minimum valid R1 reviews, synthesis runtime/schema failure, or unrepaired optional review detail accompanying valid decision fields. |
| 4 | NOT_FOUND | Artifact path does not exist. |
| 5 | CONFIG_ERROR | Council YAML invalid. |

These are verdict/handled CLI statuses, not a guarantee that every setup or programming error maps to one of them. Unexpected exceptions and log-write errors propagate.

For `revise`, code 0 additionally requires task completion within its recorded
criteria/checks. Code 1 includes remaining work or a decision; code 3 also
includes cancellation, stale input and exhausted budget. The normal `review`
exit meanings above are unchanged.

### Completion and stopping contract

The opt-in local `revise` host uses the configured runtime for criterion-level
content judgments and bounded text proposals, through the existing task kernel.
It preserves the original and records content checks as `reviewer`, never
independent verification or action authority. Only the local source-byte guard
is observed by this host; other external-action criteria remain unassessed.
The explicit caller authorization does not bypass host permissions. Default:
at most one proposal/re-review, 1200 seconds for the whole workflow. MCP remains
review-only. See [the document workflow](docs/document-workflow.md).

These are core review rules. The opt-in Python `TaskWorkflow` adds durable
task/requirement/version/check records without changing them. SHIP cannot alone
complete unassessed or unmet essential requirements. Repair requires host-owned
callbacks and scoped authority, plus an actual synthesis-supplied repair brief;
findings and model permission fields grant no authority. The wrapper preserves
originals and proposals, with no automatic application or publication.
MCP `council_task_review` performs only one review, with unassessed completion
checks and no producer. Its public report separates required/optional/preserve,
model dissent and deterministic participation facts. See
[task workflow and storage](docs/task-workflow.md).
New task review views separate base code policy outcome/reason, submitted model
recommendation/explanation and final code-enforced verdict; old records are not
backfilled. [Operator auditing](docs/auditing-output.md) checks objections,
proposed repairs and strengths against the captured version and supplied
context, keeping the original verdict and a separate host assessment visible.
The bundled review command uses this guidance without adding a Council round,
provider or edit/publication authority.

Default quorum is **three schema-valid R1 reviews**, not all four. Valid R2 takes precedence; failed or disabled R2 falls back to valid R1. Valid R2 cannot rescue an invalid R1 for quorum. Invalid payloads remain in the archive but do not become approvals. The returned `error` reports R1 failure; `r2_error` reports R2 failure without disqualifying valid R1.

Each malformed response gets one schema reprompt. Runtime failures get no additional retries. Initial synthesis timeout/runtime failure, retry runtime failure, or exhausted synthesis schema validation yields persisted INCOMPLETE with `adjudicator_error` and available transcripts. Setup, unexpected programming and log-write failures are not silently converted to success; archive-write errors retain the existing stderr warning behavior.

Malformed optional `findings`, `strengths` or `optional_suggestions` accompanying valid reviewer decision fields also yields INCOMPLETE if the single retry cannot produce a fully valid response. This includes a retry that fails differently, and applies in R1 or R2. The response remains schema-invalid; no partial review is accepted and quorum is unchanged. The final reasoning identifies the affected reviewer/round, with schema errors and raw attempts retained. A fully valid retry clears this failure.

Policy uses `ship_min_score=3`, `soft_block_score=1`, `hold_block_count=3` by default. A hard block and low-score soft block count only once per reviewer. Only participating valid-R2 irreducible flags are used. The stricter of policy and model recommendation wins except that policy HOLD may become REVISE when the model recommends REVISE and there is no participating irreducible dissent. The runtime explains enforcement differences and reports missing actionable briefs rather than inventing repairs. See [architecture](docs/architecture.md).

### Output schemas

**Verdict (returned by `Council.run()`, dumped by `--json`):**

```json
{
  "verdict": "SHIP | REVISE | HOLD | INCOMPLETE",
  "reasoning": "Final decision grounds; identifies an overridden model recommendation",
  "revision_brief": "Required changes or explicit missing-brief limitation",
  "dissent_summary": "Model summary plus recorded R2 changes and review failures",
  "deliberators": {
    "<role_id>": {
      "role": "skeptic | voice_identity | evidence | strategy",
      "r1_score": 3,
      "r1_would_block": true,
      "r2_score": 3,
      "r2_would_block": true,
      "r2_irreducible": false,
      "top_issues": ["..."],
      "r2_concessions": ["..."],
      "r2_escalations": ["..."],
      "succeeded": true,
      "error": null,
      "r1_schema_failed": false,
      "r2_schema_failed": false,
      "r2_error": null
    }
  },
  "span_id": "council-<12hex>",
  "adjudicator_error": null,
  "artifact_sha256": "<64hex>",
  "review_brief_sha256": null,
  "strengths": [],
  "optional_suggestions": []
}
```

This is a shape illustration: absent scores are null, and `revision_brief` is null on SHIP/INCOMPLETE. The new failure fields are additive; existing field names and verdict/exit-code enums are preserved. `succeeded` describes R1 validity, not completion of both rounds.

**Reviewer schemas:** R1 requires numeric `score` in [1,5] and boolean `would_block`; R2 additionally requires boolean `irreducible`. Prompts request richer role-specific findings, but runtime validation does not require all of them. **Model synthesis schema:** SHIP/REVISE/HOLD plus nonempty reasoning; revision brief and dissent summary remain optional. INCOMPLETE is produced by runtime enforcement, not the synthesis model's accepted enum.

Reviewers can additionally return `findings`, a list of objects with nonempty string `location`, `concern`, `basis`, `impact`, and `resolution`; when supplied, these fields are validated. `strengths` is an optional list of nonempty strings for reviewers and synthesis. Empty lists are valid. Legacy outputs without these fields remain accepted. Each returned deliberator record also exposes normalized `r1_findings` and `r2_findings`; known legacy shapes preserve available details and leave absent details blank. Structured findings are model claims, not independently verified facts, and do not replace the existing score/block policy.

`optional_suggestions` is also an optional list of nonempty strings in reviewer/synthesis output. The final list is returned and logged separately from the required `revision_brief` and preserved `strengths`. It does not affect code-enforced policy. Exact duplicate final suggestions/strengths are removed, with raw synthesis retained; semantic grouping and faithful replacement wording remain model responsibilities, not enforced guarantees.

`r2_findings` is null if R2 supplied no finding list or did not succeed, and `[]` if an empty list was explicitly supplied. This distinguishes omitted legacy detail from withdrawal of all remaining findings. Core Council adds no automatic resolution or selective follow-up loop; the separate opt-in task wrapper bounds whole-artifact producer repair/review cycles as described above.

`Council.run(..., review_brief="...")` accepts an optional per-run purpose, audience, constraints and supplied support. CLI `review --brief-file=<UTF-8 path>` and MCP `council_review(review_brief=...)` expose the same input. A per-run brief replaces optional config `review_brief`; omitted/None uses that default, absent/null preserves no brief. The effective brief reaches every round and is archived/hashed. Configured role-specific context still reaches its reviewers. The bundled config supplies a labelled neutral default with no personal templates; personal voice/goals remain optional and unassessed when absent.

Prompts require faithful quotation/scope and distinguish author-reported, documented, source-supported and independently observed information. Cross-read/synthesis must check underlying grounds, not treat reviewer agreement as verification. These are model instructions, not truth certification or demonstrated quality parity. Rich examples include findings, strengths, optional suggestions and actual R2 changes; legacy minimal responses remain accepted. The captured artifact text is archived rather than rereading a potentially changed file; returned `artifact_sha256` identifies that reviewed snapshot, not automatically the current file.

**Log line (Rule 35 v2 — `council_log.jsonl`, per-role records omitted here):**

```json
{
  "v": 2,
  "span_id": "council-<12hex>",
  "parent_id": null,
  "sid": "council-cli",
  "ts": "2026-05-11T10:23:11Z",
  "agent": "council",
  "event": "verdict",
  "artifact_path": "...",
  "artifact_sha256": "<64hex>",
  "artifact_type": "linkedin_post",
  "tier": 1,
  "verdict": "REVISE",
  "deliberators": {},
  "adjudicator_reasoning": "...",
  "revision_brief": "...",
  "dissent_summary": "...",
  "adjudicator_error": null,
  "adjudicator_schema_failed": false,
  "adjudicator_reprompts": 0,
  "prior_verdicts_used": 0,
  "runtime": "claude_cli",
  "model": "sonnet",
  "elapsed_seconds": 187.4,
  "persisted": true
}
```

### Runtime adapters

| Adapter | When to use | Health check | Notes |
|---------|-------------|--------------|-------|
| `claude_cli` | Reviews using Anthropic's CLI | CLI version check | Provider authentication required |
| `copilot_acp` | Configured Copilot ACP v1 subprocess with text-only controls | No-model initialize/session check | Exact CLI 1.0.119 profile; inherited-token auth only; bounded live cohorts completed, not broad reliability/safety/quality qualification. See [runtime evidence and limits](docs/copilot-acp.md#evidence-boundary). |
| `lmstudio` | Local model server | See adapter health check | OpenAI-compatible HTTP, not a CLI invocation |
| `ollama` | Local model runtime | See adapter health check | Requires Ollama and an available model |
| `mock_cli` | Tests, demos, offline development | Always True | Deterministic canned output |
| `gh_models` | Placeholder only | Not a usable review runtime | No working GitHub Models invocation |

For a configured adapter, subclass `RuntimeAdapter`, implement `invoke(prompt, context, model=None)`, `health_check` and `adapter_name`, then register in `runtimes/__init__.py:build_adapter`. Python callers may instead supply `Council(config, config_dir, adapter=runtime)`: this keyword-only parameter skips factory construction, while omission/None preserves the configured default. One adapter handles all calls; per-role runtime overrides are not implemented. See the [Python example](README.md#use-a-caller-supplied-runtime).

Claude/Ollama subprocess adapters report expected launch errors as runtime failures and terminate/drain the direct child on timeout or cancellation, with up to five seconds of cleanup and an explicit warning if it fails. `RuntimeAdapter.run_subprocess` supports stdin or closed-stdin invocation and rejects oversized Windows command lines without truncating input. It does not restrict tool permissions inside a provider CLI. Claude's explicit per-call model override takes precedence over model flags; omission preserves configured selection. Invalid timeout values fail before subprocess creation.

`copilot_acp` uses full UTF-8 ACP stdin, the documented explicit-empty tool
declaration, disposable CLI/home/workspace state and no advertised client
filesystem/terminal capabilities. It rejects custom flags/provider overrides,
missing inherited tokens, versions other than exact 1.0.119 (including the old
1.0.74-0 profile), and explicit-model mismatches. Thought chunks and raw
errors/diagnostics are not collected into Council records. ACP tools/list is
unsupported; no observed empty-inventory, OS-sandbox or native/provider-retention
guarantee is claimed. No-model startup success is not live review qualification.
See the [runtime guide](docs/copilot-acp.md) for the controls, historical tool
activity, timeout diagnosis and remaining qualification limits.

MCP `council_provenance` is bound to the serving process, with PID/instance, interpreter/module paths, startup/current disk hashes, loaded-function fingerprints and selected config/prompt hashes plus declared adapter/model. It returns no credentials, corpus, raw flags/env or full config. Checkout revision and disk hashes are not loaded-source attestation; config hashes describe current selected files, not a prior review. Optional `check_runtime=True` performs only the configured Copilot ACP no-model preflight.

### Modularity invariant (Condition 3)

The Council package does not import anything outside stdlib and its own modules. Verified mechanically in `tests/test_modularity_invariant.py`. No emitting-agent prompt in the host operator system references the Council — when wired into one, the same test enforces this. Verified mechanically in the same file.

---

## Versioning + compatibility

- **0.1.0** — Initial Python release: four reviewer prompts, separate synthesis and four usable runtime adapters (claude_cli, lmstudio, ollama, mock_cli). No demonstrated empirical quality lift.
- **0.1.1** — Adds the bounded local document host and `revise` CLI. Release status and qualification are tracked in [docs/releases.md](docs/releases.md); model checks do not establish independent truth or authorize application/publication.
- **0.2.0** — Planned evaluation: three-arm benchmark and recursive Council-on-Council validation study; companion paper proposed, not published by this repository.
- **0.3.0** — Forthcoming. Adjudicator improvements + verdict-policy refinements based on 0.2 findings. Additional runtime adapters.

Breaking changes will bump the minor version until 1.0. The verdict JSON schema, exit codes, and CLI subcommand names are the public surface; everything else is internal.

---

*Authored 2026-05-11 by Builder for P0. Updated each phase as the surface stabilizes.*
