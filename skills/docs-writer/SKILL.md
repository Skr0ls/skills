---
name: docs-writer
description: >-
  Write or update project guides for a specific reader or bring documentation
  in sync with a change. Use for "update the docs for this PR", "document
  how to recover a failed import", or "draft an integration guide". Skip
  implementation alone, audits, delivery checks, planning future behavior,
  defining domain terminology, and requests specifically for a README,
  ADR, AGENTS.md, or generated API reference.
---

# Workflow

## Decide whether to write

Start with the request, project rules, relevant change, and existing sources for the target version. A completed PR alone does not call for a documentation update.

Answer these questions before drafting or editing.

1. Who will use this?
2. What task or decision will it help them complete?
3. Where would they get stuck or be misled using the sources they can access?
4. Is the benefit worth keeping this text current? Would a correction or a link solve the problem?

For a refactor, compare what the intended reader does and observes before and after the change. If a user guide still matches, leave it unchanged and report the evidence in chat, even when asked to document the refactor for users. Include a no-change notice only when specifically required. For an explicit maintainer request, explain the internal change where it helps with the maintenance task.

If existing guidance suffices and no specific deliverable is required, stop. Cite the evidence briefly. Leave files unchanged and skip substitute drafts, index entries, and speculative suggestions. Ask only when a missing fact would change the advice or destination.

Avoid these additions unless the user or a project rule specifically requires them.

- Narrating classes, methods, or internal call sequences.
- Copying generated API or CLI reference material into a guide.
- Retelling an ADR's decision and rationale on another page.
- Turning temporary implementation plans or rollout checklists into permanent documentation.
- Adding pages or sections to fill out a template or give every module coverage.

A general request to update or complete the docs grants no such exception. If a reader still needs help, explain only the missing consequence, action, or failure case. For example, a generated option list may omit which options are safe to combine.

## Write the smallest useful guide

- Check claims against the applicable contract, implementation, configuration, and tests. Distinguish defaults from examples and guarantees from observations. Flag conflicting evidence and continue with independent edits. Never turn a possible bug into a documented rule.
- When reconciling current guidance with an ADR, check which release each describes. Correct the current docs and link from them to the historical decision if useful. Leave the ADR untouched, including its status and links, unless the user specifically requests an amendment or project policy calls for one. Preserve the original decision and rationale.
- Carry any uncertainty from prior analysis that could change a reader's decision into the guide itself. Beside the affected claim, state what the evidence establishes, what remains unknown, and the smallest check that would resolve it. Omit unrelated caveats and temporary investigation notes.
- Follow the project's language, terms, and layout. Patch the canonical section first. Add a link only where a reader needs it. Create a page only for a distinct need with a clear home. For a draft, an unclear destination, or an external publication, return the text in chat.
- Include only what readers need to act or reason correctly. For a procedure, give prerequisites, steps, a recognizable result, and relevant failure or recovery conditions. For a concept, show a concrete example or boundary case. Use a decision table for interacting rules or a small editable diagram when order or state matters.
- Preserve unrelated edits. Keep changes to in-scope documentation. Leave generated files, code, tests, configuration, and contracts untouched. Point to the maintained source when regeneration is needed. Use synthetic examples without secrets or private data.

## Verify the result

Follow the revised guidance from the stated starting point. Check names, links, examples, and expected results against the target version. Run safe local examples or documentation checks when available. Skip destructive actions, installs, and live services. Review the diff for stale claims, contradictions, and unrelated edits.

# Output

Return the draft or identify the changed sections and what readers can now do. If no edit is needed, explain why with evidence. State what you checked, what remains unverified, and any unresolved conflict.
