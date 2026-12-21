---
name: ps-ship
description: >-
  Check merge risk and task completion before planning local commits only
  when the user explicitly requests ps-ship. Skip a standalone review, a
  commit split alone or requests to publish a release.
---

# Workflow

Stay read-only. Use the named skills in this session. Reply in the user's language.

1. Identify the diff, delivery target, acceptance sources and outstanding local work. Reuse prior review and delivery evidence only for unchanged inputs. Otherwise use code-review on the change and implementation-verification on the delivery target. Keep merge risk separate from completion of the whole task.
2. Stop before planning commits for a blocking regression, an unmet requirement for this slice or a missing check essential to judging it. Name the smallest corrective action. A documented follow-up in another PR need not block an independently safe slice.
3. If there are local changes to group, use commit-split in plan mode on that scope. Respect existing staging boundaries and leave unrelated edits out. If everything is committed, say so. If a stage is unavailable, report the gap and withhold conclusions that depend on it.

# Output

Give separate change and delivery verdicts with evidence, then any proposed commit groups, messages and checks. Stop at the plan. Never stage, commit, push, open a PR, merge or release.
