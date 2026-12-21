---
name: task-decomposition
description: >-
  Break an agreed change into reviewable PRs in dependency order or save
  an agreed breakdown to a planning document. Use for "split this issue
  into PRs", "what can we build in parallel?", or "save our split in a
  local plan". Skip publishing an existing plan to a ticket or comment,
  choosing a design, splitting edits into commits, or implementing a task.
---

# Workflow

Return the breakdown in chat by default. Approval settles the breakdown only. Leave Git and implementation untouched.

For a save-only request, check the agreed breakdown against current progress and go straight to delivery. Preserve the approved scope and order. Flag any material conflict before writing.

## Establish the scope

- Read the issue, ticket, spec, or conversation and the accepted decisions. Preserve requirement IDs and reuse any task list, including OpenSpec tasks. Distinguish required behavior from suggested implementation details.
- Use an agreed technical design to identify shared contracts, ordering constraints, and failure paths. A missing design section is fine. Check current progress, linked PRs, and child items before proposing more work. Keep completed work visible and split only what remains.
- Inspect project guidance, affected entry points, consumers, and tests. Identify constraints that must hold after every merge, including permissions, compatibility, and data integrity.

## Resolve only material gaps

- If competing interpretations change an acceptance check or a safe PR boundary, use `behavior-specification` when available. With or without it, show the smallest pair of contrasting cases. Keep known outcomes intact and mark only the disputed result open.
- Ask one focused question and wait before proposing PRs for the affected work. Keep independent work visible. For other decisions that block the split, ask directly.
- Once resolved, carry the examples into the relevant PR checks. Agreement on behavior alone does not approve the split. When the rules are clear, go straight to the breakdown without a confirmation round.

## Find reviewable changes

1. Start with one PR. Split only where a reviewer can verify a distinct outcome and the project can safely stay at that revision if later work never ships. Keep related behavior, safeguards, tests, and necessary documentation together.
2. Try stopping after each proposed merge. If a consumer breaks or a required safeguard arrives later, reorder or combine the tasks. Avoid separate PRs for unused scaffolding, individual layers, or tests that need a future fix to pass.
3. Group tasks into PRs by review purpose. Separate mechanical edits when independently useful. Suggest a child ticket only for a distinct outcome with its own acceptance check and a reason to track it separately, such as a different owner or delivery date. Reuse existing tickets. Never create one per PR by default.
4. Order prerequisites before consumers. Identify what a human should review before dependent work starts. Allow parallel work only when contracts are settled and edits, fixtures, and shared state can stay independent. Show a short dependency graph when branches make the order hard to see.

## Estimate review effort

Use project conventions first. Otherwise aim for up to 300 changed lines and 10 files per PR. Above 500 lines or 15 files, look for a safe split or explain why keeping the change together is easier to review.

Count additions plus deletions, including tests and docs. Report generated or mechanical volume separately. Give a numeric estimate only when you can point to a comparable change or count known edits. Otherwise describe the affected areas and what makes the size uncertain. A project limit is not an estimate. Assess complexity and risk separately from size.

If work is underway, compare the actual diff with the agreed boundaries. Revisit the split for new responsibilities or risks. Extra lines of related tests alone rarely warrant another PR.

## Save only when requested

Save only on explicit request. If asked to propose and save a new split, show it first and wait for agreement. Keep the plan in the requested place, whether a ticket section, comment, shared document, or local Markdown file. Check existing plans, ownership and recipient access. If the destination is ambiguous, ask once. Never publish a local plan or switch destinations implicitly.

For a tracker write, use `work-item-writer` when available. Pass the exact target, authorized action, reference to the requirements, and agreed plan. Write once. Do not create branches, PRs, or child tickets.

When writing directly, identify the source revision and link to it if accessible. Use an unused path for a new file. Reread existing targets and change only the authorized plan. Preserve requirements, design, progress, and others' edits. Never edit someone else's comment. Stop on conflicts and skip identical writes. Verify the result and return the link or path. If access or verification fails, report write status and provide the proposed text in chat.

# Output

For a single PR, explain why it holds together, what to change and leave alone, how to verify the outcome, and where to focus review.

For several PRs, give a compact ordered list or table. For each, include the outcome and requirement reference, edit boundaries and exclusions, prerequisites, size and risk, a concrete acceptance check, and the main question for the reviewer. Suggest a test approach where it matters, such as a failing regression test first.

Check that every agreed outcome has a verification step and every task serves a requirement. Flag any gaps, name the final cross-PR check, and identify the first safe task and review pause. Keep proposed checks distinct from confirmed requirements. Include updates to affected public documentation with the behavior they describe. Flag lasting architectural decisions for an ADR only when warranted.
