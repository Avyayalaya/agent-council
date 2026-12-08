---
name: document-revision
description: Run the installed Council document workflow when a user asks to review and revise a selected text file. Uses the local CLI and the host's existing permissions; retains the original and returns a reviewed proposal.
---

# Review and revise a selected document

Use this only for an actual request to revise a named text artifact. For
review-only work, use the existing Council review entry. This recipe requires
the local Python package containing `agent_council revise`; a connected
review-only MCP server does not establish that this CLI is installed.

1. Resolve the user's selected artifact, intended audience/purpose and existing
   approved runtime configuration. Use only relevant, already-permitted source
   passages. Do not harvest a directory, private corpus or unrelated history.
2. Save the brief in the host's task workspace. Preserve explicit requirements
   and constraints; label interpretations instead of inventing user preferences.
   If useful, save an explicit requirements JSON using the schema documented in
   `docs/document-workflow.md`. Action criteria remain unassessed unless the
   integration has real execution evidence.
3. Use the selected environment's Python, not an ambient same-named executable.
   Run `python -m agent_council revise <artifact> --config <config> --brief-file
   <brief> --record-dir <approved-record-directory> --dry-run`, adding
   `--source-file <path>` for each supplied support file. Confirm the returned
   engine path, runtime, model and scope match the intended installation.
4. Within the user's actual revision/data/spend authority, invoke the same
   command with `--allow-proposals` instead of `--dry-run`. Default to one
   permitted proposal and re-review. Do not silently add another provider,
   install dependencies, change credentials or increase the budget. The flag
   records the caller's choice; it never replaces native tool/path approvals.
5. Read the actual returned task record/report and latest reviewed capture.
   Preserve the original Council verdict and each check's evidence kind.
   Content checks are model judgments; source-byte preservation is observed
   locally. Do not infer completion from a SHIP verdict alone.
   For consequential advice, quote the criticized passage and its counter-context
   before accepting a contradiction. Preserve its scope and distinguish
   author-reported, documented, source-supported and independently-observed
   information. Reviewer assertions are not new evidence. Missing support stays
   unassessed; use the captured material rather than retrieving unrelated
   sources or starting another model review.
6. Present the reviewed proposal and any unresolved criteria or failure. A
   proposal is not an edit to the source file. Do not apply it, publish, update
   memory or rerun a stopped workflow without the appropriate separate request.
   Keep the original and the full trace available.

The normal clean review uses ten model calls including the content check; one
revision/re-review can use 21 before the Council's existing schema reprompts.
The producer and criterion checker each allow one schema-repair prompt, with
both responses retained. Runtime failures and exhausted schema failures stop
without another retry. The full one-revision upper bound is 42 responses if
every allowed schema repair is used, within the total time budget. Do not
repeat-to-green.

If the user requests applying a reviewed proposal later, first check that the
selected source still matches the recorded original-byte hash, use the host's
normal write approval, and preserve newer user edits. This Skill itself grants
no write or publication authority.
