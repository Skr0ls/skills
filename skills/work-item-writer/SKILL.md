---
name: work-item-writer
description: >-
  Draft, create, or update one issue, ticket, or backlog item where the
  project tracks work. Use for "turn these notes into an issue", "file a
  bug for this project", "post a technical comment on this issue", or
  "add our agreed design or plan to this ticket". Skip creating a PR
  breakdown, saving it as a standalone plan, exploring behavior through
  examples alone, or implementing a ticket.
---

# Workflow

## Find the destination

1. Distinguish drafting, creating, editing, and commenting. For a preview or unclear write intent, draft in chat. A draft needs no tracker selection unless its content depends on a specific item.
2. Start with any explicit link, key, project, or path. Otherwise check the project's instructions, contribution guide, templates, and recent work item references. The project may use an external tracker or a local backlog. A Git remote or installed connector alone does not identify the destination.
3. Use available read-only lookup in the relevant project. Check for the same outcome before filing a duplicate. For edits, read the current item, relevant comments, status, and linked work. Never substitute a new item for a missing edit target.
4. Check who owns the requirements, where engineering notes belong, and who can see them. Assignment or edit access alone does not grant authority to change scope. Follow project conventions within the user's authorization. If the target or write surface is unclear, offer a draft and ask one focused question before writing.

## Respect the chosen surface

- **Description or field** — Patch only the authorized sections. For someone else's brief, keep the original intent and acceptance criteria intact unless their change is explicitly authorized. Route unresolved changes of meaning to the decision owner as questions.
- **Comment** — Keep the description intact. Give just the decision or proposal, consequence, and any question for the owner. Distinguish a proposal from agreement. On an update, verify the specific comment and authorship. Never overwrite another contributor's comment. Check for an identical note before posting again.
- **Separate note** — For a requested local or shared document, link back to the work item and identify the source version. Keep one current design and link it where permitted. Do not copy private information to a wider audience or create another ticket merely to hold notes.

Authorization for one surface does not extend to another. If access is missing, return the proposed text without publishing elsewhere.

## Recover the agreement

- Read the request, accepted decisions, and any existing ticket. Follow the relevant template, language, and terminology. Keep required fields and omit empty optional sections.
- Distinguish observed behavior, intended behavior, and unconfirmed ideas. Apply explicit corrections only to the affected clauses. If the goal itself is unclear, ask one focused question before drafting.
- Reuse existing identifiers and references. Inspect relevant project evidence when a factual claim depends on it. Do not invent reproduction steps, root causes, metrics, priorities, owners, or deadlines.

## Write the item

1. Name the outcome in a short title. Give enough context for someone outside the discussion to understand who is affected, what happens today, and what should change.
2. For a defect, include known reproduction conditions and separate actual from expected results. For a feature, describe the capability and its limits. State agreed constraints and exclusions only where they prevent a plausible misunderstanding.
3. Give each requirement an observable acceptance check. Reuse agreed examples, labels, or decision tables as criteria when they clarify edge cases. Keep mandatory technical constraints explicit. Exclude speculative solutions and review logistics.
4. Link existing accessible contracts or diagrams instead of copying them. Remove private details, credentials, and unrelated discussion. Keep a small fix short.

## Extend an existing item

An item can start with the outcome and acceptance criteria alone. Do not wait for a design or add empty sections. On later requests, update the same item in place. Use the project's equivalents of these sections only when useful.

- **Technical design** — Record accepted choices, rationale, and relevant failure paths. Label what is mandatory and what can change. Replace a choice code with its actual meaning. Include a small diagram in a supported format when it clarifies the agreed path. Omit rejected options, temporary page links, and unresolved proposals.
- **Delivery plan** — Record an already agreed breakdown with dependencies, review checkpoints, and links to existing child items. Keep requirements in one place. Preserve completed work and current progress. A PR boundary alone does not justify another ticket.

If work has started or shipped, reconcile the requested addition with the latest decisions and implementation. When they conflict, show the specific difference and ask which to record before overwriting it. Never silently reopen, reassign, or change status.

## Verify and deliver

Trace each criterion to an agreed source and check every required outcome is covered. Ask what observation would fail each criterion. Resolve missing required fields or decisions that change acceptance before publishing.

- Write only on explicit request to the resolved destination. Create local items at unused paths. Refresh before updating, use a version guard when available, and reapply only the requested edits to the latest version. Stop on overlapping edits. Preserve unrelated text, IDs, links, and metadata. Skip a write if the change is already present. Leave Git and implementation untouched.
- Read back the saved item and verify the target and requested change. After an uncertain write, check the destination before retrying. Never silently switch destinations or create a fallback file.

# Output

For a draft, give a paste-ready title and body or just the requested replacement text. Keep unresolved questions outside the draft. Without a template, use a short outcome statement, acceptance criteria, and material scope limits.

After a verified write, return the link or path, including the comment ID when available, and briefly state what changed. If access or verification fails, give the exact limitation, any known write status, and the draft or proposed edit.
