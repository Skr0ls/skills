---
name: decision-reassessment
description: >-
  Reassess an accepted engineering decision against changed constraints and
  recommend whether to keep or revisit it. Use for "does ADR-7 still hold?"
  or "should we reconsider this design now that traffic has changed?".
  Skip checks of an unaccepted proposal, writing an ADR, and requests to
  implement a replacement.
---

# Workflow

Keep the assessment in chat. Leave decision records, code, Git state, and external systems unchanged.

## Recover the original choice

1. Locate the accepted decision, its scope, and any amendments or superseding decisions. Check which parts still apply. If the decision itself is unclear, ask one focused question. Code can show what shipped but cannot establish why it was chosen.
2. Identify the outcome, deciding constraints, and trade-offs at the time. Cite the rationale and any explicit review trigger. Mark inferred assumptions and missing evidence. Distinguish an implementation that drifted from a decision whose rationale changed.

## Test what changed

1. Compare each decisive premise then and now. Match the workload, deployment, measurement window, and units. Check whether a threshold was actually crossed. A review trigger calls for evaluation and does not by itself select a replacement.
2. Try to defend the incumbent under today's constraints. Check a concrete case where it still works and the strongest evidence against it. Age, a new tool, or a single incident alone cannot invalidate a decision.
3. Compare keeping the current approach with the smallest credible adjustment under the same constraints. Weigh the cost of staying against migration, operational risk, and reversibility. Preserve unaffected parts. Avoid inventing estimates or treating an untested alternative as proven.

# Output

Lead with **Keep**, **Revisit**, or **Inconclusive** for the active decision and scope. If already superseded, identify the successor before evaluating any remaining scope. A recommendation grants no approval to change the decision.

Show the decisive premise, original and current evidence with sources, and the consequence. State what could reverse the verdict. Finish with one proportionate next step, such as a measurement to resolve uncertainty or a bounded comparison before choosing a replacement.
