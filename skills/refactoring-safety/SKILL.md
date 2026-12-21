---
name: refactoring-safety
description: >-
  Prepare a behavior-preservation plan before refactoring existing code.
  Use for "how do we safely refactor this legacy module?", "what must stay
  the same during this rewrite?", or "how will we prove these versions
  behave alike?" Skip requests to implement the refactor, review a patch,
  list affected consumers only, or only find or write missing tests.
---

# Workflow

Produce a plan in chat. Leave the checkout, Git state, and external services untouched. Inspect commands before use. Run baseline probes only on safe, disposable inputs. Never replay live side effects.

## Establish the baseline

1. Identify the proposed structural change, the entry point, and the version that must keep working. Separate intentional behavior changes from the refactor. If the boundary is unclear, ask the smallest question that would change the plan.
2. Trace a representative operation from caller to result. Use contracts, callers, tests, and current behavior as distinct sources. Label undocumented behavior as observed. If a quirk might be a bug, state who relies on it or what decision remains open before preserving it.
3. Check what happens even when the result looks identical. Inspect the options and defaults at each boundary the refactor touches. What can be written, locked, refreshed, emitted, or left open, even on a read path? Which effects must never occur? Check partial failure and the next call when state can survive.

## Design a before-and-after check

- Choose the smallest cases that distinguish the proposed implementation from today's behavior. Target information the new representation might lose, such as multiplicity, ordering, identity, or a distinction between absent and empty.
- For each consequential risk, give the starting state, operation, expected result or error, and observable effects. Include a way to detect a forbidden effect independently of the return value. Point to existing assertions where sufficient.
- Compare both versions from equivalent fresh state. Specify what to capture before and after each run. Normalize only irrelevant variation, such as clock values, and still check any required format or ordering. Avoid binding checks to private helpers.
- If a read, write or ownership boundary moves, also test a sequence within each run. Keep the real process or session alive, vary one input between operations or interrupt the first, then inspect the next result and any surviving effects. For example, change a setting after startup and check which value the next job uses. Resetting everything between calls can hide the difference.
- Tie a changed observation to the caller that would notice it. Ask whether to preserve it or approve a separate behavior change. Do not require identical internals when the observable behavior holds.
- If only the baseline exists, record what can be verified now and how to repeat the comparison later. Distinguish executed probes from source inspection. Never claim equivalence from a passing baseline.

## Sequence the work

Start with the least protected consequential behavior. Establish its check before moving code. Split the refactor at a boundary where both versions can be compared. State what to rerun after each step and which unexplained difference would stop the next step. Keep intentional fixes separately reviewable.

# Output

Lead with the largest risk and whether the first step is ready. For a suspected behavior change, give one worked example with inputs that force the two paths apart. State what survives between steps and the expected observation on each version.

Give a short set of preservation checks with source locations, evidence, and unresolved decisions. Finish with the smallest safe next step and its stop condition. Omit generic checklists and unrelated cleanup.
