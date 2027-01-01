---
name: commit-split
description: >-
  Plan or commit local edits in logical groups.
---

# Workflow

## Establish scope

- Plan by default. Create local commits only when the user explicitly requests them. A request to suggest a split or the skill name alone leaves the index and working tree untouched.
- Read the repository's commit rules and recent subjects. From the repository root, run the read-only [inventory](scripts/inventory.py) with `python3 <skill-dir>/scripts/inventory.py` (Python 3.10+). Record the starting HEAD (null before the first commit), staged boundaries and exclusions. Check both ends of each rename and inspect overlapping paths separately.
- Check global `operations` and `counts.conflicts` first. Read all pages before grouping or reconciling changes. Repeat with `--cursor <next_cursor>` until it is null (50 paths per page). Restart without the cursor if stale, or with a smaller `--limit` if truncated. A summary alone cannot establish scope.
- If the helper is unavailable, use `git --no-optional-locks status --untracked-files=all` and check HEAD and ongoing operations directly. Stop if the state is unclear. Stop on conflicts or an operation in progress, even with no pending edits. If clean, report that and stop.
- Inspect `git diff --cached` and `git diff` separately. They can cancel each other out in a combined diff. Inspect relevant untracked files before including them. Use `git --literal-pathspecs` with individually quoted file names after `--` for path-specific commands.
- Respect explicit inclusions and exclusions. Staging alone does not establish ownership. Flag ambiguous changes, credentials, private notes, and generated artifacts before including them. Never force-add ignored files.

## Group by intent

1. Assign each in-scope change to one purpose. Keep behavior, its regression tests, and directly related documentation together. Separate independent fixes, mechanical changes, and unrelated documentation even when they share a file.
2. Order groups by dependency. Combine groups when separating them would break an intermediate revision. One coherent commit is a valid result. Avoid artificial splits by file type.
3. Give each group a proposed subject in the repository's style, paths or specific hunks, and a relevant check. Account for all remaining changes.
4. If the groups answer distinct review questions, suggest which commits could form separate PRs and in what order. Check that each proposed merge can stand alone with its tests and safeguards. Keep dependent commits in one PR when an intermediate release would be unsafe. Skip routine one-PR advice. Stop here for a plan.

## Create and verify each requested commit

- Recheck the diff before staging. Use [Git staging guidance](references/staging.md) to isolate the exact paths or hunks. If the selection cannot be isolated safely, explain the overlap and ask one focused question.
- Review the exact prospective diff, including deletions and new files. Check whitespace. Preserve repository hooks. Stop on failure or unexpected edits and report completed commits and remaining state.
- Inspect each resulting commit. Where practical, test the intermediate revision in isolation. Distinguish tests on the final working tree from checks on individual commits.
- Repeat the inventory and reconcile it with the starting state. Compare excluded changes in both diffs and check excluded new files. Equal path lists alone cannot prove content stayed intact. Do not edit source to make the split easier, stash changes, rewrite history, or push.

# Output

For a plan, list the ordered groups, subjects, checks, and exclusions. For execution, report actual short hashes and subjects, checks run or skipped, and anything left staged, unstaged, or untracked. Never claim a clean tree without checking it. Identify optional PR boundaries by group or hash. Do not create branches or PRs.
