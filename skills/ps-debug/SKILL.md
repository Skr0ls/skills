---
name: ps-debug
description: >-
  Trace a reported bug to a regression check when the user explicitly asks for
  ps-debug. Verify a fix if requested. Skip standalone diagnosis, test writing
  or a plain request to fix a bug.
---

# Workflow

Work in the user's language in one session. Start read-only. The macro alone authorizes no edits.

1. Use root-cause-analysis to isolate the failure. Carry forward the trigger, observed result, expected outcome and its source, and a nearby working case. If the cause or contract is unclear, stop with the smallest check or question that would distinguish the possibilities.
2. Use test-writer to turn that trigger into a regression check. Reuse an existing check if it already catches the fault. Draft in chat unless the user requested test changes or a fix with tests. Confirm the failure on the original code when safe. A setup error does not count.
3. Only if the user requested a fix, make the smallest correction outside the diagnostic and test-writing stages. First establish a failing reproduction for the right reason. Replay the same check and the working case after the edit. If a stage is unavailable, report the gap and stop before dependent edits.

# Output

Connect the cause to the assertion that catches it. Show actual before and after results separately from predictions. State what changed, what remains unverified and whether a fix is still pending.
