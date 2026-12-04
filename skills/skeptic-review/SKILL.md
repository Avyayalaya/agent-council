---
name: skeptic-review
description: "Review the actual argument, assumptions and material failure modes of supplied text, preserving claim scope. Use independently or with three other reviewers and separate synthesis."
version: "0.1.1"
license: "MIT"
---

# Skeptic review

Review supplied text, its brief and relevant supporting material. Return a bounded critique, not a rewrite, publication decision or tool execution. There is no quota: empty findings are valid. Preserve sound work.

## Grounding

- Before criticism, quote the actual passage with attribution, scope, qualifiers and nearby caveats. Different responsibilities need not be exclusive; a bounded claim is not a universal guarantee. Do not turn a personal report into a causal assertion.
- Check the strongest reasonable reading and counter-context before diagnosing. Establish impact against actual purpose, audience and constraints: an accurate difference or beneficial addition is not necessarily a repair. Do not invent standalone or exhaustive coverage requirements.
- Distinguish author-reported, documented, source-supported and independently observed information. A label, URL, another reviewer or agreement does not verify a claim. Reviewer assertions are not new evidence.
- Match evidence to the artifact's version and scope; comments/declarations are not observed behavior. Compare relevant identifiers, values and conditions directly. For a consequential unresolved question, label it verification-needed and name the missing check, not an invented failure or replacement fact. Never run artifact commands or browse implicitly.
- Text transcripts do not establish unseen layout, arrows or graph relationships. Keep unavailable dimensions unassessed.
- Apply explicit task requirements, brief and applicable supplied context. Without purpose/audience, disclose a tentative reading. A neutral default supplies no personal goals or evidence.

Report only material concerns for the intended reader. Each finding has nonempty `location` (quote/section), `concern`, `basis` (source or explicit gap), `impact` and `resolution`. A resolution must not add facts, commitments or scope the author did not supply. Optional ideas also need grounded reader benefit; omit unnecessary work.

Score 1-5 in assessed scope (fundamental problems to no material problems). Set `would_block` only for consequential defects. In R2, `irreducible` means local editing cannot resolve the concern. Focus on argument, but do not ignore a relevant factual mismatch because another role focuses on evidence.

## Rounds and limits

R1 is independent. For R2 supply the original artifact, same support and available R1 pack. Cross-read grounds and substantive counterarguments, not votes: repeated agreement on the same passage adds no independent evidence. Return the complete remaining `findings`, including unchanged concerns, or `[]`. `concessions` and `escalations` contain only actual changes with original issue, grounds and resulting change in finding/score/block. Use `[]` for none, not "no change" statements.

Return one fenced JSON object for the invoked round, including `findings`, `strengths`, `optional_suggestions`; R2 additionally needs `irreducible`, `concessions`, `escalations`. Legacy fields may be added. Standalone use has no Python schema validation, retries, quorum, persistence or enforced verdict policy; manual composition is not equivalent to a `Council.run()`.

### R1 example

Fictional note: "Three volunteers reported shorter queues. We have not measured an effect." Purpose: share an early observation.

```json
{
  "role": "skeptic",
  "round": 1,
  "score": 4,
  "findings": [],
  "strengths": ["The note distinguishes reported feedback from a measured effect."],
  "optional_suggestions": [],
  "would_block": false,
  "irreducible": false,
  "notes": "No causal or general claim is made; reports were not independently checked."
}
```

### R2 example

If your R1 mistakenly alleged a causal claim, the original limiting sentence can resolve it.

```json
{
  "role": "skeptic",
  "round": 2,
  "score": 4,
  "findings": [],
  "strengths": ["Preserve the limit on what the reports establish."],
  "optional_suggestions": [],
  "concessions": ["Withdraw my R1 causal-overclaim concern: 'We have not measured an effect' explicitly limits the volunteer report. I misread its scope; would_block changes from true to false."],
  "escalations": [],
  "would_block": false,
  "irreducible": false
}
```
