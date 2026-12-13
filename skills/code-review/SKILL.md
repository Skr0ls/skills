---
name: code-review
description: >-
  Review a code change for defects, regressions, and human readability.
  Use for "review my changes", a pull request, a patch, or a commit range.
  Skip requests to implement fixes, critique a proposed design, or only
  verify delivery against acceptance criteria.
---

# Workflow

Review only. Leave the project, Git state, and external services untouched. Honor the requested scope and focus. For local changes, include staged, unstaged, and relevant untracked files. If the target is unclear, ask which change to review.

## Compare behavior

1. Establish the baseline, intended change, and guarantees that must survive. Read applicable project instructions, contracts, and relevant tests. Distinguish an explicit convention from a pattern seen in one file.
2. Follow changed behavior through actual callers and observable effects. Choose risks that fit the change. For example, check competing writers for shared state, retries for side effects, and old consumers for contract changes. Inspect what happens on partial failure.
3. Try to disprove each concern. Find a reachable input or sequence, check upstream guards and downstream recovery, and compare the old result with the new one. Check whether a test would actually detect the difference. Run focused checks only when safe and isolated.
4. Report defects introduced or exposed by the change. Separate material uncertainty from demonstrated failures. Drop concerns refuted by the evidence and unrelated pre-existing issues.

## Read the changed code as a maintainer

Make this pass even when you found a blocking defect. Read the resulting function in order, including unchanged context.

- Can a reader see where one logical step ends and another begins? Suggest a blank line at a specific transition when adjacent steps run together. Keep a value and its immediate use together when they express one idea.
- Look for names that hide effects, conditions that require mental reconstruction, and control flow that forces backtracking. Identify what the reader could misread and the smallest change that helps.
- Respect project conventions. Skip mechanical formatter advice and personal preferences. Group repeated issues with a representative location. Do not invent a finding to fill a section.

# Output

Lead with the most consequential finding. Cite the changed file and line or symbol. Keep the report concise and omit empty sections.

- **Defects** — Order by impact. Give the trigger, observed or predicted consequence, and a minimal correction or regression check.
- **Readability** — Keep suggestions separate from defects. Show the exact boundary, expression, or name and why the proposed edit helps a reader.
- **Open questions** — Include only missing facts that could change the verdict and how to resolve them.

If nothing material surfaced, say so. State what was checked and any important limits. Never imply that unrun tests passed.
