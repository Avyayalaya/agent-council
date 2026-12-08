"""agent_council — four text reviewers with separate synthesis and enforced verdicts.

The Agent Council reviews supplied text through four role-conditioned reviewers.
A separate Adjudicator synthesizes the two-round protocol and code enforces
SHIP, REVISE, HOLD or INCOMPLETE. The optional document host proposes bounded
revisions without overwriting the selected source.

Public API:
    Council        — high-level orchestrator entry point
    Verdict        — structured verdict dataclass returned by Council.run()
    VerdictPolicy  — SHIP/REVISE/HOLD decision logic per council.yaml
    CouncilLog     — append-only JSONL log writer (Rule 35 v2 schema)
    TierClassifier — artifact-path → tier classification
    RuntimeAdapter — abstract base class for runtime adapters
"""

from agent_council.log import CouncilLog
from agent_council.orchestrator import Council
from agent_council.runtimes.base import RuntimeAdapter
from agent_council.tier import TierClassifier
from agent_council.verdict import Verdict, VerdictPolicy

__version__ = "0.1.1"

__all__ = [
    "Council",
    "Verdict",
    "VerdictPolicy",
    "CouncilLog",
    "TierClassifier",
    "RuntimeAdapter",
    "__version__",
]
