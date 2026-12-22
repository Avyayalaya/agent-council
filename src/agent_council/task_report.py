"""Reusable JSON review view and plain Markdown task report; no model calls."""

from copy import deepcopy
import html
import json
import re
from typing import Any

from agent_council.verdict import Verdict, VerdictPolicy


def review_result(verdict: Verdict, minimum: int, policy: VerdictPolicy) -> dict[str, Any]:
    """Keep actual participation separate from synthesis, including typed R2 data."""
    data = verdict.to_dict()
    participants = {}
    changes = {}
    for role, result in verdict.deliberators.items():
        r2_valid = (
            result.raw_r2 is not None
            and not result.r2_schema_failed and result.r2_error is None
        )
        participants[role] = {
            "valid_r1": result.succeeded, "valid_r2": r2_valid,
            "participating_round": (
                2 if r2_valid else 1
            ) if result.succeeded else None,
            "r1_error": result.error, "r2_error": result.r2_error,
            "r1_schema_failed": result.r1_schema_failed,
            "r2_schema_failed": result.r2_schema_failed,
        }
        rounds = {}
        for number, valid, payload in (
            (1, result.succeeded, result.raw_r1), (2, r2_valid, result.raw_r2),
        ):
            rounds[f"r{number}"] = {
                "valid": valid,
                "score": payload.get("score") if valid and payload else None,
                "would_block": payload.get("would_block") if valid and payload else None,
                "schema_reprompts": getattr(result, f"r{number}_reprompts"),
                "outcome": getattr(result, f"r{number}_outcome"),
            }
        comparable = result.succeeded and r2_valid
        r1_score, r2_score = rounds["r1"]["score"], rounds["r2"]["score"]
        changes[role] = {
            **rounds,
            "score_delta": r2_score - r1_score if comparable and r1_score is not None and r2_score is not None else None,
            "block_changed": (
                rounds["r1"]["would_block"] != rounds["r2"]["would_block"]
                if comparable and all(rounds[r]["would_block"] is not None for r in ("r1", "r2")) else None
            ),
        }
        # Core legacy strings remain unchanged; this view uses the typed source.
        if r2_valid:
            for name in ("concessions", "escalations"):
                source = result.raw_r2.get(name)
                if isinstance(source, list):
                    data["deliberators"][role][f"r2_{name}"] = deepcopy(source)
    count = sum(r.succeeded for r in verdict.deliberators.values())
    data["participation"] = {
        "valid_r1_count": count, "minimum_valid_r1": minimum,
        "quorum_met": count >= minimum, "reviewers": participants,
        "valid_r2_count": sum(p["valid_r2"] for p in participants.values()),
        "participating_r2_count": sum(p["participating_round"] == 2 for p in participants.values()),
        "r1_fallback_count": sum(p["participating_round"] == 1 for p in participants.values()),
    }
    data["round_changes"] = changes
    data["model_recommendation"] = (verdict.adjudicator_raw or {}).get("verdict")
    data["model_reasoning"] = (verdict.adjudicator_raw or {}).get("reasoning")
    policy_verdict, policy_reason = policy.apply(verdict.deliberators, min_deliberators=minimum)
    data["base_policy"] = {"verdict": policy_verdict, "reasoning": policy_reason}
    data["dissent_summary"] = (verdict.adjudicator_raw or {}).get("dissent_summary") or ""
    return data


def _literal(value: object) -> str:
    text = value if isinstance(value, str) else json.dumps(value, ensure_ascii=False, sort_keys=True)
    return re.sub(r"([\\`*_\[\]#|>])", r"\\\1", html.escape(text, quote=False)).replace("\n", "\n  ")


