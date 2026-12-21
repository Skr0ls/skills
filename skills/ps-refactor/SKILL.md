---
name: ps-refactor
description: >-
  Plan a behavior-preserving refactor from affected consumers to safety checks
  only when the user explicitly requests ps-refactor. Skip impact analysis alone,
  a safety check alone or a request to perform a refactor.
---

# Workflow

Stay read-only. Use both skills in this session and reply in the user's language.

1. Use change-impact-analysis to trace the proposed boundary through its callers to observable outcomes. Carry forward affected consumers, shared state, side effects and uncertain paths. Separate intended behavior changes from the refactor.
2. Use refactoring-safety on those paths. Pair each material risk with a before-and-after check at the boundary that exposes it. Reuse existing coverage where it distinguishes the outcomes. Ask before preserving a suspected defect as a contract.
3. Identify the smallest independently checkable move and the result that would halt or reverse it. If a stage or baseline is unavailable, name the gap and limit the plan accordingly.

# Output

Show which consumer would notice each difference, what must stay true and how to check it. Distinguish observed baselines from proposed checks. End with the first safe move or the missing decision. Leave implementation and test edits to a separate request.
