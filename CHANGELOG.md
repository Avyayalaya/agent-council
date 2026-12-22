# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Changed

- Synthesis guidance and its standalone skill lead with plain-language reasons
  and concrete fixes, with fictional examples. Required changes remain separate
  from optional suggestions, and uncertainty and dissent remain explicit.
- Task reports put the decision, reason, actions and disagreements before
  requirement/protocol details, with failed review rounds visible near the top.
  Verdict policy, machine-readable fields and runtime behavior are unchanged.
  Scripted tests cover presentation and compatibility, not live-model clarity.

### Planned for 0.2.0

- Empirical evaluation: AgentOS-Bench-style 3-arm benchmark (baseline / unified-judge / Council) with statistical confidence intervals
- Recursive Council-on-Council validation study
- Cross-model sanity check (one deliberator on a different model family)
- Companion paper released to arXiv
- BibTeX appendix with verified citations

## [0.1.6] - 2026-12-08

Plugin/APM `0.1.6`; Python package `0.1.1`. This is a source update delivered
through the default branch, without a separate tag or GitHub Release.
The bounded host evidence and its known checker limitation are recorded below.
See [release status and upgrading](docs/releases.md).

### Added

- Local `revise` command and `DocumentHost` over the existing task kernel:
  one initial review, criterion-level model checks, explicitly permitted text
  proposals and re-review. The original is retained, and applying or publishing
  a proposal remains separate.
- One-proposal default, whole-workflow budget, dry-run scope preview and retained
  host inputs/responses with one bounded schema-repair prompt per host response
  and no runtime retry. Content checks are labelled reviewer judgments;
  external-action criteria remain unassessed except the local source-byte guard.
- `document-revision` Skill for an existing Copilot/Agency host using its selected
  Python installation and native approvals. The first CLI path requires the
  qualified Copilot ACP text-only runtime; it does not broaden MCP authority.
- A recorded fictional budget-note workflow: REVISE, a one-value producer
  correction and SHIP after re-review. Earlier stops and the initial checker's
  incorrect `met` status remain disclosed. See the [case](examples/document-workflow/README.md);
  it establishes one operational path, not general judgment accuracy.

### Changed

- Public status and upgrade documentation distinguish published source, tags,
  release entries, installed process identity and host/runtime qualification.
- APM voice/strategy descriptions no longer require a personal corpus for a
  neutral review. The review protocol, thresholds and existing commands remain
  compatible.

## [0.1.5] - Source published 2026-12-08

Plugin/APM `0.1.5`; Python package `0.1.0`. Source was published through PRs #6,
#7 and #8. At this record's preparation, the latest tag remained `v0.1.4`;
source publication is distinct from a GitHub Release or an installed-client update.

### Added

- Interactive article loop, genuine recorded public-safe review trail and
  branded README/screenshots. The browser replays records; its voice preview
  saves nothing and the later author revision is explicitly not re-reviewed.
- Task reports expose valid per-round scores/block changes, participation counts
  and actual schema-reprompt outcomes. Missing legacy metadata is not backfilled;
  submitted model explanations remain separate from recorded values.
- Task review views/reports separate the configured base policy computation,
  submitted model recommendation/explanation and final enforced verdict.
- Public operator-audit guidance checks objections, repairs and strengths
  against captured context without adding a provider call or editing authority.

