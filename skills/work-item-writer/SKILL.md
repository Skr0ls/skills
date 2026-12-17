---
name: work-item-writer
description: >-
  Draft, create, or update one issue, ticket, or backlog item where the
  project tracks work. Use for "turn these notes into an issue", "file a
  bug for this project", or "update the acceptance criteria in this ticket".
  Skip requests to split work into PRs, explore behavior through examples
  alone, or implement a ticket.
---

# Workflow

## Find the destination

1. Distinguish drafting, creating, and editing from the user's request. For a preview or unclear write intent, draft in chat. A draft needs no tracker selection unless its content depends on a specific item.
2. Start with any explicit link, key, project, or path. Otherwise check the project's instructions, contribution guide, templates, and recent work item references. The project may use an external tracker or a local backlog. A Git remote or installed connector alone does not identify the destination.
3. Use available read-only lookup in the relevant project. For creation, check for the same outcome before filing a duplicate. For edits, locate and read the current item, including its project and ID. Never substitute a new item for a missing edit target.
4. If the destination, exact item, or choice between creating and updating is still ambiguous, ask one focused question before writing. Offer the plausible matches or ask for a project, link, key, or path. Use what is already known.

## Recover the agreement

- Read the request, accepted decisions, and any existing ticket. Follow the relevant template, language, and terminology. Keep required fields and omit empty optional sections.
- Distinguish observed behavior, intended behavior, and unconfirmed ideas. Apply explicit corrections only to the affected clauses. If the goal itself is unclear, ask one focused question before drafting.
- Reuse existing identifiers and references. Inspect relevant project evidence when a factual claim depends on it. Do not invent reproduction steps, root causes, metrics, priorities, owners, or deadlines.

## Write the item

1. Name the outcome in a short title. Give enough context for someone outside the discussion to understand who is affected, what happens today, and what should change.
2. For a defect, include known reproduction conditions and separate actual from expected results. For a feature, describe the capability and its limits. State agreed constraints and exclusions only where they prevent a plausible misunderstanding.
3. Give each distinct requirement an observable acceptance check. Use concrete inputs, outcomes, and forbidden effects where supplied. Keep technical constraints that are part of the agreement. Leave proposed solutions, PR boundaries, review rules, and implementation checklists out of the requirements.
4. Link existing contracts or diagrams instead of copying them. Remove private details, credentials, and unrelated discussion. Keep a small fix short.

## Verify and deliver

Trace each criterion to an agreed source and check every required outcome is covered. Ask what observation would fail each criterion. Resolve missing required fields or decisions that change acceptance before publishing.

- Write only on explicit request to the resolved destination. Use the available project tool or local file convention. Create local items at unused paths. Edit only the requested fields or sections of the latest version. Preserve unrelated text, IDs, links, and metadata. Leave Git and implementation untouched.
- Read back the saved item and verify the target and requested change. After an uncertain write, check the destination before retrying. Never silently switch destinations or create a fallback file.

# Output

For a draft, give a paste-ready title and body or just the requested replacement text. Keep unresolved questions outside the draft. Without a template, use a short outcome statement, acceptance criteria, and material scope limits.

After a verified write, return the link or path and briefly state what changed. If access or verification fails, give the exact limitation, any known write status, and the draft or proposed edit.
