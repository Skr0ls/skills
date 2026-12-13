---
name: test-gap-analysis
description: >-
  Identify consequential regressions that existing tests could miss and
  recommend the smallest checks that would catch them. Use when asked
  "would our tests catch this bug?", what behavior lacks protection, or
  why high coverage might hide gaps. Skip requests to only run tests,
  measure coverage, write tests, or verify implementation against a spec.
---

# Workflow

Keep the audit read-only. Inspect the requested change, component, or failure scenario and the relevant test suites. If the target is unclear, use the current diff when it identifies a single scope. Otherwise ask what to assess.

## Identify the behavior at risk

1. Establish the expected outcome from the request, spec, or public contract. Cite the source. Flag assumptions when only current behavior is available. Avoid turning incidental implementation details into requirements.
2. Trace the real entry point to observable results, including side effects that must happen or must be prevented. Prioritize failures by consequence and plausibility. Use coverage reports to locate paths worth inspecting.
3. For each important outcome, describe a specific fault and an input or state that would expose it. Consider a shifted boundary, a missing write, a repeated operation, or an error reported as success only where relevant. Discard changes with no observable effect.

## Would a test fail?

- Follow the actual test inputs through setup, fixtures, mocks, and the code under test to the assertions. Ask whether the fault is reached, whether its effect is visible, and which check would fail for the right reason.
- Look for protection elsewhere, including parameterized cases, shared assertions, snapshots, and integration tests. A mock may bypass the behavior or verify a required interaction. Inspect what it checks before deciding. A test name, executed line, or empty search alone proves little.
- Run focused existing tests only when safe and isolated. Leave the checkout, Git state, and external services untouched. Do not edit code, install tools, or inject faults. Distinguish observed failures from hypothetical regressions. A passing baseline alone says nothing about whether a hypothetical fault would be caught.

## Classify the evidence

- **Gap** — A concrete fault could escape the inspected tests. Show why the closest checks would still pass or which scenario they never exercise.
- **Protected** — Identify a specific test and the assertion or failure that would catch this fault. Avoid recommending a redundant test.
- **Unknown** — Missing evidence prevents a verdict. Name the missing suite, fixture, contract, or runtime condition and how to check it.

# Output

Report in chat. State the scope, suites inspected, and what actually ran. Lead with the most consequential gap. Separate any existing defect from the gap that lets it escape.

For each gap, cite the affected code and nearest test. Give the trigger, incorrect outcome, reason it escapes, and smallest check that distinguishes it from the expected outcome. Prefer strengthening an existing assertion when its setup already exposes the fault. Group gaps covered by the same check.

For a specific suspected regression, answer directly even if protected. Summarize material unknowns separately. If no meaningful gaps surfaced, say so within the inspected scope. Do not infer a coverage percentage or mutation score.
