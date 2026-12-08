# The article and complete review record

Start with **[the interactive loop](https://avyayalaya.github.io/agent-council/walkthrough/)**.
It shows one stage and a passage-linked comment at a time. The optional voice
preview edits page state only; nothing is saved. Use the
[complete text trail](https://avyayalaya.github.io/agent-council/walkthrough/trail/)
for every response, or when JavaScript is unavailable.
It needs only a browser, no account or model. For a file-first reading, open
[article-v1.md](article-v1.md), [source-notes.md](source-notes.md), then the
reviewer records below.

The article, pilot data and voice profile are fictional, newly authored case
material. The reviews are actual outputs from one run on December 8, 2026:
`copilot_acp`, Copilot CLI `1.0.119`, explicit model `claude-sonnet-5`, public
engine commit `3f19162ec8f79f4eedc651e80d640316e18d8039`. No private writing,
personal voice corpus or prior verdict history was supplied.

## Read the trail

| Material | What it is |
|---|---|
| [Original article](article-v1.md) | The complete, unchanged draft seen by every call |
| [Brief](brief.md), [pilot notes](source-notes.md) | Purpose, audience and the full supplied evidence; combined in the [effective brief](recorded/effective-brief.md) |
| [Voice v1](voice-v1.md) | Fictional sample and explicit preferences supplied to Voice only |
| [Skeptic R1](recorded/r1-skeptic.json), [Voice R1](recorded/r1-voice_identity.json), [Evidence R1](recorded/r1-evidence.json), [Strategy R1](recorded/r1-strategy.json) | Independent first responses |
| [Shared R1 packet](recorded/shared-r1-packet.md) | Exact complete packet provided to all four second-round calls |
| [Skeptic R2](recorded/r2-skeptic.json), [Voice R2](recorded/r2-voice_identity.json), [Evidence R2](recorded/r2-evidence.json), [Strategy R2](recorded/r2-strategy.json) | Reconsideration of the same draft after cross-reading |
| [Adjudicator input](recorded/adjudicator-input.md) | Both review rounds, as supplied to synthesis |
| [Initial synthesis](recorded/adjudicator-initial-invalid.json), [retry](recorded/adjudicator-retry.json) | First response failed because `revision_brief` was a list. The one permitted schema retry succeeded |
| [Final verdict](recorded/verdict.json), [run provenance](recorded/run.json) | Enforced REVISE; all eight reviewer responses valid; synthesis valid after retry; input/response hashes |
| [Author revision](article-v2.md) | Proposed edited text written after inspecting the review, **not re-reviewed** |
| [Voice v2 proposal](voice-v2-proposal.md) | An illustrated later approval choice, not an automatically learned preference |

The model's JSON bodies are preserved without edited fields. Markdown fences
and launcher tool-disabled notices were omitted from exported responses; local
paths, credentials and provider session metadata are not published. The input
packets are retained as text. The capture checked that every R2 received the
same full R1 packet and that all calls received the same article. Hashes refer
to normalized UTF-8 text unless identified otherwise.

## What happened

All four reviewers scored v1 at 2 and would block it in both rounds. Skeptic
explicitly took up Evidence's median/average distinction. Evidence added
Skeptic's customer-outcome concern as a standalone finding. Voice's R1
first-person concern disappeared from its R2 finding list without a recorded
concession; the record is not repaired to hide that gap.

The base policy indicated HOLD at four blocks. The adjudicator recommended
REVISE, and no participating R2 reviewer raised an irreducible flag. The
configured exception therefore permitted final REVISE. This exception is part
of the existing engine, not a special rule for this example.

The operator should still check the advice. The synthesis overstates uniform,
independent agreement across the rounds. Missing rollout approval is also not
by itself a prohibition on proposing one: the article's material problem is
the recommendation's poor support and fit to the bounded next decision.

The edited v2 narrows the conclusion and preserves the useful explanation of
human judgment. It has no new Council clearance. Voice v1 remains unchanged.
No article was published and no profile was automatically updated by this run.

## Run a new review, deliberately

Reading these files is free of model calls. Reproducing the run requires Python,
the installed package, a permitted configured runtime and provider access;
it consumes that provider's usage and may produce a different result.

From the repository root, after the [normal installation](../../README.md#install):

```bash
python -m agent_council review examples/article-review/article-v1.md --tier=1 --config=examples/article-review/council.example.yaml --brief-file=examples/article-review/recorded/effective-brief.md --json
```

The example configuration selects Copilot ACP with the version-qualified CLI
`1.0.119` on `PATH`, explicit `claude-sonnet-5` and already inherited
authentication. Read [the runtime requirements](../../docs/copilot-acp.md)
first; do not copy credentials into the config. Select another permitted
runtime explicitly if needed rather than silently changing providers.

This command reviews the article again and writes a new verdict, log and
archive under the normal gitignored locations. Existing history may be used;
the retained recording began with an empty task-local log. Preserve your own
configuration and history. A `REVISE` result exits with code 1; that is a review
decision, not a setup failure.

To rebuild the website's data from these retained records **without inference**:

```bash
python scripts/build_article_demo.py
python scripts/build_article_demo.py --check
```

This is one deliberately flawed article, not a benchmark or a controlled study
of reviewer quality, cross-reading benefit or personalization. The website
renders saved records; it does not connect to a live Council or edit user files.
