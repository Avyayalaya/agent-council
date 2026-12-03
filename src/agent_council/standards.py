"""Original review criteria, never factual support for an artifact."""

from dataclasses import dataclass


@dataclass(frozen=True)
class StandardPack:
    id: str
    version: str
    intended_use: str
    criteria: tuple[str, ...]
    example: str
    limitations: str
    provenance: str = "Agent Council contributors; original synthesis; 2026-12-03; repository MIT licence"


RESEARCH_SYNTHESIS = StandardPack(
    "research-synthesis", "1", "Synthesize supplied research.",
    ("Match claims to supplied passages.", "Disclose uncertainty and source coverage."),
    "A source gives no price: report unknown, not an estimate.",
    "No retrieval or independent source verification; citations alone are not evidence.",
)
DECISION_BRIEF = StandardPack(
    "decision-brief", "1", "Compare alternatives for a supplied decision.",
    ("Cover supplied alternatives and trade-offs.", "Respect supplied constraints and recommendation scope."),
    "Recommend an affordable known-price option while retaining the unknown-price alternative.",
    "Does not invent objectives, budgets, missing prices or commitments.",
)
EXECUTION_PLAN = StandardPack(
    "execution-plan", "1", "Account for requirements and execution boundaries.",
    ("Identify dependencies and completion criteria.", "Distinguish plans from observed actions."),
    "A no-contact statement in a document is not a trace proving no contact occurred.",
    "Cannot certify external actions without host traces or an enforced boundary.",
)