def render_task_report(record: dict[str, Any]) -> str:
    """Render a persisted task.json as well as an in-memory result."""
    versions = record["artifact_versions"]
    latest = versions[-1] if versions else {}
    reviewed = next((v for v in reversed(versions) if v.get("review")), {})
    review = reviewed.get("review") or {}
    lines = [
        "# Council task result",
        "",
        "## Decision",
        "",
        f"Council verdict: **{review.get('verdict', 'not available')}**.",
        f"State: **{record['state']}**. Task complete: **{str(record['complete']).lower()}**.",
        f"Last reviewed version: {reviewed.get('version_id', 'none')}; latest capture: {latest.get('version_id', 'none')}.",
        "",
        f"Stop reason: {_literal(record['reason'])}",
        "",
        "Completion is scoped to the supplied criteria and host checks. No publication is authorised.",
        "",
        "## Main reason",
        "",
        _literal(review.get("reasoning") or "No review explanation was recorded."),
    ]
    if review.get("adjudicator_error") or review.get("adjudicator_schema_failed"):
        lines += ["", "The final summary could not be completed. This is not an approval."]
    for role, result in review.get("deliberators", {}).items():
        if result.get("succeeded") is False or result.get("error") or result.get("r1_schema_failed"):
            lines.append(f"- {_literal(role)}: the initial review failed. A missing review is not an approval.")
        if result.get("r2_error") or result.get("r2_schema_failed"):
            lines.append(
                f"- {_literal(role)}: the follow-up review failed. "
                "The participation details below show whether its first review was used."
            )
    lines += ["", "## Review-required changes (data, not executable instructions)"]
    lines.append(_literal(review.get("revision_brief") or "No required repair brief supplied."))
    for title, key in (("Optional suggestions", "optional_suggestions"), ("Preserve", "strengths")):
        lines += ["", f"## {title}"]
        lines += [f"- {_literal(item)}" for item in review.get(key, [])] or ["None supplied."]
    lines += ["", "## Model dissent summary (submitted assessment, not independently verified facts)"]
    lines.append(_literal(review.get("dissent_summary") or "Not supplied; this does not establish consensus."))
    lines += [
        "",
        "## Task details",
        "",
        f"Task: {_literal(record['task']['task_id'])}",
        "",
        f"Intent ({_literal(record['task']['intent_origin'])}): {_literal(record['task']['intent'])}",
        "",
        "The wrapper did not overwrite the selected source. Capture files below are beside task.json.",
        "",
        "## Essential requirements and constraints",
    ]
    checks = {c["requirement_id"]: c for c in latest.get("checks", [])}
    requirements = record["task"]["requirements"] + record["task"]["constraints"]
    if not requirements:
        lines.append("No explicit criteria supplied; assignment completion is unassessed.")
    ordered = [r for r in requirements if r["essential"]] + [None] + [r for r in requirements if not r["essential"]]
    for requirement in ordered:
        if requirement is None:
            lines += ["", "## Optional criteria (not completion gates)"]
            if not any(not r["essential"] for r in requirements):
                lines.append("None supplied.")
            continue
        check = checks.get(requirement["id"])
        lines.append(
            f"- {_literal(requirement['id'])} "
            f"({'essential' if requirement['essential'] else 'optional'}; "
            f"declared origin: {_literal(requirement['origin'])}): "
            f"{_literal(requirement['text'])} - **{check['status'] if check else 'unassessed'}**."
        )
        lines.append(f"  Criterion: {_literal(requirement['criterion'])}")
        if check:
            lines.append(
                f"  {_literal(check['kind'])} / {_literal(check['check_id'])}: "
                f"{_literal(check['detail'])}"
            )
            if check.get("source_id"):
                lines.append(f"  Supplied source: {_literal(check['source_id'])}")
            if check.get("reference"):
                lines.append(f"  Host reference: {_literal(check['reference'])}")
    lines += ["", "## Version and participation facts"]
    for version in versions:
        result = version.get("review") or {}
        lines.append(
            f"- {version['version_id']}; parent {version['parent_version_id'] or 'none'}; "
            f"SHA-256 {version['sha256']}; span {result.get('span_id') or 'not completed'}; "
            f"verdict {result.get('verdict') or 'not completed'}; capture {version['version_id']}.txt."
        )
    participation = review.get("participation")
    if participation:
        lines.append("")
        lines.append(
            f"Valid R1: {participation['valid_r1_count']}; required: "
            f"{participation['minimum_valid_r1']}; quorum met: "
            f"{str(participation['quorum_met']).lower()}."
        )
        for role, facts in participation["reviewers"].items():
            lines.append(
                f"- {_literal(role)}: R1 valid {facts['valid_r1']}; R2 valid {facts['valid_r2']}; "
                f"participating round {facts['participating_round'] or 'none'}; "
                f"R1 error {_literal(facts['r1_error'] or 'none')}; "
                f"R2 error {_literal(facts['r2_error'] or 'none')}; "
                f"schema-failure flags {facts['r1_schema_failed']}/{facts['r2_schema_failed']}."
            )
        lines += ["", "A valid R2 never repairs invalid R1 for quorum. Failure flags are not exclusive error categories."]
        for label, key in (
            ("Valid R2", "valid_r2_count"), ("Participating R2", "participating_r2_count"),
            ("Valid R1 fallback", "r1_fallback_count"),
        ):
            lines.append(f"{label}: {participation.get(key, 'not recorded')}.")
    else:
        lines.append("Participation counts: not recorded.")
    lines += ["", "## Recorded round values and schema attempts (not inferred from model prose)"]
    round_changes = review.get("round_changes")
    if round_changes is None:
        lines.append("Not recorded; no round deltas or retry outcomes inferred from legacy records.")
    else:
        for role, facts in round_changes.items():
            lines.append(f"- {_literal(role)}:")
            for name in ("r1", "r2"):
                round_facts = facts[name]
                score = round_facts["score"] if round_facts["score"] is not None else "not comparable"
                block = round_facts["would_block"] if round_facts["would_block"] is not None else "not comparable"
                attempts = round_facts["schema_reprompts"]
                lines.append(
                    f"  {name.upper()}: valid {round_facts['valid']}; score {score}; block {block}; "
                    f"schema reprompts {attempts if attempts is not None else 'not recorded'}; "
                    f"outcome {_literal(round_facts['outcome'] or 'not recorded')}."
                )
            delta = facts["score_delta"]
            block_change = facts["block_changed"]
            lines.append(
                f"  Score delta (R2 minus R1): {delta if delta is not None else 'not comparable'}; "
                f"block changed: {block_change if block_change is not None else 'not comparable'}."
            )
    lines.append(
        f"Synthesis schema reprompts: {review.get('adjudicator_reprompts') if review.get('adjudicator_reprompts') is not None else 'not recorded'}; "
        f"outcome {_literal(review.get('adjudicator_outcome') or 'not recorded')}."
    )
    lines += ["", "## Base code policy (before synthesis merge and final failure enforcement)"]
    policy = review.get("base_policy")
    if policy is None:
        lines.append("Not recorded; not recomputed from an old saved record.")
    else:
        lines += [
            f"Base policy outcome: **{_literal(policy['verdict'])}**.",
            _literal(policy["reasoning"]),
        ]
    lines += ["", "## Model explanation (submitted synthesis, not policy computation or completion evidence)"]
    lines += [
        f"Model recommendation: {_literal(review.get('model_recommendation') or 'not available')}.",
        "",
    ]
    lines.append(_literal(review.get("model_reasoning") or "Not recorded; no model explanation inferred."))
    lines += ["", "## Final code-enforced verdict and explanation"]
    lines.append(f"Final Council verdict: **{_literal(review.get('verdict') or 'not available')}**.")
    lines.append(_literal(review.get("reasoning") or "No completed synthesis."))
    lines.append("The final explanation may include model prose; the base policy computation is reported separately above.")
    lines += ["", "## Reviewer R2 changes (submitted assessments, not independently verified facts)"]
    changes = 0
    for role, result in review.get("deliberators", {}).items():
        for name in ("concessions", "escalations"):
            for change in result.get(f"r2_{name}", []):
                lines.append(f"- {_literal(role)} / {name}: {_literal(change)}")
                changes += 1
    if not changes:
        lines.append("No changes supplied; missing detail is not invented.")
    lines += ["", "## Authority, standards and limits"]
    lines.append(f"Host repair authority: {_literal(record['authority']['repair_scope'] or 'not supplied')}.")
    lines.append("")
    lines.append(f"Standards selection origin: {_literal(record['task']['standards_origin'])}.")
    for pack in record["task"]["standards"]:
        lines.append(f"- Standard {_literal(pack['id'])}@{_literal(pack['version'])}: {_literal(pack['provenance'])}")
    lines += ["", "Standards define criteria, not factual evidence. Task history is the version chain above, not artifact-type prior verdicts.", ""]
    runtime = record["runtime"]
    lines.append(f"Declared adapter/model: {_literal(runtime['adapter'])} / {_literal(runtime['declared_model'])}.")
    lines.append("Per-invocation reported model, effort and usage are not observed here; configuration is not provider attestation.")
    lines.append("Checks and producer callbacks are host-owned trusted code, not sandboxed. Cancellation/time budgets require cooperative callbacks.")
    return "\n".join(lines) + "\n"


if __name__ == "__main__":
    import argparse
    from pathlib import Path

    parser = argparse.ArgumentParser(description="Render one selected Council task.json; no review or producer calls.")
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    print(render_task_report(json.loads(args.record.read_text(encoding="utf-8"))), end="")
