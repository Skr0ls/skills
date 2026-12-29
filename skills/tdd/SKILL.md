---
name: tdd
description: >-
  Implement test-first, one behavior at a time. Use for red-green-refactor.
  Skip writing tests alone, running checks or explaining TDD.
---

# Workflow

Apply Red–Green–Refactor throughout the current task. Change only the relevant tests, fixtures, and production code. Preserve unrelated edits. Use the project's tools without installing dependencies, changing configuration, or contacting live services.

## Choose the next behavior

- Read the acceptance examples, actual entry point, nearby tests, and runner instructions. Run a focused baseline when possible. Separate existing failures from new ones.
- Pick one observable outcome. Derive a concrete example from the requirement. Clarify only ambiguities that would change the expected result. If the user wants to approve scenarios, show them and wait before editing.
- Before changing an existing expectation, identify the agreed rule that changes the result for that exact input. Otherwise preserve the assertion. When implementing an exception, carry the closest unaffected examples into regression tests alongside the changed case.
- Continue through the agreed behaviors without repeated approval unless the user requests a review pause. Carry the TDD requirement and pending review point into any handoff.

## Repeat for each behavior

1. **Red.** Write or reuse one focused test. For a bug, reproduce the trigger and assert the intended outcome. Exercise the real decision through the narrowest useful boundary. Make setup, action, and observable results easy to read. Run the test before changing production code. Confirm discovery and inspect the actual failure.
2. **Review if requested.** If the user wants to inspect the test before implementation, show it with the observed result and wait. Resume only after approval. Recheck the failure if the workspace changed.
3. **Green.** Once the failure demonstrates the missing behavior, make the smallest correct production change. Run the same test again, then related tests. Keep earlier cases green. Never weaken assertions, skip checks, or mock the behavior under test to get a pass.
4. **Refactor.** With tests passing, simplify only where it improves the changed code. Rerun affected checks after edits. Start the next example only after this cycle is green.

## When Red is missing

- **Already green.** Check discovery, inputs, and assertions. If the behavior already works, report it and move on. Keep new coverage only if useful. Never break working code to manufacture a failure.
- **Missing API.** If the test cannot compile solely because the required interface is absent, add just enough of it to run the test after any requested approval. Check the actual behavioral failure before implementing the logic.
- **Wrong failure.** A bad fixture, unrelated build failure, or setup error cannot establish Red. Correct the setup within scope and rerun. If blocked or unable to run the test, stop the affected cycle before implementation and explain what remains unverified.

# Output

Review the diff and run the relevant suite. In chat, summarize each behavior, the observed reason for failure, and the passing check or current blocker. Distinguish already passing cases, skipped checks, and unrelated failures. A green final suite alone cannot establish the order of work.
