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
- Separate binding constraints from agreed design choices and delivery plans. Check mandatory constraints wherever recorded, including in diagrams. A planned mechanism or PR order alone is not an acceptance criterion. If its authority is unclear and changes the verdict, identify the missing decision.
- Attach a retrievable source to every outcome. Use a file path and heading or line, an issue and criterion, or a short distinctive quote from the user's message. For a requirement drawn from several sources, cite each relevant part. Never invent IDs, quotes, or locations.
- For an explicitly requested independent check, give a fresh reviewer the source references, corrections, target revision or workspace, and constraints. Withhold the author's conclusions until the reviewer has formed a verdict. Disclose if independent review is unavailable.

## Reconcile source versions

1. Establish which requirements apply to the requested point in time. For a current check, refresh the authoritative item and accepted amendments. For a historical review, use the agreement in effect then. Record relevant revisions or dates when available. Flag inaccessible sources instead of treating a handoff as current.
2. Compare linked plans, comments, examples, diagrams, and handoffs with that agreement. A newer timestamp, passing test, or checked task cannot establish approval. Apply accepted corrections only to the clauses they replace. Cite the original and the correction. Keep unaffected guarantees.
3. Identify completed work and previous checks affected by the change. Recheck those outcomes on the target, including both sides of changed boundaries. If sources still conflict, use **Unverified** where the interpretation affects the verdict or **Failed** when all plausible readings fail. Name the decision needed.

## Follow one task across PRs

When several PRs contribute to the task, identify the requested integration target and the relevant changes from each PR. Verify what actually reached that target, including squash merges, later edits, and reversions. Distinguish pending changes from delivered behavior. Do not merge branches to manufacture evidence.

Map each criterion once across the contributing PRs. Check the handoff between components on the integrated revision, including a failure path where relevant. Green checks on separate branches cannot prove that the combined flow works. If no combined result is available, mark dependent outcomes **Unverified** and name the integration check needed. A confirmed missing part on the requested target still counts as a gap.

## Check each outcome

1. Define an observable pass condition and a counterexample. Trace the relevant entry point through the implementation, configuration, and failure paths. Check the delivered artifact where applicable. A helper can exist without being wired into the requested flow. Before failing a requirement on an out-of-contract input, establish that it can reach the relevant boundary or that the boundary must reject it. Otherwise report the probe's limits.
2. Inspect relevant test assertions. Run the smallest safe, authorized check that can distinguish success from failure. Use disposable inputs and keep the checkout unchanged. Do not install dependencies, edit files, change Git state, or write to external services.
3. Tie each verdict to a file and line, symbol, artifact, or observed command result. Distinguish inspection from execution. Passing tests only support the behavior they exercise. A failed setup or an empty search alone cannot prove a missing feature.
4. Compare the implementation with the agreed design. For a different approach, test the guarantee the design was meant to protect. A different mechanism alone does not fail a requirement. A violated guarantee or mandatory mechanism does.
5. Check coverage both ways. Account for each applicable criterion or scenario, then look for material changes without a matching requirement. Report those separately with evidence and any uncertainty about attribution. Exclude unrelated pre-existing edits and work needed to deliver the requirement.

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

Identify the target and use one row per outcome. For work spanning PRs, cite contributing PRs and integrated evidence together. Keep the reason an outcome is required separate from proof of its implementation.

| Requirement | Source | Verdict | Implementation evidence | Remaining action |
| --- | --- | --- | --- | --- |
| [Expected outcome] | [Exact origin] | [Verdict] | [Observed behavior or evidence gap] | [Smallest check, correction, or none] |

Report material design deviations separately with the agreed approach, actual mechanism, evidence of impact, and any decision still needed. Include scope additions and checks skipped with reasons.

Flag outdated project documentation, plans, or ADRs with the specific mismatch and smallest follow-up. Preserve historical rationale. Suggest a superseding ADR only for an accepted change to a lasting decision. Count documentation as a delivery failure only when required. Keep the report in chat and leave all artifacts unchanged.
