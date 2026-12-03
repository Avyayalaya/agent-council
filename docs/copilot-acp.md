# Copilot ACP: text execution and provenance

This opt-in runtime sends the full Council context and role prompt as UTF-8
NDJSON over stdin to a fresh `copilot --acp` child. Prompts are never put on the
Windows command line, shortened or sent through a shell. There is no new SDK.
Policy, rounds, schema retries, neutral briefs and configured role contexts
remain Council responsibilities.

## First use

Start at the [README runtime block](../README.md#copilot-acp-opt-in-configured-runtime).
Keep the clone, prompt paths and writable Council log/archive paths available.
Use Copilot CLI **1.0.74-0**; other versions fail pending requalification.
This is an additive adapter, separate from the open `copilot_cli` contribution
in [#3](https://github.com/Avyayalaya/agent-council/pull/3).

**Live text-only qualification remains blocked.** One review invocation at
candidate `29ffc586` reported tool activity despite the configured filters.
The invocation was aborted; its tool identity and execution status were not
retained. A no-model startup check cannot resolve that safety uncertainty.

Authentication is inherited only through the supported token environment
variables, in Copilot's normal precedence. Host settings (`COPILOT_GH_HOST`,
`GH_HOST`) and existing proxy/certificate routing are retained. The adapter
does not read token values into a receipt, write credentials to disk, log in,
or select another account. Native saved-account/keychain-only authentication
is **unsupported**: a disposable CLI home cannot safely import arbitrary user
configuration to reproduce that route. Missing inherited tokens are an error.
Inherited custom-provider variables are rejected, not removed to force a
different provider. Do not change global login/settings to make a check pass.

`health` and `council_provenance(check_runtime=True)` send initialize,
session/new and a read-only tools/list request, **no model prompt**. They prove
only that these startup operations worked. They may perform authentication or
model-catalog network requests; they are not offline or entitlement checks.
No automatic inference probe is made.

## Controls and what they establish

- Each call uses disposable workspace, CLI home and home-directory settings;
  no repository/custom instructions, installed personal plugins or private MCP
  configuration are intentionally imported. Hooks, memory and IDE autoconnect
  are disabled in that temporary configuration.
- Documented server flags set `--available-tools=view` and
  `--excluded-tools=view`: a known real tool is both the sole allowlisted tool
  and excluded. An empty allowlist or unknown tool name is not used as a guard.
  Built-in MCP servers, ask_user, custom instructions, remote control/export,
  automatic updates and CLI logging are disabled.
- ACP advertises no client filesystem/terminal/auth capabilities and passes
  `mcpServers: []`. Any server request for a client capability, reported tool
  activity, allow-all/autopilot transition or explicit-model mismatch aborts
  the call. No permission is approved.
- Installed 1.0.74-0 accepts these filters without the old unknown-ask_user
  notice. Its ACP `tools/list` returns method-not-found, so receipts truthfully
  say `tool_inventory_observed: false`. No live tool inventory or OS-level
  sandbox guarantee is claimed. The preventative filter relies on the
  documented CLI contract; protocol guards cannot undo an already executed
  operation. The live tool-activity observation below means the intended
  no-tool combination is not qualified. Fake subprocess tests exercise
  fail-closed handling, not native filter enforcement.
- Startup (maximum 20 seconds), inference and direct-child cleanup are bounded.
  Timeout, cancellation, protocol errors or reported tool activity terminate
  and reap the owned child; there is no provider/runtime retry or text fallback.
  Cleanup failure is explicit. No arbitrary child-created process tree is
  certified by this implementation.

The pinned native launcher can emit `Package extraction took 6368ms` on
**stderr before ACP initialization**; this is a package-unpacking timing line,
not an ACP event or a tool-filter/authentication notice. One complete ASCII
line matching `Package extraction took <duration>ms` is accepted per child:
the duration is an unsigned decimal integer (0 or up to nine digits without
leading zeros), terminated by LF or CRLF. Split reads and delayed pipe delivery
use the same rule, including delivery during cleanup after the response.
Receipts expose only `launcher_package_extraction_notices` (0 or 1), not raw
diagnostics. Every other stderr line, duplicate notice, unterminated fragment,
prefix/suffix or control sequence still fails closed. Unknown-tool, permission,
authentication and arbitrary informational messages are **not** exempted.

The adapter consumes only `agent_message_chunk` text. It never collects or
returns thought chunks or raw diagnostic/error text. Council archives therefore
contain submitted responses, not ACP hidden-thinking channels. CLI state is
temporary and removed after cleanup; **this does not certify what the native
CLI or provider may retain internally**, including during execution. There is
no supported claim of zero native/provider persistence or zero network export:
the selected provider necessarily receives the review input. Remote-session
export and telemetry overrides are disabled/omitted, not all service telemetry.
Use a different qualified route if these limits conflict with your requirements.

## Tool-activity diagnostics

The configured flags are still `--available-tools=view --excluded-tools=view`.
Installed `copilot help permissions` says the former disables all other tools
and the latter disables specified tools; these availability filters are distinct
from permission approval rules. Copilot's ACP documentation says both filters
apply to each new session. However, the observed assistant-text prefix
`Info: Disabled tools: ...` omitted `view`, and one invocation emitted a native
tool notification. This is a contradiction requiring investigation, not proof
of flag precedence, an authoritative tool inventory or identification of the
tool. No filter or permission guard is relaxed to work around it.

Every `tool_call` and `tool_call_update` remains fatal, including `kind=think`.
The runtime error now appends bounded labels, for example:

```text
[event=tool_call; tool=view; kind=read; status=in_progress]
```

`event` is the actual notification category. `tool` is the ACP `name` only when
it exactly matches a small built-in identifier allowlist; absent, unrecognised
or malformed names become `unknown`. A title is never treated as identity.
`kind` and `status` retain only known ACP enum values, otherwise `unknown`;
missing status is not inferred as pending. These are server-reported labels,
not independent proof of execution or safety. No call ID, title, arguments,
results, locations, arbitrary metadata or thought content is added to the
error. Existing per-reviewer `error`/`r2_error` and log fields carry the error,
so no new public verdict fields or raw-event archive are required.

For historical failures, `r1_schema_failed=true` means R1 was unusable, not
necessarily that a response failed JSON validation. The fan-out sets it when
an adapter raises before returning text as well. Inspect `error`, log
`schema_errors` and `reprompts` together: `adapter raised: RuntimeError` with
zero reprompts describes a runtime abort, not a schema retry. A valid R2 never
repairs an invalid R1 for quorum; the other three valid R1s met quorum in the
observed run. Neither a quorum nor a final HOLD makes that transport qualified.

## Live-process provenance

Call the specific installed server's `council_provenance(config=...)`, not an
ambient same-named tool. It returns:

- The **serving process** PID, random instance identity, initialization time,
  interpreter and package/module paths.
- Startup and current disk hashes for already-loaded Council modules and the
  server; fingerprints of actual function code objects held by that process.
- The checkout revision observed at server initialization, explicitly labelled
  a declaration rather than loaded-source attestation.
- The selected configuration's hash and opaque path identity, prompt hashes
  by role/slot, and declared adapter/model (including per-role model settings).

It does not return credentials, corpus content/context_refs, raw flags/env or
the full config. It does not recursively inspect private directories. A disk
file may change while old code remains loaded; the diagnostic reports these
separately. Function fingerprints do not cover every mutable global or prove
that source bytes equal executed code. Config/prompt hashes describe the files
selected **now**, not the exact snapshots of an earlier completed review.
Use the same server instance and pin the files for a controlled run; do not
substitute a separate import probe as process evidence.

`check_runtime=True` additionally runs the configured `copilot_acp` preflight,
never another adapter's possibly-model-backed health check. Unsupported adapters
or failed startup produce an error, not success-shaped provenance.

## Evidence boundary

Fake ACP subprocess checks cover large Unicode stdin payloads, model selection,
protocol/tool rejection, hidden-chunk exclusion, timeout/cancellation cleanup,
and the public configured MCP path. Installed-client checks cover no-prompt
initialization and the honest missing-tools-list result. They do not establish
real review quality, internal Agent Prime parity or a successful inference call.
Live cohort calls belong to the separately authorised coordinator audit.

Protocol/CLI references (consulted for this candidate):
[Copilot ACP](https://docs.github.com/en/copilot/reference/copilot-cli-reference/acp-server),
`copilot --help`, `copilot help config`, `copilot help environment`.
ACP is preview; new CLI versions need requalification rather than relaxing the
version guard or silently dropping safety flags.
