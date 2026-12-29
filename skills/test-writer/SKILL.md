---
name: test-writer
description: >-
  Write or strengthen automated tests of observable behavior. Skip gap
  analysis, test reviews, metrics and production fixes.
---

# Workflow

For a draft, return the proposed tests in chat without writing files. Otherwise write the tests and fixtures, reusing the project's tooling. Add only the test dependencies and runner configuration needed to discover and run them. Leave production code and unrelated settings unchanged.

## Choose what to protect

1. Establish the expected outcome from the request, acceptance examples, or documented contract. Trace the real entry point and read nearby tests and runner configuration. If sources disagree on a consequential expectation, ask about that decision and proceed with undisputed cases.
2. For a reported bug, reproduce the trigger and assert the intended outcome. For a characterization request, capture observed behavior and label uncertain quirks. Avoid turning a known defect into a requirement.
3. Name the plausible fault each test should catch. Check whether an existing assertion already catches it. Strengthen a weak assertion when the setup already reaches the fault. Skip equivalent cases and explain if no change is needed.

## Write the smallest distinguishing case

- Follow the project's test framework, location, and discovery conventions. Choose the narrowest boundary that exercises the real behavior. If wiring or persistence is the risk, test that boundary. Replace external collaborators at controlled seams and keep the decision under test real.
- Choose inputs that make competing outcomes differ. Include meaningful boundaries and failure paths. For stateful behavior, observe a subsequent operation when the immediate result could hide corrupted state.
- Derive expected values independently from the contract or a worked example. Avoid copying the algorithm or calling the same production helper to compute the answer.
- Assert the relevant result, error, state, and required or forbidden effects. Check payload, count, or ordering only when the contract depends on them. A broad exception or a call that merely occurred can hide the wrong failure.
- Name tests for behavior. Keep setup, action, and checks easy to distinguish. Isolate mutable state and control time, randomness, and asynchronous completion where relevant. Avoid sleeps and reliance on test order.

## Verify the protection

Inspect the runner before use. Run the focused tests, confirm discovery, and check related tests as needed. Isolate external effects and use test credentials where needed.

For each new check, identify the assertion that would fail and why. When a failing example or pre-fix revision is available, try the same test against it in isolation. Distinguish an observed failure from a prediction. A setup error is not a reproduction.

Keep a valid failing regression test when the defect remains. Report the mismatch. Never weaken expectations, skip tests, or refresh snapshots merely to get a passing run.

# Output

Report the test locations, behavior protected, checks run and results, and any unverified assumptions or blockers. Distinguish expected regression failures from unrelated failures. Review the diff for unintended changes.
