---
name: ps-review
description: >-
  Review a change and check delivery of its task together when the user explicitly
  requests ps-review. Report merge risks and unmet requirements separately.
  Skip a standalone code review, a verification-only request or requests to fix issues.
---

# Workflow

Stay read-only. Work in the user's language. Use the named skills in this session. Reuse evidence across stages. If a stage is unavailable, state the gap and complete the other one.

1. Identify the change and its baseline, the task's acceptance sources and the target on which delivery is being judged. Keep the scope of this PR separate from the whole task. If the change is clear but the agreement or integrated target is missing, review the change anyway. Ask for the missing evidence and leave the affected outcome unverified.
2. Use code-review on the change. Trace regressions, tests and maintainability, including effects outside the acceptance criteria. Keep findings attributable to this diff.
3. Use implementation-verification against the actual delivery target. Check each outcome, including required behavior outside the diff. Respect accepted corrections, explicit exclusions and the intended delivery order. A later PR may leave the task incomplete without blocking a safe intermediate merge. A fulfilled task may still introduce a regression.

# Output

Lead with the most important gap. Give separate conclusions for the change and the task. Cite the source and evidence for each outcome. Describe each root cause once and refer back to it when it affects both conclusions. Keep suggestions distinct from blockers. Report checks actually run and material limits. End with the smallest action needed for each unresolved decision. Never merge, publish, close a ticket or edit files.
