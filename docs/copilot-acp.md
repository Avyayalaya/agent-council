# Copilot ACP: text execution and provenance

This opt-in runtime sends the full Council context and role prompt as UTF-8
NDJSON over stdin to a fresh `copilot --acp` child. Prompts are never put on the
Windows command line, shortened or sent through a shell. There is no new SDK.
Policy, rounds, schema retries, neutral briefs and configured role contexts
remain Council responsibilities.

## First use

Start at the [README runtime block](../README.md#copilot-acp-opt-in-configured-runtime).
Keep the clone, prompt paths and writable Council log/archive paths available.
Use Copilot CLI **1.0.119**; other versions fail pending requalification.
This is an additive adapter, separate from the open `copilot_cli` contribution
in [#3](https://github.com/Avyayalaya/agent-council/pull/3).

**The pinned 1.0.119 profile has completed bounded live cohorts**, not broad
reliability, safety or review-quality qualification. The earlier 1.0.74-0
profile reported tool activity despite its filters and is now rejected.
The current profile also has an unexplained four-R1 timeout case; later
successful cohorts do not establish a fix. See [the evidence boundary](#evidence-boundary).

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
  configuration are intentionally imported. Memory and IDE autoconnect
  are disabled in that temporary configuration.
- `--available-tools=` explicitly selects no tools. This exact empty-list
  meaning is documented in release 1.0.115; it must not be used on older CLI
  versions that interpreted empty as all tools. No overlapping exclusion or
  invented tool name is used. Built-in MCP servers, ask_user, custom
  instructions, automatic updates, client telemetry and CLI logging are disabled.
- The new CLI removed `--no-remote`. Its official remote-control guide states
  that incoming control is **disabled by default**, enabled by interactive
  `/environments` and `/remote on` choices. The adapter imports no saved
  preferences, connects no IDE, invokes no slash commands and starts explicit
  ACP `--stdio`, not a TCP listener. Separately, `--sync-session=off` disables
  read-only account-history sync. This relies on the documented opt-in default,
  not an observed remote-service inventory or a universal network prohibition.
- `--disallow-temp-dir` removes automatic shared-temp path access; TEMP/TMP
  point into the disposable invocation directory. This is a path-grant
  restriction, not an OS sandbox. BASH_ENV and eager PowerShell resolution are
  disabled. Temporary `settings.json` disables memory and IDE autoconnect;
  no existing user/project hooks or plugins are imported. Managed policies
  are not overridden or certified absent.
- ACP advertises no client filesystem/terminal/auth capabilities and passes
  `mcpServers: []`. Any server request for a client capability, reported tool
  activity, allow-all/autopilot transition or explicit-model mismatch aborts
  the call. No permission is approved.
- The isolated official 1.0.119 portable executable initialized one ACP v1
  session with the explicit `claude-sonnet-5` selector and no prompt.
  Its ACP `tools/list` returns method-not-found, so receipts truthfully
  say `tool_inventory_observed: false`. No live tool inventory or OS-level
  sandbox guarantee is claimed. The preventative filter relies on the
  documented CLI contract; protocol guards cannot undo an already executed
  operation. The historical failure is not a test of the replacement profile.
  Its later completed live cohorts do not certify native filter enforcement;
  fake subprocess tests exercise fail-closed handling only.
- Startup (maximum 20 seconds), inference and direct-child cleanup are bounded.
  Timeout, cancellation, protocol errors or reported tool activity terminate
  and reap the owned child; there is no provider/runtime retry or text fallback.
  Cleanup failure is explicit. No arbitrary child-created process tree is
  certified by this implementation.

Timeouts retain `TimeoutError` but include only bounded phase/elapsed/limit
metadata, for example `phase=session_new; elapsed_seconds=20.012`.
Phases distinguish process creation, initialize/version response, session
creation, tools-list inspection and prompting; cleanup failures identify
`phase=cleanup`. The startup deadline (default/max 20 seconds) includes all
startup RPCs, even if the configured whole-invocation budget is 600 seconds.
The invocation budget includes startup, leaving only its remainder for the
prompt. Direct-child cleanup separately permits up to five seconds plus a
one-second stderr drain. Preparation (path resolution, temporary directories
and settings writes) is synchronous and precedes the measured startup budget;
it does not run a separate `--version` subprocess. Version is checked from
the asynchronous ACP initialize response.

Historical empty `TimeoutError` messages cannot identify their phase after
the fact. In a subsequent 1.0.119 cohort one case completed all nine slots;
another had four R1 timeouts while R2 and synthesis returned. This is a
reliability blocker, not proof of a 600-second inference timeout or of an
event-loop stall. The diagnostic change neither increases limits nor retries
failed invocations. No new provider probe is implied.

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

The historical 1.0.74-0 flags were
`--available-tools=view --excluded-tools=view`. The observed assistant-text prefix
`Info: Disabled tools: ...` omitted `view`, and one invocation emitted a native
tool notification. Official 1.0.107 release notes now explain that exclusions
had been ignored when an allowlist was also set; exclusions now remove even
allowlisted tools. This is a documented mechanism consistent with the failure,
not identification of which tool ran. The 1.0.119 profile instead uses the
documented explicit-empty declaration. All tool-activity guards remain fatal.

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
initialization and the honest missing-tools-list result.

The coordinating operator subsequently confirmed two bounded live cohorts
through the actual public `council_task_review` entry with the pinned 1.0.119
profile. Each used the same three real artifacts, with supplied briefs/support
and disclosed task context, and completed 27 submitted responses with zero
logged errors or schema reprompts:

| Frozen source | Three final verdicts |
|---|---|
| `8f8336b6e2a18f661bdb9172582e008e070215bd` | SHIP / SHIP / REVISE |
| `cdb569f423c1e27cb6ff46342d0416176f71cba1` | REVISE / SHIP / REVISE |

These are observed completions, not independent correctness judgments,
comparative quality results or evidence across six distinct artifacts.
Artifact/context limitations remain; these review-only runs supplied no host
completion checks or producer authority. The earlier current-profile four-R1
timeout remains unexplained, not fixed by later success. `tools/list` remains
unsupported; no OS sandbox or native/provider-retention certification follows.
Completion metadata for actual model, effort and usage was unavailable.
The active Agent Prime route remains unknown; these public runs do not establish
internal-host parity. No additional inference is performed by these docs or by
the no-prompt health check.

Protocol/CLI references (checked 2026-12-03):
[Copilot ACP](https://docs.github.com/en/copilot/reference/copilot-cli-reference/acp-server),
[remote-control opt-in/default](https://docs.github.com/en/copilot/how-tos/copilot-cli/use-copilot-cli/steer-remotely#preventing-remote-control),
[overlap fix, 1.0.107](https://github.com/github/copilot-cli/releases/tag/v1.0.107),
[explicit-empty fix, 1.0.115](https://github.com/github/copilot-cli/releases/tag/v1.0.115),
`copilot --help`, `copilot help config`, `copilot help environment`.
The 1.0.119 Windows x64 portable ZIP matched published SHA-256
`48fb079c4c86b14aa7670cf7e53dd16ce2d84719574bcf47e0a2ce23d56de06d`;
the extracted executable had a valid GitHub Inc. Authenticode signature and
SHA-256 `919215f03373b5c03fda173216e821036cc585adb8f2e79e59b5ec055a6cb2af`.
It was qualified side by side, without replacing the installed CLI.
ACP is preview; new CLI versions need requalification rather than relaxing the
version guard or silently dropping safety flags.
