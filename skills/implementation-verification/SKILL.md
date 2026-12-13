---
name: implementation-verification
description: >-
  Verify an implementation against a request, issue, specification, OpenSpec change,
  or acceptance criteria. Use when asked whether delivery is complete, what was missed,
  or which requirements justify the changes. Skip general code review, standalone
  requirements extraction, design discussions, and implementation or repair tasks.
---

# Workflow

## Recover the agreement

- Identify the task, target revision or workspace, and agreed sources. Reuse existing requirements in place. For an OpenSpec change, follow the [OpenSpec source guide](references/openspec.md). If no requirements source is available, ask for it.
- Before consulting the author's completion report, list independently checkable outcomes, including exclusions, compatibility constraints, and requested artifacts. Reuse existing requirement IDs. Never promote an agent suggestion, implementation detail, or passing test into a user requirement.
- Attach a retrievable source to every outcome. Use a file path and heading or line, an issue and criterion, or a short distinctive quote from the user's message. For a requirement drawn from several sources, cite each relevant part. Never invent IDs, quotes, or locations.
- Apply explicit corrections only to the clauses they replace. Cite both the original clause and the correction. Flag stale spec text. If a conflict remains, identify what needs clarification. Use **Unverified** if the verdict depends on the interpretation, or **Failed** if the implementation violates every plausible reading.
- For an explicitly requested independent check, give a fresh reviewer the source references, corrections, target revision or workspace, and constraints. Withhold the author's conclusions until the reviewer has formed a verdict. Disclose if independent review is unavailable.

## Check each outcome

1. Define an observable pass condition and a counterexample. Trace the relevant entry point through the implementation, configuration, and failure paths. Check the delivered artifact where applicable. A helper can exist without being wired into the requested flow.
2. Inspect relevant test assertions. Run the smallest safe, authorized check that can distinguish success from failure. Use disposable inputs and keep the checkout unchanged. Do not install dependencies, edit files, change Git state, or write to external services.
3. Tie each verdict to a file and line, symbol, artifact, or observed command result. Distinguish inspection from execution. Passing tests only support the behavior they exercise. A failed setup or an empty search alone cannot prove a missing feature.
4. Check coverage both ways. Account for each applicable criterion or scenario, then look for material changes without a matching requirement. Report those separately with evidence and any uncertainty about attribution. Exclude unrelated pre-existing edits and work needed to deliver the requirement.

## Classify the evidence

| Verdict | Use when |
| --- | --- |
| Verified | Direct evidence establishes the required outcome. |
| Partial | Some required cases work and a specific required case demonstrably fails or is missing. |
| Failed | A counterexample or a confirmed omission contradicts the requirement. |
| Unverified | Evidence is insufficient. Name the missing input, environment, or check. |

Split independently testable cases when their verdicts differ. Keep unknown behavior unverified even if a related case passed. A change that violates an explicit exclusion also fails that requirement.

# Output

Lead with the overall result and the most consequential gap. Report **incomplete** for any failed or partial requirement, **inconclusive** for unresolved verification gaps alone, and **complete** only when every applicable requirement is verified.

Identify the target and use one row per outcome. Keep the reason an outcome is required separate from proof of its implementation.

| Requirement | Source | Verdict | Implementation evidence | Remaining action |
| --- | --- | --- | --- | --- |
| [Expected outcome] | [Exact origin] | [Verdict] | [Observed behavior or evidence gap] | [Smallest check, correction, or none] |

Include material scope additions and checks skipped with reasons. Keep the report in chat. Do not edit the implementation, specs, or task checklists.
