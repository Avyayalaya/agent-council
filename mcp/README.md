# MCP server for agent-council

Exposes the Council quality gate to MCP-aware clients (Claude Desktop, Cursor, Cline, custom agents).

## Tools

| Tool | Purpose | Status |
|---|---|---|
| `council_review` | Run four reviewers and separate synthesis. Returns SHIP/REVISE/HOLD/INCOMPLETE, reasons, findings and reviewed-version identity. | Available |
| `council_task_review` | Capture one task/version review and Markdown report; no model-provided completion checks or repair authority. | Available, review-only |
| `council_sweep` | Sweep eligible artifacts under configured watch paths. | Not exposed; use the CLI |
| `council_audit` | Summarize the append-only log. | Not exposed; use the CLI |

## Install

```bash
pip install -e .
python -m pip install "mcp>=1.0"
```

The `mcp` package is required for the FastMCP server runtime. It is NOT a direct dependency of agent-council itself — only the MCP server needs it.

For the Claude Code plugin, the installed server imports its bundled `src/` directly; no separate Council package installation is needed. `${CLAUDE_PLUGIN_ROOT}` resolves script and default-config paths inside the installed plugin. `${PLUGIN_ROOT}` is not the documented Claude Code variable. See the root [installation guide](../README.md#install) for the marketplace coordinate and update commands.

For manual MCP registration, keep the clone available and choose the exact Python interpreter with `mcp` installed (an absolute interpreter path avoids PATH ambiguity). Copy `council.yaml.example` to your project, adjust its prompt paths to the clone, and set writable logging/archive paths. Relative paths in that config resolve against its directory. The bundled config uses a labelled neutral brief and loads no personal templates; your own voice/goals `context_refs` are optional. Inputs go to the configured runtime; logs and archives retain artifact snapshots and the effective brief locally. A plugin update is not a substitute for keeping your own configuration and records outside the plugin cache.

`council_review(artifact_path, tier=1, artifact_type=None, config=None, review_brief=None)` accepts an optional text brief describing purpose, audience, constraints and supplied support. It replaces config `review_brief`; omitted/None uses the config value, with no brief if that key is absent/null. The effective brief reaches both rounds and synthesis and is archived/hashed. It does not remove configured role context or grant tools; neutral assumptions yield to applicable supplied requirements/context. Results retain each round's normalized findings and expose `strengths`, `artifact_sha256` and `review_brief_sha256`. A supplied brief must be nonempty UTF-8-encodable text. Explicit review calls record the tier but do not skip/sample the requested artifact.

`council_provenance(config=None, check_runtime=False)` reports the actual serving
PID/instance, interpreter/module paths, startup/current source-file hashes,
loaded-function fingerprints and selected config/prompt hashes plus declared
adapter/model. No corpus, credentials, raw flags/env or full config is returned.
This is process evidence, not proof of provider behavior or source attestation.
`check_runtime=True` adds a no-model preflight only for configured `copilot_acp`;
it errors for other adapters rather than invoking their health checks. See
[Copilot ACP controls, auth constraints and retention limits](../docs/copilot-acp.md).
The configured adapter is used directly by `council_review`; no private bridge
or parent-injected runtime is required.

The result's `optional_suggestions` list is separate from required changes in `revision_brief` and choices to retain in `strengths`. Empty or omitted model suggestions do not alter the verdict policy.

`council_task_review(artifact_path, intent=None, requirements=None,
constraints=None, evidence=None, config=None, review_brief=None)` uses the same
configured Council and returns a durable task record plus a readable report.
It performs one review, never a producer repair or external action. Without
trusted host checks, essential criteria remain unassessed even on SHIP.
The host sets `COUNCIL_TASK_DIR`, or records use `council_tasks` beside the
configured log. Existing host path/tool approvals still apply; model-supplied
permission booleans cannot authorise writes or repairs.
See [the Python callback boundary, schema and offline proof](../docs/task-workflow.md).

For an explicitly authorized local review-and-revision workflow, use
`python -m agent_council revise` through the selected Python environment and
the host's native approvals. See [the document workflow](../docs/document-workflow.md).
This does not add a repair-permission boolean or producer callback to MCP.

## Configure your client

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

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

Restart Claude Desktop. The tools appear in the connected tools list.

### Cursor

Settings → MCP → Add new server. Same shape as above.

### Cline / Roo Cline (VS Code)

Edit `cline_mcp_settings.json` via the Cline extension. Same shape.

### Custom MCP client

The server uses stdio transport by default. Spawn the process, send JSON-RPC requests, read responses on stdout. See [MCP spec](https://modelcontextprotocol.io/) for the protocol.

## Verify

After registering, in Claude Desktop (or your client) ask:

> "Call `council_review` on my artifact with review_brief='Share an early result with team leads; preserve the measured tone.'"

The server exposes `council_review`; sweep and audit remain CLI operations, not currently available MCP tools. Use a mock-configured runtime for an offline protocol check.

## Manual test (no client)

```bash
python mcp/agent_council_mcp_server.py
```

The server starts and waits on stdio. Press Ctrl+C to exit.

## Limitations

- `council.yaml` must be resolvable — either via the `COUNCIL_CONFIG` env var, the `config` argument on each tool call, or by running from a directory containing `council.yaml`.
- Real Council runs are not fast — `council_review` on a 1,500-word artifact via `claude_cli` takes 5–7 minutes. Set generous client timeouts.
- That timing is a historical estimate, not a guarantee or a measurement of this release. Some clients enforce shorter tool-call limits; registering a local stdio server does not establish a qualified end-to-end workflow on every listed client.
- For CI / smoke testing, point `council.yaml#runtime.type` at `mock_cli` so verdicts come back instantly with canned responses.
