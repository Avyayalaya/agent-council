---
title: Product scope
layout: default
nav_order: 6
---
# Product scope

<!-- impeccable:product-schema 1 -->

**Agent Council** is the full public name; **Council** is the short form.
The headline is **Keep your AI on track.**
The website's visual identity is a working candidate for review, not final
user-approved branding.

## Platform

web

The public presentation uses the existing Jekyll site. Council's current review
engine is accessed through Python, CLI and MCP integrations; ordinary Markdown
output uses the host's fonts. This site is not a hosted review service.

## Users

People reviewing authored, AI-generated or co-created text before a consequential
decision or handoff. New visitors need to understand the review's boundaries
before choosing a setup. Integrators need the actual protocol, schemas and
failure behavior, not a promise of autonomous completion.

## Product Purpose

Help the caller identify material problems in text without discarding useful
work. Review against supplied purpose, constraints and evidence; expose reasons,
required changes, preserved strengths, optional suggestions and unresolved
limitations where returned.

## Current capability

Four role-conditioned reviewers start independently, cross-read the available
first-round findings once, and pass their outputs to a separate Adjudicator.
Code enforces `SHIP`, `REVISE`, `HOLD` or `INCOMPLETE`.

The default needs three valid first-round reviews, not every reviewer completing
both rounds. Valid second-round findings take precedence; failed second rounds
can fall back to valid first rounds. An optional caller-supplied brief reaches
each round. Review snapshots, hashes and transcripts support inspecting what was
reviewed, not automatic certification of the current file.

The opt-in Python `TaskWorkflow` adds durable requirements, captured versions
and host checks, with at most two explicitly host-authorised producer
repair/review cycles. It preserves proposals, never applies edits or publishes,
and cannot complete unmet or unassessed essential requirements merely on SHIP.
MCP `council_task_review` performs one review only, with unassessed completion
checks and no producer authority. The local `revise` command supplies a
document host using the selected runtime for content judgments and bounded
proposals. It preserves the original and labels model judgments explicitly;
host/runtime qualification remains a separate evidence requirement. See
[the document workflow](docs/document-workflow.html) and
[task records and bounded handoffs](docs/task-workflow.html).

See [Architecture](docs/architecture.html) for the exact policy and failure
rules, [MCP](docs/mcp.html) for that integration, and the
[repository instructions](https://github.com/Avyayalaya/agent-council#readme) for
setup. This presentation change does not add or qualify a runtime.

## Recorded article experience, not a connected client

Carry an assignment through a bounded sequence: retain intent and constraints,
review the result, route authorised repairs to the producing agent, check the
revision, and report completion and exceptions with evidence.

The [interactive article loop](walkthrough/) presents one stage and
passage-linked comment at a time. The [complete text trail](walkthrough/trail/)
makes the current review mechanism inspectable: fictional article and supplied notes, a genuine recorded Council
run, every reviewer response, full cross-read packet, synthesis retry and final
policy result. An author revision is explicitly not re-reviewed. The voice
section distinguishes the fictional profile actually used from a possible
later user-approved preference. Council reads supplied context files; it does
not populate a profile or learn preferences automatically.

Stage controls explore retained evidence. The optional voice proposal can be
edited and previewed in transient page state, not saved. These controls do not
run Council, edit files, select user work, upload content, compare models or
grant permission. The dashed return path identifies a further review not
performed in this recording.
The host-owned task kernel above supplies bounded accounting/handoffs, not this
connected browser experience or an autonomous assignment controller.

## Capabilities and constraints

- Findings are model assessments, not independently established facts.
- Council reviews supplied support; it does not browse to retrieve or verify
  sources. A URL alone does not establish that its contents were read.
- A `SHIP` verdict is not permission to publish or execute.
- Provider authentication, data-sharing scope and execution authority remain
  the caller's responsibility. Local orchestration does not imply local inference.
- Mock and scripted tests exercise protocol behavior. Published comparative
  quality improvement is not demonstrated in this repository.
- Removing the review gate need not change a producing agent's prompt.
- The [historical review-loop diagram](docs/assets/ai-review-loop-v1.0.png) remains
  a personal workflow illustration, not the executable product contract.

## Operating context and presentation boundaries

The homepage explains the current capability first, offers the recorded article
walkthrough, and links to the existing installation routes. Technical pages keep
their established URLs, Just the Docs navigation and typography.

The supplied cool-paper, ink and yellow design candidate is adapted, not newly
approved. No private evaluation artifacts or inspiration images are public
content. No customer endorsements, quality statistics or privacy guarantees are
asserted. A bundled social preview is an asset, not a repository-settings change.

## Accessibility and inclusion

The custom pages use visible keyboard focus, text with status symbols,
reduced-motion handling and responsive reading. Interactive stage selection
requires JavaScript; the linked complete article and review trail remain
readable without it. These are implementation choices, not a claim of
certified WCAG conformance. See [Design and assets](DESIGN.html) for scope.
