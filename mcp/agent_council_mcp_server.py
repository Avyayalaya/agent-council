#!/usr/bin/env python3
"""
Agent Council MCP Server — exposes the Council quality gate to MCP-aware
clients (Claude Desktop, Cursor, Cline, custom agents).

Tools:
  - council_review(artifact_path, tier=1, artifact_type=None, config=None, review_brief=None)
      Run four reviewers and a separate synthesis on an artifact. Returns the full Verdict
      structure (per-deliberator rounds, verdict, reasoning and revision_brief).
      The audit row is also appended to council_log.jsonl.
  - council_provenance(config=None, check_runtime=False)
      Read-only live-process/source/config receipt; optional no-model ACP preflight.
  - council_task_review(artifact_path, intent=None, requirements=None, ...)
      One captured task review/report; no producer/check authority deserialization.

Future tools (v0.1.2+):
  - council_sweep: bulk review over watch paths
  - council_audit: query the append-only log

Start (manual): python mcp/agent_council_mcp_server.py
Register in your client's MCP config:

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

Requires:
  - The `agent-council` package installed (pip install -e .)
  - A council.yaml in the working directory OR the COUNCIL_CONFIG env var set
  - The `mcp` package (pip install mcp>=1.0)
"""
from __future__ import annotations

import os
import sys
from dataclasses import asdict, is_dataclass
from pathlib import Path
from typing import Any

# Make sure src/ is importable when running from the repo root
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
sys.path.insert(0, str(REPO_ROOT / "src"))

try:
    from mcp.server.fastmcp import FastMCP
except ImportError as e:
    print(
        "ERROR: The `mcp` package is required. Install with: pip install mcp>=1.0",
        file=sys.stderr,
    )
    raise SystemExit(1) from e

try:
    from agent_council.orchestrator import Council
    from agent_council.config import load_config
    from agent_council.provenance import ProcessProvenance
    from agent_council.task import Requirement, RunBudget, SuppliedSource, TaskSpec, TaskWorkflow
    from agent_council.task_report import render_task_report
except ImportError as e:
    print(
        f"ERROR: agent_council package not found. Install with: pip install -e .\n"
        f"  Detail: {e}",
        file=sys.stderr,
    )
    raise SystemExit(1) from e


def _resolve_config(explicit: str | None) -> Path:
    """Resolve the council.yaml location.

    Order: explicit arg > COUNCIL_CONFIG env var > ./council.yaml > error.
    """
    if explicit:
        return Path(explicit).expanduser().resolve()
    env_path = os.environ.get("COUNCIL_CONFIG")
    if env_path:
        return Path(env_path).expanduser().resolve()
    cwd_candidate = Path.cwd() / "council.yaml"
    if cwd_candidate.exists():
        return cwd_candidate
    raise FileNotFoundError(
        "No council.yaml found. Pass `config=` explicitly, set COUNCIL_CONFIG, "
        "or run from a directory containing council.yaml."
    )


def _verdict_to_dict(verdict: Any) -> dict[str, Any]:
    """Convert a Verdict dataclass (or already-dict) into JSON-safe dict."""
    if is_dataclass(verdict):
        return asdict(verdict)
    if isinstance(verdict, dict):
        return verdict
    # Fall back: rely on attribute access
    return {k: getattr(verdict, k) for k in dir(verdict) if not k.startswith("_")}


mcp = FastMCP("agent-council")


