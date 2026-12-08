<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/council/mark-on-dark.svg">
  <img src="docs/assets/council/mark.svg" alt="Agent Council alignment mark" width="56" height="56">
</picture>

# Agent Council

**Keep your AI on track.**

Review text you write, AI generates, or you create together. Four reviewers examine its argument, evidence, voice and purpose; a separate adjudicator turns their findings into a decision you can inspect.

**[Open the website](https://avyayalaya.github.io/agent-council/)** · **[Try the interactive loop](https://avyayalaya.github.io/agent-council/walkthrough/)** · **[Install Council](#install)**

[![tests](https://github.com/Avyayalaya/agent-council/actions/workflows/test.yml/badge.svg)](https://github.com/Avyayalaya/agent-council/actions/workflows/test.yml) [![license: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE) [![Python tested: 3.11 to 3.13](https://img.shields.io/badge/python-tested%203.11%20to%203.13-blue.svg)](.github/workflows/test.yml) [![Python package: 0.1.1](https://img.shields.io/badge/python%20package-0.1.1-green.svg)](pyproject.toml)

*Personal research, separate from my day-job at Microsoft. MIT-licensed.*

[See an article reviewed](#how-the-council-reviews-an-article) · [Your voice profile](#your-voice-profile) · [How it works](#how-it-works) · [Quickstart](#quickstart) · [Customize](#customize)

[![The interactive Council loop: Evidence's recorded comment beside the highlighted article passage.](docs/assets/council/screens/article-review.png)](https://avyayalaya.github.io/agent-council/walkthrough/#review)

*An actual screen from the recorded example. Select a reviewer to connect a
comment to the writing. The article is fictional; the review is genuine.*

The website's ink, paper and yellow change cues carry through these screens.
The mark works on light and dark backgrounds; GitHub controls the README's
fonts and layout. [Design language and reusable assets →](DESIGN.md)

---

## How the Council reviews an article

**[Explore the interactive review loop](https://avyayalaya.github.io/agent-council/walkthrough/)** — no account, setup or model call needed to explore it.

Select **Article → Review → Share → Decide → Revise**. The article stays beside
the active comment; choosing a reviewer highlights its passage. Explore the
two recorded information transfers and compare the writer's before/after text.
The dashed return marks a further review that was **not recorded**, not a live
or automatic loop. The [complete text trail](https://avyayalaya.github.io/agent-council/walkthrough/trail/)
keeps every response, source, retry and policy detail available separately.

The example starts with a full article, **[A faster support queue is a better
customer experience](examples/article-review/article-v1.md)**. Its claim is:

> Average handling time fell by 40 percent, without a drop in quality.

The [supplied notes](examples/article-review/source-notes.md) say something
narrower: a lower **median** in two unmatched sets of 40 tickets, inconclusive
quality signals, and no measurement of customer waiting or resolution time.
The article and pilot are fictional; **the Council responses are from a real
recorded run** using `copilot_acp`, Copilot CLI `1.0.119` and `claude-sonnet-5`.

| Stage | What to look for |
|---|---|
| Review | Four independent first readings: argument, evidence, voice and the next decision. |
| Share | Everyone receives the [full first-round packet](examples/article-review/recorded/shared-r1-packet.md). Skeptic adds Evidence's measurement distinction; Evidence adds Skeptic's customer-outcome check. |
| Decide | The enforced result is **REVISE**. The full trail separates model advice from policy and retains the synthesis's schema retry. |
| Revise | The [author's edited article](examples/article-review/article-v2.md) narrows the claims. It has **not** had a second Council review or publication clearance. |

| How reviewers use each other's findings | How you update your voice profile |
|---|---|
| [![Cross-read screen: Skeptic's customer-outcome concern becomes a standalone Evidence check.](docs/assets/council/screens/cross-read.png)](https://avyayalaya.github.io/agent-council/walkthrough/#share) | [![Voice screen: an editable proposed preference with Preview adding it and Keep v1 controls; nothing is saved.](docs/assets/council/screens/voice-preview.png)](https://avyayalaya.github.io/agent-council/walkthrough/#voice) |
| Recorded exchange, unchanged score. [Explore Share →](https://avyayalaya.github.io/agent-council/walkthrough/#share) | A page-only approval illustration, not automatic learning. [Explore Your voice →](https://avyayalaya.github.io/agent-council/walkthrough/#voice) |

The trail also exposes limitations in the reviews: an omitted Voice finding
without a recorded concession, and a synthesis that overstates how uniformly
the reviewers reached their conclusions. Inspect the advice; do not treat
agreement or schema validity as proof.

Start with the [case guide](examples/article-review/README.md) for all inputs,
ten submitted responses, the final verdict and recording provenance. This is
one deliberately flawed example, not a benchmark or a demonstrated advantage
over a single judge.

## Your voice profile

**Start neutral, then add what you actually want preserved.** With no personal
context, Voice reviews clarity and the stated reader fit; it does not invent
your preferences.

1. Supply a writing sample and a few explicit preferences. The example's
   [fictional v1 profile](examples/article-review/voice-v1.md) asks for plain
   practitioner language and rejects two specific slogans. Its contents
   directly inform the recorded Voice findings.
2. Inspect later feedback and edits. A sentence you choose to keep can motivate
   a **proposed** preference, but a reviewer suggestion or one edit is not
   automatic consent to save it.
3. Accept, edit or reject the proposal. You or an authorized host update your
   own private file, keeping the source and intended scope. The walkthrough's
   [possible v2 addition](examples/article-review/voice-v2-proposal.md) illustrates
   this choice; it was not automatically learned or used in the recording.
   The interactive voice preview lets you edit, preview or reject that proposed
   preference in the page only. It saves nothing and resets on reload.
4. Point the existing Voice role's `context_refs` at that file. Later reviews
   read the version you supply.

```yaml
  - id: voice_identity
    prompt: ./prompts/voice_identity.md
    weight: 1.0
    context_refs:
      - /absolute/path/to/my-voice.md
```

Add this context reference to your existing configuration, preserving the
other roles and runtime. Use an absolute Windows path on Windows. Keep personal
files outside the repository and plugin cache, and supply them only to a
provider you are permitted to use.

**Council does not automatically extract preferences, update a voice profile,
train a model or guarantee improving personalization.** The up-to-five prior
verdicts supplied to synthesis are a separate history feature, not a learned
voice profile.

---

## Install

The core package has no required provider SDK or API key. Choose a runtime:
a configured CLI (`claude`, `copilot` through ACP, or `ollama`), LM Studio's
HTTP server, or the offline mock. Model runtimes still need their own provider
authentication and availability. Producing agents need no Council dependency.

### Review and revise a document

The local `revise` command adds a complete bounded path through the existing
task framework. It reviews the selected text, assesses its content criteria,
generates an authorized revision proposal, re-reviews it and reports the result.
**It preserves the original.** Content checks remain labelled model judgments;
they do not certify facts, external actions or publication readiness.

One [recorded budget-note workflow](examples/document-workflow/README.md)
completed this path on Windows/Python 3.13 with Copilot CLI `1.0.119` and explicit
`claude-sonnet-5`. The case also discloses an incorrect initial criterion status;
it is operational evidence, not proof of judgment accuracy. Set up the Copilot
ACP runtime below, then use an explicit config and brief:

```powershell
python -m agent_council revise .\article.md --config .\council.yaml --brief-file .\brief.md --record-dir .\local-task-records --allow-proposals
```

Use `--dry-run` instead of `--allow-proposals` to inspect the scope without
inference or record writes. Supply evidence with repeatable `--source-file`
arguments. The default permits one proposal and re-review, up to 21 model
calls before bounded per-response schema repairs, within a 1200-second total
budget. Read the printed `report.md` and identified latest capture first.
The [document workflow guide](docs/document-workflow.md) explains criteria,
stopping, permissions and the exact boundary of completion.

The optional [`document-revision` Skill](skills/document-revision/SKILL.md)
helps an existing host prepare this invocation. It does not replace native
approvals or turn the review-only MCP tool into an editing service.

### Claude Code (plugin)

Requires Python on `PATH` and the MCP dependency installed into that same interpreter:

```bash
python -m pip install "mcp>=1.0"
```

```bash
claude plugin marketplace add Avyayalaya/agent-council
claude plugin install agent-council@agent-council
```

Restart Claude Code, then use `/agent-council:council-review path/to/artifact.md`. The command calls the bundled `council_review` MCP tool; the server imports the Python source from the installed plugin, not an unrelated global Council installation.

The bundled configuration selects `claude_cli` with the `sonnet` model alias. It requires a working, authenticated Claude CLI and sends review inputs to that provider. It starts with a labelled **neutral default**, not example personal preferences: assess the stated purpose, preserve the author's register and disclose unassessed dimensions. No voice/goals files or setup questionnaire are required. Reviews write logs and captured inputs beside the selected configuration by default. See [MCP setup](mcp/README.md) for configuration, storage and an offline check.

To update an existing installation from GitHub:

```bash
claude plugin marketplace update agent-council
claude plugin update agent-council@agent-council
```

Restart Claude Code after updating. Plugin `0.1.6` and Python package `0.1.1` are independent versions. Installing from GitHub retrieves the published repository, not an unpublished local worktree or pull-request branch. A separate GitHub Release is not required. See [versions and updating](docs/releases.md) for source and installed-client differences.

### Update an installation or preview a pull request

The redesigned homepage, article review trail, design assets and public review,
task/report and audit improvements travel together in this repository. Updating
an installed client does not deploy the website or activate a private host.

**After merge to GitHub's default branch:** plugin users run the marketplace and
plugin update commands above, then restart the client. Python users update their
existing clean clone on that branch (`git pull --ff-only`) and run
`python -m pip install -e .` in their selected environment. Manual MCP users also
install `mcp>=1.0` in that same interpreter, keep registration pointed at that
clone's `mcp/agent_council_mcp_server.py`, and restart the server/client.
An editable install follows that clone, not an unrelated global installation.

**Before merge:** ordinary GitHub installation still gets the published branch.
Test the PR in a separate clone/environment, not by replacing an active host:

```bash
git clone https://github.com/Avyayalaya/agent-council.git council-review
cd council-review
git fetch origin pull/<PR-number>/head
git checkout --detach FETCH_HEAD
python -m venv .venv
```

Activate that environment using your platform's venv instructions, then run
`python -m pip install -e .` and, for MCP, `python -m pip install "mcp>=1.0"`.
Start with the offline mock example in [Quickstart](#quickstart); its expected
`REVISE` is protocol evidence, not judgment of your work. Manual MCP registration
can point a separate test client at this clone/interpreter. Plugin testing uses
`claude plugin marketplace add <absolute-review-clone>` followed by the normal
plugin install command in an isolated client profile; do not replace an active
marketplace/profile just to preview the PR.

Keep custom configs, personal voice/goals and review records outside the clone
and plugin cache. They are not bundled or migrated by an upgrade. Preserve their
paths, runtime and authority choices; copying the example must not overwrite
them. Core verdict enums, policy and rounds remain compatible. Copilot ACP
requires exact CLI `1.0.119` and inherited-token authentication; old `1.0.74-0`
is rejected, not silently upgraded. Plugin `0.1.6` and Python `0.1.1` are separate
version lines; neither proves the serving source. Use the selected server's
`council_provenance` to check its loaded paths/source and current config/prompt
hashes after restart. Old task records remain readable without invented new
metadata; a changed prompt may produce different judgments.

Validate your config with `python -m agent_council validate-config <config-path>`
using the same interpreter that launches MCP. Installing MCP into another Python
does not validate this loader. Keep the indentation-based YAML subset used by
the example, or install the existing optional extra with
`python -m pip install -e ".[yaml]"` for richer generated YAML.

### Python (pip from source)

```bash
git clone https://github.com/Avyayalaya/agent-council.git
cd agent-council
pip install -e .
cp council.yaml.example council.yaml  # then edit
python -m agent_council review path/to/artifact.md --tier=1 --config=council.yaml
```

Python 3.11–3.13 are covered by [CI](.github/workflows/test.yml) and recommended. The [package metadata](pyproject.toml) permits Python ≥3.10, a broader range than is currently tested. A configured runtime is also needed; `mock_cli` needs no model or external service.

### Copilot ACP (opt-in configured runtime)

The additive `copilot_acp` adapter uses Copilot CLI's documented ACP stdio
protocol, not prompt arguments or a private bridge. It is separate from Rob's
open `copilot_cli` contribution in #3; no presets or implementation from that
contribution are included here. The default runtime is unchanged.

**The pinned CLI 1.0.119 profile has completed two bounded live cohorts, not
broad reliability, safety or quality qualification.** The old tool-event profile
is rejected; a current-profile four-R1 timeout remains unexplained despite later
success. No-model health checks are not inference evidence. See
[the runtime evidence and limits](docs/copilot-acp.md#evidence-boundary).

Copy the neutral `council.yaml.example` to `council.yaml` and replace only its
`runtime` block:

```yaml
runtime:
  type: copilot_acp
  binary: copilot
  model: auto
  startup_timeout_seconds: 20
  timeout_seconds: 300
```

Requires the version-qualified **Copilot CLI 1.0.119** and an **already inherited**
`COPILOT_GITHUB_TOKEN`, `GH_TOKEN` or `GITHUB_TOKEN` authorised for your chosen
GitHub host. Do not copy tokens into YAML. Saved-account/keychain-only login
cannot currently be combined with this adapter's isolated home: it fails
explicitly rather than importing account files or switching accounts/providers.
Custom-provider settings and arbitrary CLI flags are rejected. An explicit
per-call model overrides the configured model; a mismatched session is refused.
`auto` is an explicit choice of Copilot routing, not a reproducible model pin.
Older versions, including `1.0.74-0`, are unsupported: their tool-filter behavior
cannot support this profile. The adapter does not install or update the CLI.

From the clone, first run a **no-model** check:

```bash
python -m agent_council health --config=council.yaml
```

`copilot_acp: OK` means version/protocol/session initialization succeeded, not
that model access or review quality was demonstrated. A review command is a
separate inference action using the selected account/model. See
[ACP controls and limits](docs/copilot-acp.md) before running it. MCP clients
can call `council_provenance(config=..., check_runtime=True)` for a scoped,
no-model receipt from their actual server process.

### MCP server (Claude Desktop, Cursor, Cline, custom agents)

```bash
pip install "mcp>=1.0"
```

Add to your client's MCP config:

```json
{
  "mcpServers": {
    "agent-council": {
      "command": "python",
      "args": ["<absolute-path>/agent-council/mcp/agent_council_mcp_server.py"],
      "env": {
        "COUNCIL_CONFIG": "<absolute-path>/agent-council/council.yaml"
      }
    }
  }
}
```

Tool exposed: `council_review(artifact_path, tier=1)`. Full setup: [mcp/README.md](mcp/README.md). Use the Python CLI for sweep and audit.

For opt-in task/version accounting, `council_task_review` adds one captured
review and a reusable readable report. The Python `TaskWorkflow` can also hand
off at most two scoped repairs to a caller-owned producer. SHIP, completed
requirements and editing authority remain separate. The local `revise` host
supplies explicit content-check and producer callbacks; MCP remains review-only. See
[task records and bounded handoffs](docs/task-workflow.md).

Before acting on returned advice, [audit the Council output](docs/auditing-output.md):
keep its original verdict visible and assess objections, repairs and strengths
against the captured artifact and supplied context. New task reports separate
base code policy, model explanation and final verdict; this host audit adds no
default round, editing permission or quality guarantee.

### GitHub Copilot CLI, Cursor, Cline, OpenCode (via APM Skills)

Plugin release `v0.1.1` introduced the five standalone review Skills under [`skills/`](skills/), so an APM-compatible harness can use their methodology inline without Python for a single perspective. The additional `document-revision` Skill invokes the local CLI workflow and does require that installed package/runtime. Plugin and Python versions are independent; see the [CHANGELOG](CHANGELOG.md) and [release record](docs/releases.md).

```bash
apm marketplace add Avyayalaya/agent-council
apm install agent-council --target copilot
```

Then in the harness, load one Skill at a time:

- [`skeptic-review`](skills/skeptic-review/) — adversarial steelman pass
- [`voice-identity-review`](skills/voice-identity-review/) — clarity and fit to supplied style requirements
- [`evidence-calibration-review`](skills/evidence-calibration-review/) — claim/support comparison and evidence provenance
- [`strategy-stakes-review`](skills/strategy-stakes-review/) — goal-fit and opportunity-cost check
- [`adjudicator-synthesis`](skills/adjudicator-synthesis/) — verdict synthesis from 2+ deliberator outputs

Use cases per surface:

| Use case | Surface |
|---|---|
| Run full automated Council on an artifact with parallel deliberators + 2-round cross-read + JSONL audit | `python -m agent_council review path/to/artifact.md --tier=1 --config=council.yaml` or MCP `council_review` tool |
| Apply one deliberator role to a doc I am editing right now (Copilot, Claude, Cursor) | Load the matching Skill |
| Compose 2 or 3 deliberators ad-hoc for a multi-angle ad-hoc review | Load multiple Skills sequentially, then optionally load `adjudicator-synthesis` |
| Use slash commands in Claude Code | `/agent-council:council-review path/to/artifact.md` (Claude Code only) |

### Skills vs CLI — what you get on each path

The Skills are the **interactive** role-specific surface. The CLI / MCP is the **automated** full-Council surface with four reviewers and separate synthesis. Standalone Skills do not enforce the runtime's configured policy:

| Capability | Compose Skills sequentially | Full Council via CLI / MCP |
|---|:---:|:---:|
| One perspective at a time | yes | yes (the deliberators) |
| Parallel deliberator execution | no | yes |
| Round 2 cross-read (each reviewer sees all four R1 findings, including its own) | no | yes |
| Adjudicator prior-verdict compounding loop on `artifact_type` | no | yes |
| JSONL audit log and archived transcripts | no | yes |
| Single synthesized decision | optional synthesis Skill | yes, with enforced policy |
| Structured, persisted verdict record per run | no | yes |
| Calls per review | harness-dependent | 9 on the default happy path; at most one schema reprompt per call |
| Sweet spot | Ad-hoc 1 or 2 perspectives on a doc you are editing | Pre-ship gating in pipelines; structured, persisted audit trail |

Sequentially composing review Skills can provide multiple perspectives and optional synthesis. It does not ensure independent first reads, run the two-round protocol, or enforce the Python verdict policy. Use the CLI / MCP path for those guarantees and persisted records.

### Any other LLM (ChatGPT, Gemini, manual)

Read the four reviewer prompts and the separate synthesis prompt at [`prompts/`](prompts/). For manual review, keep first reads separate and supply the actual policy to the adjudicator. The automated rules live in [`VerdictPolicy`](src/agent_council/verdict.py) and [`merge_verdicts`](src/agent_council/orchestrator.py).

---

## How it works

1. **Independent first reviews:** four parallel calls receive the artifact and their role-specific context, without seeing each other's answers.
2. **One cross-read round:** each receives the full available R1 payloads, not just scores. Different perspectives can expose new questions: does "better" have a measurement, or does the evidence support a causal interpretation? Reviewers record concessions, escalations and reasons; agreement is not the objective.
3. **Separate synthesis and enforcement:** the Adjudicator reads both rounds and up to five prior verdicts of the same artifact type. It recommends a decision, explains disagreements and proposes changes. Code applies the configured policy and merges its result with that recommendation.

The default is two review rounds plus one synthesis, not a continuous debate or automatic revision loop. `rounds: 1` disables R2. A later review is a new invocation chosen by the operator.

| Default policy | Result |
|---|---|
| Fewer than three schema-valid R1 reviews, unusable synthesis, or unrepaired optional review details accompanying valid decision fields | `INCOMPLETE` |
| Any participating valid-R2 irreducible flag, or at least three hard/soft blocks | Policy `HOLD` |
| No hard/soft blocks and every present score is at least 3 | Policy `SHIP` |
| Remaining cases, including a score of 2 or one/two blocks | Policy `REVISE` |

`would_block` is a hard block; a score at or below 1 counts as a soft block when that reviewer has no hard block. Valid R2 takes precedence; failed or disabled R2 falls back to valid R1. Failed R1 never counts toward quorum, even if R2 succeeds. The stricter of model recommendation and policy wins, except policy `HOLD` may become `REVISE` when the model recommends it and there is no participating irreducible dissent.

Schema failure triggers one reprompt; there are no additional runtime-error retries. Synthesis timeouts/runtime failures return audited `INCOMPLETE`. If otherwise valid reviewer decision fields accompany malformed optional findings, strengths or suggestions and the retry fails, the run also returns `INCOMPLETE`: a formatting failure must not discard a possible blocking decision. A fully valid retry clears this failure. Review failures and ordinary R1 fallback are visible in the returned record and dissent summary. Missing actionable briefs are explicitly reported with available reviewer findings rather than invented fixes. See [architecture](docs/architecture.md) for the output and failure contract.

### My review workflow

![How I use AI to review my work](docs/assets/ai-review-loop-v1.0.png)

The author's workflow for authored, AI-generated and co-created content. The diagram's "required reviews complete" standard and revise/review loop describe the personal workflow, not an exact executable state machine. This implementation retains a three-valid-R1 quorum and valid-R1 fallback when R2 fails; it does not require all four reviews in both rounds. Publishing remains the operator's decision.

[Read the accompanying LinkedIn post](https://www.linkedin.com/posts/parthsangani_a-lazy-mans-guide-to-improving-your-writing-share-7523597492043608064-AyIS/).

### The five roles

| Role | Concern | Reads |
|---|---|---|
| **Skeptic** | Test the actual argument, assumptions and material failure modes | Artifact + effective brief + optional context |
| **Voice & Identity** | Clarity and stated reader fit; personal voice only against supplied requirements | Artifact + brief + optional voice examples |
| **Evidence & Calibration** | Match exact claims to suitable supplied support and distinguish evidence provenance | Artifact + brief + optional source/context text |
| **Strategy & Stakes** | Stated purpose and constraints; personal goals/portfolio only when supplied | Artifact + brief + optional goals/project state |
| **Adjudicator** | Separate grounded synthesis and revision brief; runtime enforces final verdict | Artifact + brief + both review rounds + prior verdict summaries |

### Why a council, not a single judge?

A review needs to answer distinct questions:

- Is the argument adversarially sound?
- Does it match the operator's voice?
- Are the sources credible?
- Does it advance the operator's actual goals?
- Should it ship?

A single judge can address multiple criteria too. Council makes the division of responsibility explicit and preserves who raised an issue, what changed after cross-reading, and what remains disputed. More reviewers or cross-reading do not establish better output: comparative quality is a hypothesis, not a demonstrated result in this repository.

This matters for tier-1 artifacts where the cost of shipping a flaw is high (public publish, irreversible commitment, identity-shaping document) and the cost of one more revision pass is low.

---

## Quickstart

After `pip install -e .` and copying `council.yaml.example` → `council.yaml`:

```bash
# Single artifact
python -m agent_council review path/to/artifact.md --tier=1 --config=council.yaml --json

# Daily sweep over watch paths
python -m agent_council sweep --since=24h --config=council.yaml

# Audit recent verdicts
python -m agent_council audit --since=7d --log=council_log.jsonl
```

Review output is human-readable unless `--json` is supplied. Each completed protocol run, including structured failures, appends an audit row to the configured log. For an offline smoke review, use `--config=tests/council.example.yaml` with `tests/sample_artifact.md`; the shipped mock fixture returns `REVISE` (exit 1).

### Check the review before changing the article

Council's reviewer guidance asks for consequential concerns, the supplied grounds for them, and the smallest useful change or evidence that would resolve them. It explicitly permits no findings when the work is sound. Synthesis can also return `strengths`: specific choices to preserve rather than generic praise.

Reviewers must quote the actual claim with its scope and caveats before criticism. They distinguish author-reported, documented, source-supported and independently observed information; none is a blanket verification badge. Cross-read and synthesis must trace adopted concerns to supplied grounds, not turn reviewer agreement into fact. Text transcripts do not establish unseen diagram relationships. These are instructions to the model, not independently enforced truth checks.

The final response separates **required changes** (`revision_brief`), **optional ideas** (`optional_suggestions`) and **what to preserve** (`strengths`). Optional ideas do not affect the code-enforced verdict policy or substitute for a missing required brief. Exact duplicate strings in the two lists are removed while original model output remains archived. Prompts ask for one action per underlying issue and forbid adding unsupplied facts or commitments to replacement wording. These are judgment instructions, not a mechanical guarantee that every suggested sentence is faithful; the operator still checks the proposal.

Run with the neutral default first, then optionally supply a more specific brief:

```text
Purpose: share an early result, not promise a proven effect.
Audience: team leads deciding whether to try the approach.
Style: preserve the direct, measured tone.
Support: two teams reported shorter reviews; there was no comparison group.
```

Save it as `review-brief.md` and pass it with the artifact:

```bash
python -m agent_council review path/to/artifact.md --config=council.yaml --brief-file=review-brief.md
```

Python callers can supply `await council.run(artifact, review_brief="Purpose: ...")`; MCP `council_review` accepts the same optional text argument. A nonempty per-run brief **replaces** the optional top-level config `review_brief`; if omitted/None, that configuration value is used. Configs without the key (or with null) retain no brief. Invalid nonempty-text/UTF-8 inputs fail before review calls.

The effective brief reaches both rounds and synthesis. Configured role-specific `context_refs` still reach their reviewers; they are not removed or replaced by the brief. Explicit task requirements and applicable supplied context take precedence over neutral assumptions; conflicts must be disclosed. The neutral default invents no personal voice, banned patterns, goals or evidence. Without personal context, Voice and Strategy give bounded clarity/purpose reviews and identify unassessed personal dimensions. This grants no file/tool authority and changes no policy or quorum.

The returned `artifact_sha256` identifies the captured UTF-8 text that was actually reviewed. The archive uses that same snapshot even if the on-disk file changes during review. The effective brief, including a config default, is archived and hashed as `review_brief_sha256`. Callers must compare versions before acting on a verdict; Council does not publish or apply changes for them.

Reviewers may return structured `findings` with `location`, `concern`, `basis`, `impact` and `resolution`. Valid entries are retained separately as `r1_findings` and `r2_findings`, so a change of view remains inspectable. R2 `findings` is the complete remaining set, including an explicit empty list when all concerns were withdrawn. The older role-specific outputs are still accepted; known aliases such as `voice_violations` and `violations` are normalized without inventing missing details. Blank fields in normalized legacy records mean that detail was not supplied.

Returned `r2_findings: null` means R2 supplied no finding list (or failed/was disabled), not that every R1 concern was withdrawn. An explicit empty list is preserved as `[]`. These records support inspection of both rounds; automatic finding resolution and selective re-review are not implemented.

These changes establish clearer instructions and preserve their output; mock/scripted tests do **not** prove improved judgment by a real model. Validate usefulness on representative sound and flawed work before making quality claims.

### See what a complete review looks like

[`examples/article-review/`](examples/article-review/) is the primary example:
article, brief, supplied notes, explicit fictional voice profile, all R1/R2
responses, synthesis including its schema retry, enforced verdict and an
unreviewed author revision. [Read it in the walkthrough](https://avyayalaya.github.io/agent-council/walkthrough/).

[`examples/demo/`](examples/demo/) ships a historical fictional LinkedIn post, verdict and extracted revision brief. It illustrates the record format, not a current neutral-default judgment or evidence of review quality. The offline mock runtime likewise returns fixed fixture responses regardless of the artifact; use it for protocol checks, not substantive review.

### Tier classification

The Council is designed for **tier-1 artifacts** — the ones where review cost is justified:

- **Tier 1** (gates through Council): external-facing OR irreversible OR identity-shaping OR memory writes. Examples: published writing, public READMEs, investor messages, resume revisions, additions to a learnings file, memory writes.
- **Tier 2** (skips Council): internal drafts, dashboards, infrastructure, dispatch updates.
- **Tier 3** (1-in-5 sample): daily briefings, internal analyses, planning artifacts.

Tier classification is rule-based — glob patterns in `council.yaml#tier_rules`. The sweep applies skipping/sampling. An explicit `review` or `Council.run()` still reviews the requested artifact; its tier is metadata, not an automatic skip.

---

## Built for agents

The Council was designed to be invoked from outside an agent loop, not from inside it. That's not a stylistic choice — it's a **CI-tested invariant**:

```bash
PYTHONPATH=src python -m unittest tests.test_modularity_invariant -v
```

When Council is installed within the expected host-workspace layout, the prompt check scans that external system's `agents/*/prompt.md` files for known Council references, with explicit exemptions for routing agents. Those host-agent files are not shipped in this repository. The prompt check is skipped when the host directory or prompts are absent, as in a standalone checkout; the separate package-import isolation checks still run.

This means:

- An orchestrator can route any artifact to Council without touching the producing agent.
- Removing the Council leaves every producing agent functional; its effect on quality is not established by the modularity test.
- The Council ships as a **standalone runtime** — wire it into Emissary, MCP servers, slash commands, CI pipelines, or your own agent system without coupling.

[`AGENTS.md`](AGENTS.md) is the machine-readable capability manifest — agent orchestrators read this to route tasks without reading 1,300 lines of source.

---

## Customize

### Use a caller-supplied runtime

```python
from pathlib import Path
from agent_council.config import load_config
from agent_council.orchestrator import Council
from agent_council.runtimes.base import RuntimeAdapter
from agent_council.verdict import Verdict

async def review_with(runtime: RuntimeAdapter, artifact: Path) -> Verdict:
    config_path = Path("council.yaml").resolve()
    council = Council(
        load_config(config_path), config_path.parent, adapter=runtime
    )
    return await council.run(artifact, tier=1)
```

The keyword-only `adapter` skips configured runtime construction. Omitting it (or passing `None`) preserves the standalone default. All rounds, schema checks, policy and audit logging stay the same; the supplied adapter owns timeout handling and its identity is recorded in the log.

### Add a configured runtime adapter

Implement the existing [`RuntimeAdapter`](src/agent_council/runtimes/base.py) interface: `async invoke(prompt, context, model=None) -> str`, `health_check() -> bool`, and `adapter_name() -> str`. `invoke` must complete within the adapter timeout or raise `asyncio.TimeoutError`; runtime failures raise `RuntimeError`. To select it through YAML/CLI, register it in `src/agent_council/runtimes/__init__.py`. A caller-supplied adapter needs no registry change.

The built-in Claude and Ollama adapters share `run_subprocess(args, prompt=None)`: UTF-8 stdin when a prompt is supplied, closed stdin otherwise, expected launch errors reported as `RuntimeError`, and bounded communication cleanup after timeout or cancellation. Cleanup terminates the directly launched child; it is not a sandbox or a guarantee about arbitrary descendant processes. It can take up to five additional seconds, with an explicit warning if cleanup cannot finish. Windows commands exceeding the process-creation limit are rejected before launch without truncation. Use supported stdin transport for large prompts; this helper does not implement or accept the pending contributor Copilot adapter.

For Claude, an explicit `invoke(..., model=...)` overrides model settings in either `--model value` or `--model=value` flags. Without an override, existing flag selection still takes precedence over `runtime.model`. Health checks remain explicit; the review does not add hidden provider calls.

### Add a new deliberator

Drop a `prompts/<name>.md` following the 5-section template:

1. **Role declaration** — who you are, what you optimize for, what you do NOT do.
2. **Methodology** — numbered steps for reading the artifact and producing the critique.
3. **Context Verification Gate** — files this deliberator must have access to.
4. **Output schema** — matching the JSON shape in [`src/agent_council/schema.py`](src/agent_council/schema.py).
5. **Communication style** — 3–5 example phrases showing the deliberator's editorial voice.

Register the new role/rounds in `src/agent_council/schema.py` and add a block to `council.yaml#deliberators`. A prompt/config entry alone is insufficient: unregistered roles fail schema validation. Review the quorum and policy assumptions when changing the panel.

### Override the verdict policy

Tune `ship_min_score`, `soft_block_score`, and `hold_block_count` in `adjudicator.verdict_policy`. `VerdictPolicy.apply` computes the policy result and `orchestrator.merge_verdicts` enforces the model/policy merge. There is no constructor policy-injection parameter. Tests pin the default semantics; changing the merge rule is a separate code change.

---

## Audit log

Completed protocol runs append one line to the configured `council_log.jsonl`, including quorum and synthesis failures. Setup, programming and log-write errors may raise instead. The record is flat; this is an abridged shape (the real `deliberators` object contains the per-role records):

```json
{
  "v": 2,
  "span_id": "council-0123456789ab",
  "artifact_path": "path/to/artifact.md",
  "artifact_type": "linkedin_post",
  "verdict": "REVISE",
  "deliberators": {},
  "adjudicator_reasoning": "Enforced decision and reasons.",
  "revision_brief": "1. Required change.",
  "dissent_summary": "Remaining disagreement or review failures.",
  "adjudicator_error": null,
  "adjudicator_schema_failed": false,
  "adjudicator_reprompts": 0,
  "prior_verdicts_used": 3,
  "persisted": true
}
```

Raw attempts, retries and the artifact snapshot live under the configured archive directory, keyed by `span_id`. Per-role records include `succeeded` (valid R1), `error` (R1 failure), `r2_error`, and round schema-failure flags. `adjudicator_error` describes failed synthesis. Prior-verdict lookup supplies up to five same-type summaries to the Adjudicator only; this is context reuse, not proven learning or automatic quality improvement.

Filter with `jq` or the `audit` subcommand:

```bash
jq 'select(.verdict == "HOLD")' council_log.jsonl
python -m agent_council audit --since=7d --log=council_log.jsonl
```

---

## Runtimes

| Runtime | Recommended for | Notes |
|---|---|---|
| `claude_cli` | Production tier-1 gating | Requires Anthropic Claude CLI installed + authenticated. Default. |
| `copilot_acp` | Opt-in Copilot integration; used in the recorded article example | Requires exact Copilot CLI `1.0.119`, an explicit model and already inherited authentication. See [controls and limits](docs/copilot-acp.md). |
| `lmstudio` | Local sub-sample testing | HTTP 500 on large parallel prompts at default concurrency — tune `max_concurrent` and `context_length`. |
| `ollama` | Offline / local-first | Lower-end models may not satisfy the deliberator schema; fall back to `claude_cli` for production. |
| `mock_cli` | CI / smoke tests | Canned responses for testing the orchestrator without burning tokens. |
| `gh_models` | Stub (documented fallback) | Placeholder for future GitHub Models adapter. |

One adapter is used for all reviewers and synthesis. Per-deliberator `runtime_override` is not implemented; mixed-model panels are future work, not a current configuration option.

---

## Honest limitations

- **Soft file-path coupling.** Voice & Identity and Strategy & Stakes read external context files. What they contain is the operator's responsibility.
- **Same-model blind spots.** Separate first reviews protect distinct starting perspectives, not statistical independence. Reviewers can share errors and cross-reading can reinforce them. Mixed-model panels are not built in.
- **Evidence is bounded by supplied material.** Council does not retrieve cited URLs or perform source-finding. Supply relevant source text through `context_refs`; a citation alone does not mean its content was verified. Any tools available inside a provider runtime are outside this package's guarantees.
- **Permissive completeness.** Three valid R1 reviews can suffice and valid R1 can replace failed R2. `SHIP` does not mean all four reviews completed both rounds.
- **Evaluation remains open.** Mock tests establish protocol behavior, not superior judgments. Benchmark scaffolding exists, but no published comparative results establish a quality lift; the evaluation is planned in the [CHANGELOG](CHANGELOG.md).
- **Behavioral coupling on producing agents.** If a producing agent learns "the Council will catch X," it may loosen on X. Structural and unfixable inside the package; mitigation is operator discipline (periodic audits with Council OFF vs. ON).
- **Adjudicator non-determinism.** Same artifact can produce slightly different verdicts across runs. Documented; treated as honest LLM-as-judge variance.

---

## Tests

```bash
PYTHONPATH=src python -m unittest discover tests -v
```

The orchestrator tests use mock/scripted adapters, so no real model calls are needed. When validating a checkout, set `PYTHONPATH` to its `src` directory to avoid an installed copy. In PowerShell: `$env:PYTHONPATH = (Resolve-Path .\src).Path`, then `python -m unittest discover tests -v`.

---

## License

MIT. See [LICENSE](LICENSE).

---

## Citation

```
Agent Council: A runtime-portable adjudicator council for tier-1 artifact gating.
Python package v0.1.1, 2026. https://github.com/Avyayalaya/agent-council
```
