---
title: MCP server
layout: default
nav_order: 3
---

# MCP server

Use the Council from Claude Desktop, Cursor, Cline, or any MCP-aware client.
{: .fs-6 .fw-300 }

---

## Install

```bash
python -m pip install "mcp>=1.0"
```

The `mcp` package is required for the FastMCP server runtime. It is NOT a direct dependency of agent-council itself — only the MCP server needs it.

Keep a source clone available for manual registration. Use the Python interpreter where `mcp` is installed, an absolute server path, and your own configuration with prompt paths adjusted to that clone and writable logging/archive paths. Relative configuration paths resolve against the configuration's directory. The Claude Code plugin instead imports its bundled source using `${CLAUDE_PLUGIN_ROOT}`; see the [installation guide](https://github.com/Avyayalaya/agent-council#install) for prerequisites and updates. The bundled config uses a labelled neutral brief, with personal voice/goals context optional and no templates loaded by default. Inputs go to the configured runtime; local archives retain the reviewed artifact and effective brief.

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

Restart Claude Desktop.

### Cursor

Settings → MCP → Add new server. Same shape as above.

### Cline / Roo Cline (VS Code)

Edit `cline_mcp_settings.json` via the Cline extension. Same shape.

### Custom MCP client

The server uses stdio transport by default. Spawn the process, send JSON-RPC requests, read responses on stdout. See the [MCP spec](https://modelcontextprotocol.io/) for the protocol.

---

## Tools

| Tool | Purpose | Status |
|---|---|---|
| `council_review` | Run four reviewers and separate synthesis, with an optional review brief | Available |
| `council_provenance` | Read-only serving-process/code/config receipt; optional no-model Copilot ACP preflight | Available |
| `council_task_review` | One captured task review and public report; completion checks unassessed, no producer or repair authority | Opt-in engineering candidate |
| `council_sweep` | Bulk review over watch paths | Not exposed; use the CLI |
| `council_audit` | Query the append-only log | Not exposed; use the CLI |

The optional `review_brief` text describes purpose, audience, constraints and supplied support. A nonempty per-run value replaces config `review_brief`; omitted/None uses that config value, or no brief if absent/null. The effective brief is shared with each reviewer and synthesis, archived and hashed, without changing quorum or granting tool access. Configured role context still reaches its reviewers; neutral defaults do not override applicable supplied context. Returned records include normalized findings from both rounds, optional `strengths`, and the hashes of the captured artifact and effective brief. `artifact_sha256` identifies the text actually reviewed, even if the on-disk artifact changes during the run.

`optional_suggestions` contains non-blocking ideas, separate from required changes in `revision_brief` and choices to preserve in `strengths`. The code-enforced verdict rules do not depend on these optional suggestions.

`council_task_review(artifact_path, intent=None, requirements=None,
constraints=None, evidence=None, config=None, review_brief=None)` uses the
configured Council factory and returns `{"task": ..., "report": ...}`.
It performs one review only: no producer, completion-check callback or repair
authority is accepted. Essential checks remain unassessed even on SHIP.
The host sets `COUNCIL_TASK_DIR`, otherwise task records go into `council_tasks`
beside the configured log. Records retain raw artifacts and supplied evidence:
use private storage outside version control, or add consumer-project ignores
for custom locations. This repository ignores generated `council_tasks/` and
`local-task-records/` directories; those ignores do not configure other projects.
Existing host path/tool approvals still apply; model permission fields grant
no writes, repairs or publication. See [task workflow](task-workflow.html).
Its new reports separate base policy, model explanation and final verdict;
legacy review responses do not acquire missing fields. Use
[the operator-audit guide](auditing-output.html) before acting on either surface.

---

## Verify

After registering, in Claude Desktop (or your client) ask:

> "List the agent-council tools and call `council_review` on path/to/artifact.md."

You should see the tool registered and receive a full verdict structure back.

---

## Manual test

```bash
python mcp/agent_council_mcp_server.py
```

The server starts and waits on stdio. Press Ctrl+C to exit.

---

## Limitations

- `council.yaml` must be resolvable — either via the `COUNCIL_CONFIG` env var, the `config` argument on each tool call, or by running from a directory containing `council.yaml`.
- Real Council runs are not fast — `council_review` on a 1,500-word artifact via `claude_cli` takes 5–7 minutes. Set generous client timeouts.
- This is a historical estimate, not a measurement of the current release. Some clients have shorter tool-call limits; configuration compatibility alone does not qualify every client/runtime pairing.
- For CI / smoke testing, point `council.yaml#runtime.type` at `mock_cli` so verdicts come back instantly with canned responses.
