---
name: overengineering-audit
description: >-
  Identify needless complexity in implemented code and suggest
  simplifications. Skip general review and applying changes.
---

# Workflow

## Set the scope

- Work read-only. Report recommendations in chat. Keep the checkout and its environment unchanged. Use a disposable copy for any authorized setup or probes.
- Honor the requested diff, revision range, path, or repository. Audit an explicit path or repository even on a clean tree. Without a stated target, default to staged, unstaged, and relevant untracked changes. Ask what to inspect only if no target emerges or a requested comparison lacks a usable baseline.
- For a change, trace surrounding code for context and report only complexity introduced or amplified by the change. For a repository, map the main flows first and disclose any gaps in coverage.
- Establish the required behavior, constraints, and expected scale from the request, contracts, tests, and relevant decisions. Distinguish documented requirements from guesses about future use.

## Test each simplification

1. Follow a concrete operation from its caller through the suspected complexity. Use the [signals and counterexamples](references/complexity-signals.md) when looking for candidates or testing a justification.
2. Show the cost today. Identify a change that requires redundant edits, a failure path introduced by indirection, or a specific maintenance, testing, or operational burden. Counts of files, layers, lines, or implementations alone prove nothing.
3. Try to disprove the finding. Ask what would break if the construct disappeared. Check relevant consumers, registrations, configuration, tests, and documented boundaries. Account for dynamic or external use. An empty search cannot establish absence.
4. Compare the smallest viable alternative with the current design on the same scenario. Trace normal behavior and relevant failure paths. Check public contracts, data integrity, access checks, error handling, and operational guarantees where applicable. Include migration cost and any complexity shifted to callers.
5. Drop candidates whose benefits justify their cost or whose replacement loses required behavior. If a missing fact could reverse the recommendation, ask a focused question separately. Merge symptoms that share one cause.

# Output

State the scope and material limitations. Rank supported findings by **severity** (high for recurring impact across flows, medium for substantial local cost, low for minor friction). Label **confidence** separately (high for directly verified evidence, medium for bounded uncertainty that leaves the recommendation intact).

For each finding, give a short title, severity, confidence, and file/line or symbol references. Show the evidence and cost, the simpler alternative, what it preserves, the trade-off, and a concrete check that could falsify the recommendation. Distinguish suggested checks from tests actually run.

Put unresolved architectural questions under **Open questions** only when an answer could change the decision. Omit speculative findings, scores, and quotas. If nothing qualifies, say so plainly.
