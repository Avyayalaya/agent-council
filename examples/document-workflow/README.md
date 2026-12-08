# Council reviews and revises a budget note

This fictional note proposes a five-person, one-month Fieldnote pilot. The
supplied price is $12 per seat; the draft incorrectly gives a $50 subtotal.
The budget is $70. No product purchase or customer result is involved.

The local document host completed **REVISE -> proposal -> SHIP** in one recorded
run. The producer changed only `$50` to `$60`; it did not overwrite the source.
This demonstrates one bounded workflow, not general review accuracy.

## Follow the recorded work

| Step | What happened | Read it |
|---|---|---|
| Inputs | A short note, explicit scope, two content criteria and supplied prices | [Draft](draft.md), [brief](brief.md), [criteria](criteria.json), [notes](source-notes.md) |
| First review | Four independent first readings, full first-round cross-reading and adjudication returned REVISE | [Both rounds and final verdict](recorded/review-v1.json) |
| Criteria check | The checker described the arithmetic error but incorrectly marked the subtotal criterion `met` | [Original checker response](recorded/content-check-v1.json) |
| Proposal | A separate producer corrected the subtotal, preserving the rest | [Producer response](recorded/producer.json), [proposed note](recorded/proposal.md) |
| Re-review | Council returned SHIP on the proposal; the final criterion checks agreed with the supplied fixture | [Both rounds and final verdict](recorded/review-v2.json), [checker response](recorded/content-check-v2.json) |
| Stop | The host recorded completion within these checks. Applying or publishing the note remained a separate choice | [Qualification record and operator audit](recorded/qualification.json) |

Cross-reading changed one review: Strategy initially accepted the wrong
arithmetic, then acknowledged Skeptic and Evidence's correction, lowered its
score from 5 to 2 and added a block. Voice kept its non-blocking assessment
of the writing. The adjudicator's opening claim that all four first-round
reviewers converged is therefore too broad; the recorded role differences
matter more than that summary.

**The first checker status is wrong.** Its explanation says the criterion is
unmet, but its status says `met`. The original response is preserved. Council's
REVISE prevented the initial draft from completing in this run; that does not
guarantee another model error will be caught. A valid JSON response is not proof
of a sound judgment. The operator separately checked the final arithmetic and
the exact one-value change against this closed fixture.

## What was qualified

The December 8, 2026 run used code revision
`a3c5b7f7e82c507780be7b572373830091c7cbd6` in a fresh isolated installation on
Windows/Python 3.13, with Copilot CLI `1.0.119`, the `copilot_acp` text-only
profile and explicit `claude-sonnet-5`. It took 195.86 seconds and 21 model
requests: 18 Council requests plus two criterion checks and one producer call.
All responses in this final run passed their schemas on the first attempt.
The second synthesis used the first review's same-type verdict as prior context.

Two earlier attempts remain in the qualification summary: a different article
returned HOLD and correctly stopped; this narrow note then returned REVISE but
stopped on an extra checker field. The latter prompted stricter output
instructions and one bounded schema-repair opportunity, not relaxed validation
or a verdict-policy change. The semantic status error above persisted.
Detailed earlier attempt records were retained locally. The public export
contains their outcomes, the final run's returned verdicts and normalized
findings from both rounds, and the host-model responses. It is not the complete
request/response transport and excludes machine paths and launcher diagnostics.

No private voice corpus was supplied, no existing host registration was changed,
and no source was applied or published. This is operational evidence for one
supervised path, not customer validation, independent factual verification or a
comparison against a single reviewer.

## Try it with an authorized runtime

Follow the [document workflow guide](../../docs/document-workflow.md) to select
your interpreter, configuration and permissions. From the repository root,
inspect the scope before authorizing any model calls:

```powershell
python -m agent_council revise .\examples\document-workflow\draft.md --config .\council.yaml --brief-file .\examples\document-workflow\brief.md --requirements-file .\examples\document-workflow\criteria.json --source-file .\examples\document-workflow\source-notes.md --record-dir .\local-task-records --dry-run
```

`council.yaml` is your own configured Copilot ACP profile, not a file this example
creates. Replace `--dry-run` with `--allow-proposals` only when the model use and
bounded proposal generation are authorized. A new run can reach a different
verdict; these records are not a promised output.
