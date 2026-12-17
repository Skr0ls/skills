---
name: dependency-boundary-audit
description: >-
  Check actual dependencies against an agreed architecture rule and identify
  gaps in its enforcement. Use for "does billing bypass the orders API?"
  or "do our architecture tests catch forbidden imports?". Skip general
  architecture tours, package cleanup, and requests to implement enforcement.
---

# Workflow

Audit the requested scope only. Leave source, tests, configuration, Git state, and external systems unchanged. Never introduce a violation into the checkout to test a rule.

## Establish the rule

Find the applicable project instruction, ADR, explicit user constraint, or enforced rule. Cite the source, restricted side, allowed direction, prohibited dependency kind, and relevant exceptions. Distinguish direct imports, transitive references, runtime calls, and data ownership. Never infer a prohibition from a folder name or a preferred architecture. If the rule is missing or disputed, ask what must hold or report the unresolved interpretations.

## Check existing enforcement first

1. Inspect relevant architecture tests, compiler or module restrictions, dependency linters, and CI selection. Check what is actually scanned, how violations are detected, exclusions, allowlists, and whether failures block the build.
2. Run the smallest safe existing check in isolation when available. Verify that the target participated. A passing empty selection, a skipped suite, and a stale baseline can hide violations. Distinguish a rule that exists from one observed running.
3. Reuse effective checks. Focus manual inspection on the suspected paths and gaps, such as nested modules outside a glob, aliases, generated bindings, dynamic registration, or direct storage access. Follow only paths relevant to the stated rule. If no automated check exists, inspect the actual dependencies directly.

## Verify the path

Trace each suspected edge from its source to the resolved target. Check the owning modules, re-exports, permitted interfaces, and exceptions. Cite the decisive references. Try to disprove the violation, especially when runtime control passes through an allowed interface or the rule covers direct edges only. Treat missing coverage separately from demonstrated violations.

# Output

Report the rule and scope in chat. Lead with confirmed violations or the limits of a clean result. For each material path, give **Violation**, **Allowed**, or **Unverified**, the evidence, and the smallest correction or missing check.

Summarize what existing checks enforce, what ran, and what remains uncovered. For a repeatable gap suggest one concrete failing example and where to extend the existing check. For a boundary that requires judgment, state the manual review question. Avoid duplicate tests or new tooling without a demonstrated gap.
