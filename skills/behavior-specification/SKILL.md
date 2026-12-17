---
name: behavior-specification
description: >-
  Turn requirements into concrete examples of expected behavior for human
  review. Use for "show the acceptance scenarios before we code", "make a
  decision table for these rules", or "map the allowed state transitions".
  Skip requests to choose an implementation, document current code only,
  write automated tests, or verify a delivered change.
---

# Workflow

Show the proposed behavior in chat, in the user's language. Leave files, trackers, tests, and implementation unchanged. Approval settles only the behavior under review.

## Ground the examples

- Read the relevant parts of the work item, conversation, and agreed contracts. Reuse their terms and rule IDs. If the intended outcome is missing, ask for the rule or one concrete example.
- Keep intended behavior distinct from what code and tests do today. Flag conflicts with their sources. Apply a correction only to the rule it changes.
- Name the starting conditions, actor or event, and observable result. Include required or forbidden effects when they distinguish outcomes. Avoid implementation details unless the contract requires them.

## Choose the clearest representation

Honor the requested format. Otherwise use the smallest representation that exposes a decision.

- **Examples** — Use concrete inputs and outputs or short Given/When/Then scenarios for individual cases.
- **Decision table** — Put interacting conditions and outcomes in separate columns. Show two cases that differ in just the condition that changes the result. Combine rows only when the omitted condition cannot matter.
- **State diagram** — Label transitions with events and guards. Show what happens on a rejected transition, including any state that must remain unchanged.
- **Sequence diagram** — Use when the order of observable events changes the outcome. Include the relevant alternative path.

Use Mermaid or the project's diagram format, such as PlantUML. Pair a diagram with a concrete example when an arrow could hide a boundary or exception. Keep unresolved transitions out of the agreed paths. Avoid restating the whole diagram in prose.

## Check the rules

Trace each outcome to a supplied rule. Try the nearest counterexample, including equality at a threshold, overlapping conditions, or a repeated event where relevant. Check for identical inputs with conflicting outcomes and rules with no example. Avoid exhaustive combinations that add no decision.

When evidence runs out, mark only the unknown result **Open**. Preserve known consequences in the same case. Show which outcomes would differ under competing interpretations. Never infer precedence, a default, or an extra side effect from silence.

# Output

Present the smallest set of checkable cases with short source references. Give cases stable labels so the user can correct one without reopening the rest. Distinguish derived examples from proposed policy.

Ask one focused question about the most consequential open case. If all cases are determined, finish without inventing a question. On follow-up, update affected cases and recheck adjacent boundaries. Leave unanswered cases open.
