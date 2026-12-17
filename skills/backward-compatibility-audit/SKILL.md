---
name: backward-compatibility-audit
description: >-
  Check whether an existing change still works with older clients, scripts,
  configuration, or saved data. Use for "audit this PR for breaking changes",
  "will the previous CLI wrapper still work?", or "can this build read v1
  files?". Skip predictions about unimplemented changes, general code review,
  and requests to fix compatibility or write permanent tests.
---

# Workflow

Keep the project, Git state, and external systems unchanged. Inspect commands before running them. Use disposable copies and synthetic inputs for checks that write data. Skip unsafe checks and report the gap.

## Establish the baseline

1. Identify the candidate, the supported baseline, and the consumer that must keep working. Start with the requested versions, release artifacts, support policy, and published contracts. If plausible baselines yield different verdicts, ask which to use or report them separately.
2. Find an unchanged caller, invocation, fixture, or stored record from that baseline. Trace what it sends, omits, reads, and does with the result. Distinguish a promised guarantee from an observed dependency. An intentional removal can still break a consumer.

## Replay the old use case

1. Run the old consumer against the baseline first, then against the candidate with equivalent inputs, initial state, and environment. Keep the consumer unchanged. For stored data, give each reader a fresh copy of the same old record. A failure on both versions alone does not establish a regression.
2. Compare the outcome at the consumer. Check relevant defaults, errors, side effects, and meaning as well as accepted syntax and data shape. A successful exit or passing tests with an updated client can hide a changed result.
3. Try to disprove each break. Follow aliases, adapters, fallbacks, and actual parsing rules. An added field matters if it changes what the reader does. Check mixed deployments or rollback separately when required, labeling which version reads or writes each way.
4. If replay is unavailable, trace the same case through both versions or compare the candidate with the published contract. Cite the decisive path or clause. Label static evidence and any substitute probe explicitly. Never claim an unavailable client was tested.

## Judge each case

- **Breaks** — Show a previously supported input or observed use that now fails or changes meaning. Identify the first incompatible boundary and the downstream effect.
- **Preserved** — Show why the old use still produces the required outcome for the cases checked.
- **Unverified** — Name the missing evidence, confounding failure, or untested condition and the smallest check that would settle it.

# Output

Report in chat. Lead with the most consequential result and the versions compared. For each distinct effect, give the verdict, consumer or guarantee, old and new outcomes, and a reproducible command or source reference. Separate demonstrated breakage from whether the support policy permits it.

Suggest the smallest compatibility fix or migration for each break. Include preserved cases that rule out plausible alarms. Close with material gaps and their next checks. Limit any clean verdict to the versions and paths examined.
