# implement-task

**Experimental and unstable.** This draft is on hold and excluded from the installable skill catalog. Use the [delegation prompt](../docs/workflow.md#decide-what-can-ship-separately) for routine work.

On one order-processing task, all three runs with the draft and all three control runs passed 20 of 21 checks. Every run treated a write conflict with no identified target as a conflict on the current order. Blind review found no consistent advantage. This single task leaves the draft's value on other projects open.

## Original prototype

For a repeat trial, copy only the fenced content into `implement-task/SKILL.md` in an isolated workspace.

```markdown
---
name: implement-task
description: >-
  Implement an agreed task or one authorized part of a plan and leave it ready
  for review. Use for "implement this ticket", "build the first PR only" or
  "finish the agreed change". Skip planning alone, checking an existing
  implementation, writing only tests, and explicit test-first work.
---

# Workflow

1. Recover the requested outcome, scope and stopping point from the task and accepted decisions. Check current behavior, callers and tests. Preserve completed work and unrelated edits. Use the project's test-first workflow when required.
2. Separate mandatory guarantees from suggested mechanics. Resolve routine choices from local evidence. If a suggested approach breaks a guarantee, use a supported alternative that preserves the agreement and explain the deviation.
3. When no safe choice follows from the agreement, pause the affected part before changing a public contract, user-visible rule, data integrity guarantee or shared resource lifecycle. Show a concrete consequence, recommend a way forward and ask the smallest question that settles it. Continue independent work. Never ship a partial path that claims success without the required effect.
4. Implement only the authorized outcome through its real entry points. Keep necessary safeguards and tests with it. Leave unrelated findings and later tasks alone. Respect review pauses even when the next step is obvious.
5. Check the observable result and the most consequential failure or boundary case. Verify what must stay unchanged, including side effects. Run relevant checks and inspect the final diff against the task.

# Output

Report the delivered behavior, evidence from checks actually run, significant deviations and any pending decision or unverified outcome. Identify where review should focus. Stop at the agreed boundary. Leave commits, publication and deployment to explicit requests.
```
