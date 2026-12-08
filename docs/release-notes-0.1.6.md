# Changes in 0.1.6

Plugin/APM version: `0.1.6`. Python package version: `0.1.1`.
These notes describe the source update merged into the default branch,
not a separate GitHub Release. Existing users can update from GitHub;
no prerelease label is required.

## Review a document, propose a revision and review it again

The new local `revise` command runs a bounded document workflow through the
configured Copilot ACP runtime. It captures the original, runs Council and
content checks, requests an authorized proposal after an actionable REVISE,
then reviews the proposal and writes a report.

The default allows one proposal and two reviews. `--dry-run` shows the selected
inputs, runtime and budget without model calls or records. `--allow-proposals`
records the caller's choice within the host's actual permissions; it does not
grant publication or filesystem authority. The selected source is never
overwritten. The new `document-revision` Skill describes this existing-host
invocation path.

Council's roles, review rounds, quorum and verdict policy are unchanged. The
MCP task tool still performs one review and no repairs.

## What the recorded run demonstrates

A fictional five-seat budget note completed REVISE -> proposal -> SHIP using
Windows/Python 3.13, Copilot CLI `1.0.119`, `copilot_acp` and explicit
`claude-sonnet-5`. It took 21 model requests and 195.86 seconds. The proposal
changed only the incorrect `$50` subtotal to `$60`; the original stayed intact.

The [recorded case](../examples/document-workflow/README.md) also preserves the
initial checker's erroneous `met` status and discloses two earlier stops.
Model-assessed content checks are judgments, not independent fact verification.
Completion is scoped to the recorded checks; the writer still inspects the
proposal and decides whether to use it. This is a supervised workflow,
not a general reliability or customer-outcome claim.

## Installation and compatibility

Use the [upgrade guide](releases.md) to choose the intended source and Python
environment. Verify the loaded path rather than relying only on a version
string. Existing configs and review commands remain supported; personal files
and audit records should stay outside the source checkout.

The live document CLI currently requires the Copilot ACP text-only profile,
CLI `1.0.119` and already authorized inherited authentication. It does not
install a provider, switch accounts or retarget existing MCP registrations.
Other host/runtime combinations need their own qualification.

See the [document workflow guide](document-workflow.md) for criteria, budgets,
errors, retained records and the boundary between a proposal and an applied edit.