@mcp.tool()
async def council_review(
    artifact_path: str,
    tier: int = 1,
    artifact_type: str | None = None,
    config: str | None = None,
    review_brief: str | None = None,
) -> dict[str, Any]:
    """Run the Council on a single text artifact.

    Args:
        artifact_path: Absolute or relative path to the artifact to review.
        tier: Recorded tier classification. Explicit reviews do not skip/sample.
        artifact_type: Optional controlled-vocabulary label (e.g. "linkedin_post").
            Used for the D6 compounding loop — verdict history is keyed on this.
            If omitted, derived from tier_rules globs in council.yaml.
        config: Optional path to council.yaml. Defaults to $COUNCIL_CONFIG or
            ./council.yaml.
        review_brief: Optional text describing purpose, audience, constraints
            and supplied support. Replaces config review_brief when supplied;
            None uses that default, if any. The effective brief is shared with
            all reviewers and synthesis, archived and hashed.

    Returns:
        Full verdict dict with per-deliberator outputs, Adjudicator synthesis,
        verdict (SHIP/REVISE/HOLD/INCOMPLETE), strengths and revision_brief.
        The audit row is also appended to council_log.jsonl.
    """
    cfg_path = _resolve_config(config)
    cfg = load_config(cfg_path)
    artifact = Path(artifact_path).expanduser().resolve()
    if not artifact.exists():
        raise FileNotFoundError(f"Artifact not found: {artifact}")

    council = Council(cfg, config_dir=cfg_path.parent)
    verdict = await council.run(
        artifact, tier=tier, artifact_type=artifact_type, review_brief=review_brief
    )
    return _verdict_to_dict(verdict)


@mcp.tool()
async def council_task_review(
    artifact_path: str,
    intent: str | None = None,
    requirements: list[dict[str, Any]] | None = None,
    constraints: list[dict[str, Any]] | None = None,
    evidence: list[dict[str, Any]] | None = None,
    config: str | None = None,
    review_brief: str | None = None,
) -> dict[str, Any]:
    """Capture one task review and a readable report, never grant producer authority.

    Requirements/constraints: id, text, origin, criterion, optional essential
    (boolean, defaults true) and kind (content/action). Evidence: id, passage,
    origin, reference. Origins are caller declarations, not authenticated grants.
    No supplied assessment/permission boolean can complete criteria or enable
    writes/repairs. The trusted Python host must provide check/producer callbacks
    and actual scoped authority for repair cycles. This MCP entry only reviews.

    Records use the host's COUNCIL_TASK_DIR or the configured Council log
    directory's council_tasks subdirectory. Existing host tool/path approval is
    still required; this function adds no filesystem or publication permission.
    """
    path = _resolve_config(config)
    cfg = load_config(path)
    task = TaskSpec(
        intent=intent if intent is not None else "Review the supplied artifact against its stated purpose",
        intent_origin="caller-declared" if intent is not None else "default",
        requirements=tuple(Requirement(**item) for item in (requirements or [])),
        constraints=tuple(Requirement(**item) for item in (constraints or [])),
        evidence=tuple(SuppliedSource(**item) for item in (evidence or [])),
    )
    council = Council(cfg, config_dir=path.parent)
    directory = Path(os.environ["COUNCIL_TASK_DIR"]) if os.environ.get("COUNCIL_TASK_DIR") else (
        council.log.log_path.parent / "council_tasks"
    )
    record = await TaskWorkflow(council, directory).run(
        Path(artifact_path).expanduser(), task,
        budget=RunBudget(max_reviews=1, max_repairs=0), review_brief=review_brief,
    )
    return {"task": record, "report": render_task_report(record)}


@mcp.tool()
async def council_provenance(
    config: str | None = None, check_runtime: bool = False,
) -> dict[str, Any]:
    """Describe this MCP process and selected config without model inference.

    Does not return credentials, corpus, raw flags/env or full config. Hashes
    describe selected files now, not a completed review or provider outcome.
    check_runtime starts a disposable no-prompt session only for copilot_acp;
    it never logs in, switches accounts, or invokes another adapter's health.
    """
    path = _resolve_config(config)
    receipt = _PROCESS_PROVENANCE.describe(path)
    if check_runtime:
        from agent_council.runtimes.copilot_acp import CopilotACPAdapter
        cfg = load_config(path)
        if (cfg.get("runtime") or {}).get("type") != "copilot_acp":
            raise ValueError("No-model runtime preflight is supported here only for copilot_acp")
        receipt["runtime_preflight"] = await CopilotACPAdapter(cfg["runtime"]).preflight()
    return receipt


_PROCESS_PROVENANCE = ProcessProvenance(Path(__file__), sys.modules[__name__])


if __name__ == "__main__":
    # FastMCP handles stdio transport by default
    mcp.run()
