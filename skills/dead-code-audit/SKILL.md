---
name: dead-code-audit
description: >-
  Find unreachable code and unused symbols or files, with evidence for each
  removal candidate. Use for "audit this module for dead code", "is this
  helper still used?", or "what became unused after this change?" Skip
  dependency package audits, general simplification, and requests to delete
  code or apply a refactor.
---

# Workflow

Keep the audit read-only. Report in chat. Leave files, dependencies, Git state, and external services unchanged.

## Set the boundary

- Honor the requested symbol, path, change, or repository. Search for consumers beyond the reporting scope. For a change, check whether removing a caller stranded code in untouched files. Compare with the baseline before attributing a finding to the change.
- Identify the relevant entry points and supported variants. Include public exports, commands, jobs, tests, and build tools where applicable. Distinguish production use from test or tooling use. State which configurations and external consumers you cannot inspect.

## Test each candidate

1. Use diagnostics, references, coverage, or suspicious control flow as leads. An empty caller list, a disabled default, or a lack of observed traffic alone cannot prove dead code.
2. Trace references back to an entry point. Check aliases, re-exports, and references passed as values. Group helpers that only reference each other and look for a path into the group. For an unreachable branch, show the earlier guard or invariant that excludes it on every relevant path.
3. Try to find a use that ordinary calls would miss. Inspect relevant registrations, string lookups, framework conventions, generated bindings, build flags, and scripts invoked by configuration or documentation. Distinguish a matching name from an actual binding.
4. Consider what would disappear with the proposed removal. Check initialization, registration, and other side effects even when a return value is ignored. Account for public compatibility, migrations, and persisted names. Keep the candidate as narrow as the evidence permits.

## Decide what to report

- **Removal candidate** — The evidence explains why no supported path in scope reaches the code or depends on its effects. State the boundary of that conclusion.
- **Needs verification** — A specific unresolved consumer or configuration could change the verdict. Name the missing evidence and how to obtain it. Withhold a removal recommendation.
- **In use** — A supported path or required effect exists. Show it for an explicitly questioned item. Omit routine live code from broad audits.

# Output

Lead with the answer and scope. Group related findings and separate removal candidates from unresolved cases. Cite paths and symbols, show the decisive evidence, and identify any affected tests or contracts. For each candidate, give the smallest removal boundary and a concrete check that could reveal a missed use.

Distinguish inspection from checks actually run. If no candidates qualify, say so and disclose material blind spots. Do not claim that a passing suite guarantees safe removal.
