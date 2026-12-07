---
title: Auditing Council output
layout: default
nav_order: 8
---

# Audit the review before acting on it

Council's verdict is a review result, not a fact check, an edit instruction or
permission to publish. The operator still decides whether each objection,
proposed repair and claimed strength is supported. This guide is a host-side
reading practice, not another Council round or a guarantee of better judgment.
It needs no private corpus, additional model call or reader-review extension.

## Start with the reviewed version

Read the captured artifact, effective brief and supplied support for the returned
`span_id` and `artifact_sha256`. Use the selected run's archive, or the task
record's named capture and review. A current file with the same name is not
necessarily that version. Council hashes its captured UTF-8 text with normalized
line endings; task records also retain an exact-byte hash.

If the capture or support is unavailable within the host's approved access,
state that limitation. Do not silently audit a changed file, browse for missing
support, search a private corpus or treat a URL as retrieved content.
An audit does not grant new read, write, execution or data-sharing authority.

For review-input preparation, separate input modality from the requested JSON
output schema. Text-only input cannot establish unseen visuals or execution.
Supply directly relevant already-permitted source/test/fixture passages where
claims depend on them, with a bounded inventory of supplied versus linked-only
or unavailable support and its revision/date/check scope. This is not new
retrieval or execution authority. Missing review access limits assessment, not
automatically the accuracy of the original or a requirement to add hedges.

Keep three different decision layers visible:

| Layer | What it establishes |
|---|---|
| Base code policy | Scores, flags and valid R1 quorum evaluated by the configured `VerdictPolicy.apply`, before synthesis merge and final failure enforcement. |
| Model recommendation and explanation | Submitted judgments, including any claim about policy. Prose is not the policy calculation. |
| Original final Council verdict | The code-enforced result, including synthesis/failure handling. An operator audit does not rewrite it. |

New task reports record `base_policy.verdict`, `base_policy.reasoning`,
`model_recommendation` and `model_reasoning` separately from final `verdict`
and `reasoning`. Base SHIP can coexist with stricter model REVISE and final
REVISE. Base HOLD can soften to REVISE under the existing non-irreducible
exception. Base SHIP can still end INCOMPLETE if synthesis or required review
detail fails. Read participation/failure facts too; a base result is not a
completion certificate.

Old saved records and legacy `council_review` responses do not record all these
layers. Say **not recorded** rather than reconstructing them from model prose,
assuming today's thresholds, or treating absence as SHIP.

## Walk through the artifact as its reader

Establish each intended audience, their prior knowledge, the purpose, constraints
and useful next action from supplied context. Label missing context instead of
inventing personal preferences. Then read the actual artifact through these
eight questions; no template requires criticism when the work is sound.

| Lens | What to check in both the artifact and Council's advice |
|---|---|
| Audience and purpose | Can an unfamiliar intended reader understand the situation, terms and relevance? Does the criticism apply to this reader's actual task? |
| Coherence | Is there one governing argument or usable organizing logic? Would the proposed repair strengthen it or introduce a detour? |
| Genuine examples | Does an example show a situation, decision, contribution and result or honest next step? Do not invent outcomes to complete the pattern. |
| Grounding and judgment | Are quotations, scope, dates, authorship, human decisions and uncertainty faithful? Distinguish a proposal, declaration, configured behavior, observation and demonstrated outcome. |
| Necessary versus optional edits | What consequence makes an edit required? Keep optional polish separate, remove duplicate objections and preserve useful reasoning. |
| Supplied voice | Respect the author's actual brief and choices. Absent personal voice material is not evidence that a style violates it. Prefer plain, specific language over generic rewrites. |
| Hierarchy | Can a busy reader find the point before setup/detail? For a visual deliverable, inspect permitted rendered evidence; text alone cannot establish layout. |
| Useful next action | Is the recommendation usable with the supplied environment and prerequisites? Does replacement wording introduce new facts, commitments or permissions? |

Audit **strengths and proposed repairs as well as objections**. A persuasive
replacement can be less accurate than the original. Preserve a strength only
when the captured artifact actually exhibits it; do not turn generic praise
into evidence of testing, adoption or success.

Check replacement facts, versions/pins, commitments and qualifiers against
support before applying them. Revise or withhold an unsupported replacement,
not automatically weaken an accurate original. Dated personal goals remain
background unless their currency and task applicability are established;
old scores do not establish present priorities.

Before accepting a contradiction, quote the criticized passage **and its
counter-context**, including caveats, audience and time scope. A missing item
is a gap, not evidence that the opposite happened. Declarations and comments
are not contradictory execution evidence; equally, they do not prove execution.
Name an actual conflicting observation when one exists. If it is unavailable,
keep the claim uncertain or describe the narrower omission.

An accurate difference or beneficial addition is not automatically a necessary
repair. Establish its impact against the actual purpose, audience and constraints;
do not invent standalone or exhaustive coverage requirements. Match evidence to
the captured version. A consequential unresolved question can remain labelled
**verification-needed**, with the missing check named rather than an invented
failure or replacement fact. Repeated reviewer agreement on the same passage adds
no independent evidence. Preserve substantive counterarguments and explain actual
score/block changes from submitted values and grounds, not assumed convergence.

For example, a launch memo says, "The team proposes a small pilot; no date has
been approved." A reviewer asks to remove a "committed launch date" and proposes
"The approved pilot starts in April." Quoting the full passage makes the
objection unsupported and the replacement worse: neither approval nor April
was supplied. A separate suggestion to name the decision owner may be useful,
but remains optional unless the assignment requires it. This is a fictional
audit illustration, not a Council result or a claim that a pilot ran.

## Handoff: original verdict plus host assessment

Name the audit as **self/assisted, separate reviewer, Council or human**, as
actually performed. Keep normal submitted findings, changes of view and
decision rationales shareable; do not request hidden thinking.

Use this compact structure, expanding only for material issues:

1. **Original Council result:** final verdict, span/hash and any returned failure
   or quorum limitation. Keep model explanation labelled as such; show base
   policy only when recorded.
2. **Host assessment:** mark consequential objections, repairs and strengths
   **supported**, **unsupported** or **uncertain**, with exact passages,
   counter-context, supplied grounds and reader impact. Distinguish observed
   content from predicted reader reaction. Group duplicates without hiding dissent.
3. **Next action:** supported necessary changes, optional ideas and choices to
   preserve, separately. State missing evidence and whether a human decision is
   needed. A supported concern does not automatically validate its suggested fix.

For the fictional memo above: "Original Council verdict: retain the actual
returned value. Host assessment: unsupported date-commitment objection; the
capture explicitly says no date is approved. Reject the proposed April wording.
Optional: identify the decision owner if useful to the intended reader."
No verdict is invented for this illustration.

If Council returned HOLD, surface the blockers and the host's evidence
assessment for the user's decision; do not initiate repairs. If INCOMPLETE,
report the failure without presenting a completed review or approval.
Even SHIP does not establish assignment completion when essential checks are
unmet or unassessed. Do not edit the artifact, rerun Council, retrieve sources,
contact anyone or publish unless separately authorised.

The [task report](task-workflow.html#durable-versions-and-the-public-report)
keeps deterministic facts and model judgments separate; this audit adds a
labelled operator assessment, not an automatic change to that stored record.
The [protocol guide](architecture.html) remains the verdict contract.
