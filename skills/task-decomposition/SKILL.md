---
name: task-decomposition
description: >-
  Break an agreed change into independently verifiable tasks and propose small,
  safe pull requests in dependency order. Use for "split this issue into PRs",
  "what can we build in parallel?", or "turn this spec into tasks".
  Skip requests to choose a design, assess impact only, split existing edits
  into commits, or implement an agreed task.
---

# Workflow

Return the breakdown in chat. Leave files, Git, and trackers unchanged. Approval settles the breakdown only.

## Establish the scope

- Read the issue, ticket, spec, or conversation and the accepted decisions. Preserve requirement IDs and reuse any task list, including OpenSpec tasks. Distinguish required behavior from suggested implementation details.
- Inspect project guidance, affected entry points, consumers, and tests. Identify constraints that must hold after every merge, including permissions, compatibility, and data integrity.
- If an open decision changes the split, ask one focused question and mark affected work blocked. Keep independent work visible.

## Find reviewable changes

1. Start with one PR. Split only where a reviewer can verify a distinct outcome and the project can safely stay at that revision if later work never ships. Keep related behavior, safeguards, tests, and necessary documentation together.
2. Try stopping after each proposed merge. If a consumer breaks or a required safeguard arrives later, reorder or combine the tasks. Avoid separate PRs for unused scaffolding, individual layers, or tests that need a future fix to pass.
3. Group tasks into PRs by review purpose. Separate mechanical edits when independently useful. Suggest a child ticket only for work worth tracking separately. Keep delivery details out of the original requirements.
4. Order prerequisites before consumers. Identify what a human should review before dependent work starts. Allow parallel work only when contracts are settled and edits, fixtures, and shared state can stay independent. Show a short dependency graph when branches make the order hard to see.

## Estimate review effort

Use project conventions first. Otherwise aim for up to 300 changed lines and 10 files per PR. Above 500 lines or 15 files, look for a safe split or explain why keeping the change together is easier to review.

Count additions plus deletions, including tests and docs. Report generated or mechanical volume separately. Give a numeric estimate only when you can point to a comparable change or count known edits. Otherwise describe the affected areas and what makes the size uncertain. A project limit is not an estimate. Assess complexity and risk separately from size.

If work is underway, compare the actual diff with the agreed boundaries. Revisit the split for new responsibilities or risks. Extra lines of related tests alone rarely warrant another PR.

# Output

For a single PR, explain why it holds together, what to change and leave alone, how to verify the outcome, and where to focus review. Stop there.

For several PRs, give a compact ordered list or table. For each, include the outcome and requirement reference, edit boundaries and exclusions, prerequisites, size and risk, a concrete acceptance check, and the main question for the reviewer. Suggest a test approach where it matters, such as a failing regression test first.

Check that every agreed outcome has a verification step and every task serves a requirement. Flag any gaps, name the final cross-PR check, and identify the first safe task and review pause. Keep proposed checks distinct from confirmed requirements.
