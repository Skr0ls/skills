---
name: docs-writer
description: >-
  Draft or update project guides for a reader or change. Skip audits, plans,
  generated docs, README, ADR, AGENTS.md and glossaries.
---

# Workflow

## Decide whether to write

Start with the request, project rules, relevant change, and existing sources for the target version. A completed PR alone does not call for a documentation update.

Before drafting or editing, identify the reader, their task or decision and where accessible guidance fails them. Would a correction or link suffice? Is new text worth maintaining?

For a refactor, compare what the intended reader does and observes before and after the change. If a user guide still matches, leave it unchanged and report the evidence in chat, even when asked to document the refactor for users. Include a no-change notice only when specifically required. For an explicit maintainer request, explain the internal change where it helps with the maintenance task.

If existing guidance suffices and no specific deliverable is required, stop. Cite the evidence briefly. Leave files unchanged and skip substitute drafts, index entries, and speculative suggestions. Ask only when a missing fact would change the advice or destination.

Skip the following unless specifically required by the user or project rules.

- Walkthroughs of classes, methods or internal calls.
- Copies of generated API or CLI references.
- Retellings of ADRs.
- Temporary plans or rollout checklists in permanent docs.
- Pages or sections added only for coverage or template completeness.

A general docs update grants no exception. Explain only the missing consequence, action or failure case, such as which options are safe to combine when a generated list omits that guidance.

## Write the smallest useful guide

- Check claims against the applicable contract, implementation, configuration, and tests. Distinguish defaults from examples and guarantees from observations. Flag conflicting evidence and continue with independent edits. Never turn a possible bug into a documented rule.
- When reconciling current guidance with an ADR, check which release each describes. Correct the current docs and link from them to the historical decision if useful. Leave the ADR untouched, including its status and links, unless the user specifically requests an amendment or project policy calls for one. Preserve the original decision and rationale.
- Carry any uncertainty from prior analysis that could change a reader's decision into the guide itself. Beside the affected claim, state what the evidence establishes, what remains unknown, and the smallest check that would resolve it. Omit unrelated caveats and temporary investigation notes.
- Follow the project's language, terms, and layout. Patch the canonical section first. Add a link only where a reader needs it. Create a page only for a distinct need with a clear home. For a draft, an unclear destination, or an external publication, return the text in chat.
- Include only what readers need to act or reason correctly. For a procedure, give prerequisites, steps, a recognizable result, and relevant failure or recovery conditions. For a concept, show a concrete example or boundary case. Use a decision table for interacting rules or a small editable diagram when order or state matters.
- Preserve unrelated edits. Keep changes to in-scope documentation. Leave generated files, code, tests, configuration, and contracts untouched. Point to the maintained source when regeneration is needed. Use synthetic examples without secrets or private data.

## Verify the result

Follow the revised guidance from the stated starting point. Check names, links, examples, and expected results against the target version. Use a disposable environment for setup and installation checks. Run authorized service checks with test data. Skip destructive steps and report any unverified results. Review the diff for stale claims, contradictions, and unrelated edits.

# Output

Return the draft or identify the changed sections and what readers can now do. If no edit is needed, explain why with evidence. State what you checked, what remains unverified, and any unresolved conflict.
