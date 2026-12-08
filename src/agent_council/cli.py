"""CLI entrypoint — `python -m agent_council` and the `agent-council` script.

Subcommands:
    review  — gate a single artifact through the Council
    revise  — review and propose bounded revisions through the local document host
    sweep   — review configured watch paths, with a dry-run inventory option
    audit   — summarize the JSONL log (verdict distribution, etc.)
    health  — health-check the configured runtime
    bench   — run one category/mode cell of the AgentOS-Bench harness (W2)

Exit codes:
    0 SHIP, 1 REVISE, 2 HOLD, 3 INCOMPLETE, 4 NOT_FOUND, 5 CONFIG_ERROR.
"""

from __future__ import annotations

import argparse
import asyncio
from dataclasses import asdict
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path

# --- Windows UTF-8 stdout patch (Wave 7 / 2026-05-11) -----------------------
# Windows default console codepage is cp1252, which crashes on common unicode
# glyphs the council emits (arrows, em-dashes, smart-quotes). Verdicts are
# persisted to JSONL BEFORE the print, but stdout output is lost. Reconfigure
# stdout/stderr to UTF-8 so the human-readable verdict survives.
if sys.platform == "win32":
    for _stream in (sys.stdout, sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8")
        except (AttributeError, ValueError):
            # AttributeError: redirected stream lacks reconfigure (e.g. test capture).
            # ValueError: stream already detached. Either way, ignore — best effort.
            pass

from agent_council.config import load_config, validate_config
from agent_council.orchestrator import Council
from agent_council.tier import TierClassifier
from agent_council.verdict import (
    EXIT_HOLD,
    EXIT_INCOMPLETE,
    EXIT_NOT_FOUND,
    EXIT_REVISE,
    EXIT_SHIP,
)

EXIT_CONFIG_ERROR = 5


def build_parser() -> argparse.ArgumentParser:
    """Build the top-level argument parser."""
    parser = argparse.ArgumentParser(
        prog="agent-council",
        description=(
            "Text review with four reviewers, two review rounds and separate synthesis; "
            "returns SHIP / REVISE / HOLD / INCOMPLETE."
        ),
    )
    sub = parser.add_subparsers(dest="command", required=True)

    # review
    p_review = sub.add_parser("review", help="Gate a single artifact.")
    p_review.add_argument("artifact", help="Path to the artifact file.")
    p_review.add_argument("--tier", type=int, default=None, help="Override tier classification.")
    p_review.add_argument("--config", required=True, help="Path to council.yaml.")
    p_review.add_argument("--json", action="store_true", help="Print verdict as JSON.")
    p_review.add_argument("--brief-file", help="UTF-8 file describing purpose, audience, constraints and supplied support.")

    p_revise = sub.add_parser("revise", help="Review and propose bounded document revisions; preserve the original.")
    p_revise.add_argument("artifact", help="Selected UTF-8 text document.")
    p_revise.add_argument("--config", required=True, help="Explicit existing Council runtime configuration.")
    p_revise.add_argument("--brief-file", required=True, help="UTF-8 purpose, audience and requirements.")
    p_revise.add_argument("--requirements-file", help="Optional JSON list of explicit content/action criteria.")
    p_revise.add_argument("--source-file", action="append", default=[], help="Permitted UTF-8 supporting passage file; repeatable.")
    p_revise.add_argument("--record-dir", required=True, help="Host-approved destination for captures, proposals and reports.")
    p_revise.add_argument("--allow-proposals", action="store_true", help="Explicitly permit the bounded producer calls; never source overwrite.")
    p_revise.add_argument("--max-repairs", type=int, choices=(1, 2), default=1)
    p_revise.add_argument("--timeout-seconds", type=float, default=1200)
    p_revise.add_argument("--dry-run", action="store_true", help="Validate inputs and show scope without model calls or record writes.")
    p_revise.add_argument("--json", action="store_true")

    # sweep
    p_sweep = sub.add_parser(
        "sweep",
        help="Daily artifact harvester — walks watch paths and queues eligible tier-1/3 artifacts.",
    )
    p_sweep.add_argument("--since", default="24h", help="Time window: Nh/Nd/Nw or ISO-8601.")
    p_sweep.add_argument("--config", required=True, help="Path to council.yaml.")
    p_sweep.add_argument(
        "--force",
        action="store_true",
        help="Re-gate artifacts already in council_log.jsonl.",
    )
    p_sweep.add_argument(
        "--dry-run",
        action="store_true",
        help="Classify + filter without invoking the orchestrator.",
    )

    # audit
    p_audit = sub.add_parser(
        "audit",
        help="Markdown audit of council_log.jsonl — verdicts, behavior, drift.",
    )
    p_audit.add_argument("--log", default="./council_log.jsonl", help="Path to council_log.jsonl.")
    p_audit.add_argument(
        "--since",
        default="7d",
        help="Window: Nh/Nd/Nw or ISO-8601 (default 7d).",
    )
    p_audit.add_argument("--config", help="Optional: path to council.yaml for path-resolving the log.")
    p_audit.add_argument("--output", "--out", dest="output", help="Write report to file instead of stdout.")
    p_audit.add_argument("--json", action="store_true", help="Emit JSON instead of markdown.")
    p_audit.add_argument(
        "--min-drift-records",
        type=int,
        default=5,
        help="Minimum N records per side for drift detection (default 5).",
    )

    # health
    p_health = sub.add_parser("health", help="Health-check the configured runtime.")
    p_health.add_argument("--config", required=True)

    # validate-config helper
    p_val = sub.add_parser("validate-config", help="Validate a council.yaml file.")
    p_val.add_argument("config")

    # bench (W2) — register via the bench module so the parent CLI stays thin.
    from agent_council.bench.cli import add_bench_parser

    add_bench_parser(sub)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point used by ``python -m agent_council`` and the console script."""
    parser = build_parser()
    args = parser.parse_args(argv)

    if args.command == "review":
        return _cmd_review(args)
    if args.command == "revise":
        return _cmd_revise(args)
    if args.command == "sweep":
        from agent_council.sweep import run_sweep

        return run_sweep(args)
    if args.command == "audit":
        from agent_council.audit import run_audit

        return run_audit(args)
    if args.command == "health":
        return _cmd_health(args)
    if args.command == "validate-config":
        return _cmd_validate(args)
    if args.command == "bench":
        from agent_council.bench.cli import cmd_bench

        return cmd_bench(args)
    parser.print_help()
    return EXIT_INCOMPLETE


# ---------------------------------------------------------------------------
# Subcommand handlers
# ---------------------------------------------------------------------------

def _cmd_review(args: argparse.Namespace) -> int:
    """Run a single artifact through the Council."""
    artifact_path = Path(args.artifact)
    if not artifact_path.exists():
        print(f"error: artifact not found: {artifact_path}", file=sys.stderr)
        return EXIT_NOT_FOUND

    config_path = Path(args.config).expanduser().resolve()
    try:
        config = load_config(config_path)
    except (FileNotFoundError, ValueError) as e:
        print(f"error: cannot load config: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    errors = validate_config(config)
    if errors:
        for e in errors:
            print(f"config error: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR

    tier = args.tier
    if tier is None:
        tc = TierClassifier(rules=config.get("tier_rules") or {})
        tier, _ = tc.classify(artifact_path)

    review_brief = None
    if args.brief_file:
        try:
            review_brief = Path(args.brief_file).expanduser().read_text(encoding="utf-8")
        except (OSError, UnicodeError) as e:
            print(f"error: cannot read review brief: {e}", file=sys.stderr)
            return EXIT_CONFIG_ERROR
        if not review_brief.strip():
            print("error: review brief must not be empty", file=sys.stderr)
            return EXIT_CONFIG_ERROR
    council = Council(config=config, config_dir=config_path.parent)
    verdict = asyncio.run(council.run(artifact_path, tier=tier, review_brief=review_brief))

    if args.json:
        print(verdict.to_json())
    else:
        _print_human(verdict, tier)
    return verdict.exit_code


def _cmd_revise(args: argparse.Namespace) -> int:
    from agent_council.document_workflow import DocumentHost, DocumentResponseError, document_task
    from agent_council.task import RepairAuthority, Requirement, RunBudget, SuppliedSource

    if not args.dry_run and not args.allow_proposals:
        print("error: revise requires --allow-proposals within the host's actual permission scope; use review for review-only work.", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    target = Path(args.artifact).expanduser().resolve()
    if not target.is_file():
        print(f"error: selected document not found: {target}", file=sys.stderr)
        return EXIT_NOT_FOUND
    try:
        target.read_text(encoding="utf-8")
        config_path = Path(args.config).expanduser().resolve()
        config = load_config(config_path)
        errors = validate_config(config)
        if errors:
            raise ValueError("; ".join(errors))
        if not args.dry_run and config["runtime"]["type"] != "copilot_acp":
            raise ValueError("revise currently requires the Copilot ACP text-only profile; use review or your own TaskWorkflow host for other runtimes")
        brief = Path(args.brief_file).expanduser().read_text(encoding="utf-8")
        requirements = []
        if args.requirements_file:
            raw = json.loads(Path(args.requirements_file).expanduser().read_text(encoding="utf-8"))
            if not isinstance(raw, list) or not raw:
                raise ValueError("requirements-file must contain a nonempty JSON list")
            for item in raw:
                if not isinstance(item, dict) or not {"id", "text", "criterion"} <= set(item):
                    raise ValueError("each requirement needs id, text and criterion")
                if set(item) - {"id", "text", "criterion", "essential", "kind"}:
                    raise ValueError("unsupported requirement fields; origins and authority are not accepted from JSON")
                requirements.append(Requirement(**item, origin="caller:requirements-file"))
        evidence = []
        for index, name in enumerate(args.source_file, 1):
            path = Path(name).expanduser().resolve()
            evidence.append(SuppliedSource(
                f"source-{index}", path.read_text(encoding="utf-8"), "caller:source-file", path.name,
            ))
        task = document_task(brief, requirements=tuple(requirements), evidence=tuple(evidence))
        budget = RunBudget(args.max_repairs + 1, args.max_repairs, args.timeout_seconds)
        record_dir = Path(args.record_dir).expanduser().resolve()
        if record_dir.exists() and not record_dir.is_dir():
            raise ValueError("record-dir must be a directory")
    except (OSError, ValueError) as error:
        print(f"error: cannot prepare document workflow: {error}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    scope = {
        "artifact": str(target), "config": str(config_path), "record_dir": str(record_dir),
        "engine_path": str(Path(__file__).resolve().parent),
        "runtime": config["runtime"]["type"], "model": config["runtime"].get("model"),
        "max_reviews": budget.max_reviews, "max_proposals": budget.max_repairs,
        "max_calls_without_schema_reprompts": 10 * budget.max_reviews + budget.max_repairs,
        "max_council_schema_reprompts": 9 * budget.max_reviews,
        "max_host_schema_reprompts": budget.max_reviews + budget.max_repairs,
        "timeout_seconds": budget.timeout_seconds,
        "original_overwritten": False, "content_checks": "configured-model judgments, not independent verification",
        "external_action_checks": "unassessed except the observed source-preservation guard",
        "requirements": [asdict(r) for r in task.requirements + task.constraints],
        "brief_sha256": hashlib.sha256(brief.encode("utf-8")).hexdigest(),
        "evidence": [
            {"id": source.id, "reference": source.reference,
             "sha256": hashlib.sha256(source.passage.encode("utf-8")).hexdigest()}
            for source in task.evidence
        ],
    }
    if args.dry_run:
        print(json.dumps(scope, indent=2, ensure_ascii=False))
        return EXIT_SHIP
    try:
        council = Council(config=config, config_dir=config_path.parent)
        host = DocumentHost(council, record_dir, target, brief, task)
    except (OSError, ValueError) as error:
        print(f"error: cannot start document workflow: {error}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    authority = RepairAuthority("host:explicit-cli-proposals", target, args.max_repairs)
    try:
        record = asyncio.run(host.run(authority, budget=budget))
    except KeyboardInterrupt:
        print(f"cancelled: inspect retained task records at {host.directory}", file=sys.stderr)
        return EXIT_INCOMPLETE
    except (DocumentResponseError, RuntimeError, OSError) as error:
        print(f"error: document workflow failed: {error}. Inspect retained records at {host.directory}", file=sys.stderr)
        return EXIT_INCOMPLETE
    if args.json:
        print(json.dumps(record, indent=2, ensure_ascii=False))
    else:
        print(f"State: {record['state']}. Complete within recorded checks: {record['complete']}.")
        print(f"Read first: {host.directory / 'report.md'}")
        if record["artifact_versions"]:
            print(f"Latest capture: {record['artifact_versions'][-1]['snapshot']}")
        print("The original is unchanged. Content checks are model judgments; no publication is authorized.")
    if record["complete"]:
        return EXIT_SHIP
    if record["state"] in {"incomplete", "cancelled", "stale", "budget_exhausted"}:
        return EXIT_INCOMPLETE
    reviewed = next((v["review"] for v in reversed(record["artifact_versions"]) if v.get("review")), {})
    return EXIT_HOLD if reviewed.get("verdict") == "HOLD" else EXIT_REVISE


def _cmd_audit(args: argparse.Namespace) -> int:
    """Print verdict distribution from the JSONL log."""
    log_path = Path(args.log)
    if not log_path.exists():
        print(f"no log file at {log_path}", file=sys.stderr)
        return EXIT_NOT_FOUND
    verdicts: Counter[str] = Counter()
    tiers: Counter[int] = Counter()
    n = 0
    with log_path.open("r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except json.JSONDecodeError:
                continue
            verdicts[rec.get("verdict", "UNKNOWN")] += 1
            tiers[int(rec.get("tier", 0))] += 1
            n += 1
    print(f"Council audit: {n} verdicts")
    print("Verdict distribution:")
    for v, c in verdicts.most_common():
        print(f"  {v:11s} {c}")
    print("Tier distribution:")
    for t, c in tiers.most_common():
        print(f"  tier {t}     {c}")
    return EXIT_SHIP


def _cmd_health(args: argparse.Namespace) -> int:
    """Check the configured runtime can be invoked."""
    config_path = Path(args.config).expanduser().resolve()
    try:
        config = load_config(config_path)
    except (FileNotFoundError, ValueError) as e:
        print(f"error: cannot load config: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    from agent_council.runtimes import build_adapter

    try:
        adapter = build_adapter(config.get("runtime") or {})
    except ValueError as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    ok = adapter.health_check()
    print(f"{adapter.adapter_name()}: {'OK' if ok else 'FAIL'}")
    return EXIT_SHIP if ok else EXIT_INCOMPLETE


def _cmd_validate(args: argparse.Namespace) -> int:
    """Validate a council.yaml file's structure."""
    try:
        config = load_config(args.config)
    except (FileNotFoundError, ValueError) as e:
        print(f"error: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    errors = validate_config(config)
    if errors:
        for e in errors:
            print(f"config error: {e}", file=sys.stderr)
        return EXIT_CONFIG_ERROR
    print("config OK")
    return EXIT_SHIP


# ---------------------------------------------------------------------------
# Human-readable verdict printer
# ---------------------------------------------------------------------------

def _print_human(verdict, tier: int) -> None:
    """Pretty-print a verdict for stdout."""
    print(f"Verdict: {verdict.verdict}  (tier {tier})")
    print(f"span_id: {verdict.span_id}")
    print(f"Reviewed version: {verdict.artifact_sha256}")
    print()
    print("Reasoning:")
    print(f"  {verdict.reasoning}")
    if verdict.revision_brief:
        print()
        print("Required changes:")
        for line in verdict.revision_brief.splitlines():
            print(f"  {line}")
    if verdict.optional_suggestions:
        print()
        print("Optional suggestions (not required to ship):")
        for suggestion in verdict.optional_suggestions:
            print(f"  - {suggestion}")
    if verdict.strengths:
        print()
        print("What to preserve:")
        for strength in verdict.strengths:
            print(f"  - {strength}")
    if verdict.dissent_summary:
        print()
        print("Dissent summary:")
        for line in verdict.dissent_summary.splitlines():
            print(f"  {line}")
    print()
    print("Deliberators:")
    for did, r in verdict.deliberators.items():
        if not r.succeeded:
            print(f"  {did:18s}  ERROR: {r.error}")
            continue
        used_r2 = r.raw_r2 is not None
        block = "BLOCK" if (r.r2_would_block if used_r2 else r.r1_would_block) else "ok   "
        irr = " IRREDUCIBLE" if used_r2 and r.r2_irreducible else ""
        print(
            f"  {did:18s}  r1={r.r1_score} r2={r.r2_score}  {block}{irr}"
        )
