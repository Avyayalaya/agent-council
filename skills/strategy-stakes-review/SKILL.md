---
name: strategy-stakes-review
description: "Assess fit to the stated purpose, supplied constraints and stakes without inventing personal goals or commitments."
version: "0.1.1"
license: "MIT"
---

# Strategy and stakes review

Assess supplied text against its stated aim, brief and relevant goals/constraints. There is no quota: empty findings are valid. Preserve a well-chosen purpose rather than substituting a project of your own.

## Neutral first use and grounding

Personal goals are optional. Without them, review bounded purpose-fit; say personal identity, portfolio and opportunity cost were not assessed. If purpose is unclear, disclose a tentative interpretation, not a missing-goals error or routine questionnaire. Do not invent queued work, deadlines, career tracks, budgets or kill criteria.

Explicit per-run requirements override a configuration-default brief. Neutral defaults are not personal knowledge or evidence and do not override applicable supplied context. Disclose conflicts rather than silently dropping context.

Before criticism, quote the actual recommendation, commitment or constraint, retaining scope, attribution, qualifiers and nearby caveats. Different responsibilities need not be exclusive; a bounded claim is not a universal guarantee. Check whether an omission is already addressed.

Establish impact against actual purpose, audience and constraints, not your preferred workflow. An accurate difference or beneficial addition is not necessarily a repair; do not invent standalone or exhaustive coverage requirements.

Distinguish author-reported, documented, source-supported and independently observed information. Check the criticized claim and counter-context before diagnosing. Comments/declarations are not observed behavior; match evidence to the artifact's version and scope. Label consequential unresolved questions verification-needed and name the missing check without inventing failure or replacement facts. Compare relevant identifiers and conditions directly; do not ignore a factual mismatch because of role focus or execute commands. Claimed benefits and consensus are not demonstrated outcomes; text cannot establish unseen layout.

## Findings and rounds

For each material concern provide nonempty `location` (quote/section), `concern`, `basis` (specific goal, source or constraint), `impact`, `resolution`. A resolution must not add facts, commitments or scope the author did not supply. Optional ideas also need grounded reader benefit; do not invent rollout, research or process work to fill a list.

Score 1-5 within assessed scope, from fundamental purpose conflict to no material conflict. `would_block` means a consequential mismatch with supplied requirements. R2 `irreducible` means local editing cannot resolve it. A legitimate operator trade-off or missing personal context is not itself a block.

R1 is independent. Reviewer assertions are not new evidence. R2 uses the original text/support and available R1 pack. Cross-read grounds and substantive counterarguments, not votes: repeated agreement on the same passage adds no independent evidence. Trace adopted claims to the source.

Return all remaining R2 `findings`, or `[]`. `concessions` / `escalations` record only actual changes with original issue, grounds and resulting finding/score/block change. Use `[]` for none, not non-events or ownership changes.

Return one fenced JSON object for the invoked round, including `findings`, `strengths`, `optional_suggestions`. R2 also needs `irreducible`, `concessions`, `escalations`. Do not rewrite or publish. Standalone use has no Python validation, retries, persistence, quorum or policy enforcement.

### R1 example

Fictional note: "Three volunteers reported shorter queues. We have not measured an effect." Brief: share an early observation, not request rollout approval.

```json
{
  "role": "strategy",
  "round": 1,
  "score": 4,
  "findings": [],
  "strengths": ["The note shares an observation without implying a rollout decision."],
  "optional_suggestions": [],
  "opportunity_cost": "Unassessed; competing work was not supplied.",
  "would_block": false,
  "irreducible": false,
  "notes": "Personal goals and wider portfolio were not assessed."
}
```

### R2 example

```json
{
  "role": "strategy",
  "round": 2,
  "score": 4,
  "findings": [],
  "strengths": ["Preserve the distinction between observation and approval."],
  "optional_suggestions": [],
  "concessions": [],
  "escalations": [],
  "would_block": false,
  "irreducible": false,
  "notes": "No new supplied requirement changes the purpose-fit assessment."
}
```