- Opt-in durable `TaskWorkflow` with stable declared requirements/origins, version/span/check accounting and at most two host-authorised producer repair/review cycles. Completion, Council verdict and action authority remain separate; original inputs are not overwritten.
- Review-only MCP `council_task_review`, original labelled standards packs and reusable JSON/Markdown task report with deterministic participation facts and typed R2 changes. Fictional three-tool offline fixtures cover repair, missing criteria and explicit stopping; no internal migration or real-model quality claim.
- Additive `copilot_acp` stdlib runtime with full stdin JSON-RPC prompts, explicit model selection, disposable state, bounded lifecycle and fixed text-only controls. Pinned to CLI 1.0.119 with inherited-token auth; two bounded live cohorts later completed, not broad reliability/safety/quality qualification. See the [runtime evidence and unresolved limits](docs/copilot-acp.md#evidence-boundary). Separate from the open `copilot_cli` contribution in #3.
- Read-only MCP `council_provenance` from the serving process, distinguishing checkout/disk declarations from loaded-function fingerprints and current config/prompt hashes; optional no-model ACP startup check.
- Optional per-run review brief across Python, CLI (`--brief-file`) and MCP, shared with reviewers and synthesis and archived with a content hash.
- Optional config `review_brief` fallback, archived/hashed as the effective brief. An explicit per-run brief replaces it; legacy configs without it keep no brief.
- Structured per-round findings preserving location, concern, grounds, consequence and resolution, with legacy output compatibility and explicit empty findings.
- Synthesis strengths identifying useful choices to preserve, surfaced in human-readable review output.
- Separate optional suggestions from required changes and preserved strengths, with validated list entries and exact-duplicate removal.

### Changed

- Replace the rejected 1.0.74-0 overlapping filters with the documented 1.0.119 explicit-empty tool declaration. Restrict shared-temp grants, disable history sync and use isolated documented opt-in remote defaults after removal of `--no-remote`. Initial no-prompt initialization and later bounded live cohorts are documented separately; no native filter-enforcement certification.
- Keep all Copilot ACP tool activity fatal while adding only bounded event, known tool-name, kind and status labels to errors. Document historical tool activity, the unresolved current-profile timeout and the non-exclusive meaning of reviewer schema-failure flags; no filter or policy change.
- Accept only the pinned Copilot launcher's exact package-extraction timing line on stderr, including fragmented/delayed delivery; other diagnostics remain fail-closed and receipts report only a notice count.
- Reviewer prompts and standalone skills ground feedback in supplied purpose, evidence and voice requirements; permit sound work to pass without invented criticism; require reasons for changes of view.
- Require faithful quotation and scope before criticism, distinguish evidence provenance and prevent cross-read/synthesis from upgrading unsupported reviewer inferences to facts. Uninspectable visual relationships remain unassessed.
- Replace personal/executive/banned-pattern defaults with a labelled neutral bundled brief and opt-in personal context. Configured user context is retained; missing personal material permits a bounded clarity/purpose review rather than a setup error.
- Align concrete prompt/Skill JSON examples with structured findings, strengths, optional suggestions and meaningful R2 changes. Remove misleading standalone/runtime equivalence and unsupported model-test metadata. No schema, policy, quorum, rounds or retry changes.
- Reviewers and synthesis are instructed not to add unsupplied facts or commitments in suggested repairs, and to state each necessary change once rather than duplicating reviewer perspectives.
- Explicit Claude model overrides now take precedence over either configured model-flag form; omission retains configured flag precedence.

### Fixed

- Correct the stale CLI module description: sweep dispatches to the implemented sweep runner, not a NotImplementedError placeholder.
- Use the actual `agent-council@agent-council` marketplace coordinate and the documented `${CLAUDE_PLUGIN_ROOT}` variable for cached plugin paths.
- Remove APM-only named skill objects from the Claude marketplace entry; the plugin manifest discovers the five bundled Skills. The previous entry failed Claude Code's marketplace schema validation.
- Align plugin/APM release versions and describe four reviewers plus separate synthesis, INCOMPLETE, runtime prerequisites and provider authentication accurately.
- Route the plugin review command through its bundled MCP server rather than an unrelated globally installed Council. Document namespaced commands, updates, example-context and local-storage limitations.
- Include packaging regressions in the existing unittest discovery path.
- Fail closed with INCOMPLETE when optional reviewer detail cannot be repaired after the existing schema retry despite valid decision fields, so discarding a malformed explanation cannot erase a blocking decision.
- Reject non-finite reviewer scores through schema validation so they cannot count toward quorum or replace a valid first-round score/block.
- Reject unencodable review briefs before model calls and encode subprocess input before launching a child, avoiding late hash failures and stranded processes.
- Archive the exact captured artifact text rather than rereading an edited file after review; expose its hash in returned verdicts.
- Preserve supplied review briefs' UTF-8 bytes and line endings when archiving, including Windows CRLF, so the archive matches the reviewed input hash.
- Preserve known `violations` output alongside older finding aliases instead of losing it from structured summaries.
- Normalize expected subprocess launch failures, drain the directly launched child after timeout/cancellation, reject oversized Windows commands without truncation, and validate subprocess timeouts.
- Show valid-R1 fallback blocking flags correctly in human-readable CLI output.

These changes have offline contract/regression coverage; improved real-model judgment is not established by scripted tests.

## [0.1.4] — 2026-07-15

### Fixed

- The bundled `.mcp.json` now sets `COUNCIL_CONFIG` to the shipped `council.yaml.example`. Plugin installs can call `council_review` without passing `config=` on every invocation or creating a separate `council.yaml` first.

## [0.1.3] — 2026-06-09

### Fixed

- Removed parent-directory traversal from the deliberator skills. Each `skills/*/SKILL.md` cross-referenced its sibling skills with markdown links of the form `[skeptic-review](../skeptic-review/)`. The skill-spec validator rejects `../` file references ("references must stay within the skill directory"), failing `skill-validator` on the awesome-copilot intake (github/awesome-copilot#1850). Sibling references are now rendered as inline code (`` `skeptic-review` ``) — same cross-reference meaning, no path traversal. The `composes_with` frontmatter (which already used plain `skill:` names, not paths) is unchanged.

## [0.1.2] — 2026-06-09

### Fixed

- Added a root-level `plugin.json` so the plugin manifest is discoverable at the install/submission root. Harnesses and quality gates that look for `plugin.json` at the plugin root (rather than only under `.claude-plugin/`) now resolve the manifest. This unblocks the awesome-copilot external-plugin intake (github/awesome-copilot#1850), whose `skill-validator` and install smoke test reported "No plugin.json found in submission root."
- Declared component pointers (`commands`, `skills`, `mcpServers`) explicitly in both the root and `.claude-plugin/` manifests so each surface is discoverable without relying on directory-convention auto-detection.

### Changed

- Version markers aligned to 0.1.2 across `plugin.json`, `.claude-plugin/plugin.json`, `.claude-plugin/marketplace.json`, and `apm.yml`. No Python package, MCP server, runtime adapter, or test changes — `pyproject.toml` remains at 0.1.0 (the Python package is unchanged from v0.1.0).

## [0.1.1] — 2026-05-29

### Added

- 5 deliberator-as-Skills under `skills/`: `skeptic-review`, `voice-identity-review`, `evidence-calibration-review`, `strategy-stakes-review`, `adjudicator-synthesis` — each ~200-260 lines following the Anthropic Skill format (frontmatter + Purpose + When to Use / NOT use + Standalone vs Composed + Method + Output Format + Worked Example + Failure Modes + Related)
- `composes_with` relations between the 5 skills (use-together, produces-input-for, consumes-output-of) so any APM harness can route between them
- `composes_with` relations to `pm-skills` (specification-writing, executive-writing, narrative-building, discovery-research, competitive-market-analysis, metric-design-experimentation, product-strategy, go-to-market-strategy, stakeholder-alignment, multi-channel-publishing) — the Council deliberators are pre-wired to review pm-skills outputs
- `apm.yml` and `.claude-plugin/marketplace.json` updated to list the new skills with paths
- README "Use in the analytics product CLI / any APM harness" section documenting the Skills as the interactive single-perspective review surface alongside the CLI as the automated multi-round Council

### Changed

- Package description updated to surface Skills + slash commands + MCP server as three distinct surfaces with clear use cases
- `keywords` in apm.yml added `copilot-cli` and `skills`

### Notes for reviewers

This release addresses awesome-copilot review feedback (github/awesome-copilot#1850) flagging that Claude Code slash commands are not respected by the analytics product CLI. The slash commands stay in place for Claude Code ergonomics. The new Skills give the analytics product CLI (and any APM-installed harness) the methodology inline — install one Skill to play a single deliberator role on a doc you are editing, compose 2-3 Skills for richer ad-hoc review, or run the full automated 5-deliberator Council via the unchanged CLI / MCP surface. The Python package, MCP server, runtime adapters, and 105 unit tests are unchanged from v0.1.0.

## [0.1.0] — 2026-05-18

### Added

- Initial public release
- 5 role-conditioned deliberators: Skeptic, Voice & Identity, Evidence & Calibration, Strategy & Stakes, Adjudicator
- 2-round async protocol with cross-read rebuttal
- Adjudicator merge + D6 compounding loop (prior-verdict lookup on same artifact_type)
- Verdict-policy override (Adjudicator can downgrade HOLD → REVISE on non-irreducible 3+ blocks)
- 4 runtime adapters: `claude_cli`, `lmstudio`, `ollama`, `mock_cli`
- Documented fallback stub for `gh_models`
- CLI subcommands: `review`, `sweep`, `audit`
- Schema enforcement with single re-prompt and no-dissent fallback
- Audit log in `council_log.jsonl` (append-only, Rule 35 v2 format)
- Tier classification (rule-based)
- Modularity invariant test — CI-tested separation from any host operator system
- 105 unit tests
- Claude Code plugin manifest (`.claude-plugin/`) with `/council-review` and `/council-sweep` slash commands
- Example stub files for voice corpus, goals doc, and persona DNA

### Known limitations

- Empirical evaluation deferred to 0.2 — v0.1.0 ships architecture + design only
- Same-model self-style risk when all deliberators run on the same underlying model
- Adjudicator non-determinism on same artifact across runs (honest LLM-as-judge variance)
- LM Studio HTTP 500 on large parallel prompts at default concurrency

[Unreleased]: https://github.com/Avyayalaya/agent-council/compare/v0.1.1...HEAD
[0.1.1]: https://github.com/Avyayalaya/agent-council/releases/tag/v0.1.1
[0.1.0]: https://github.com/Avyayalaya/agent-council/releases/tag/v0.1.0
