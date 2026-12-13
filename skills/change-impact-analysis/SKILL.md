---
name: change-impact-analysis
description: >-
  Trace what a proposed change would affect before implementation. Use when
  asked "what would break if we changed this?", which consumers need updates,
  or how to check compatibility. Skip general architecture tours, design
  critiques, reviews of completed changes, and requests to implement a change.
---

# Workflow

Keep the analysis read-only. Work from the requested baseline and available project evidence. Leave files, Git state, and external systems unchanged.

## Define the change

- Identify the current behavior, proposed behavior, and guarantees that must remain intact. Use the user's request and relevant specs or decisions. Verify the baseline at the actual entry point and flag discrepancies.
- If an ambiguity would change which consumers break, ask one focused question or compare the explicit variants. State any assumptions about scope, defaults, or rollout.

## Trace the effects

1. Start at the changed contract or behavior. Follow direct callers and downstream consumers until the difference becomes observable or a verified boundary absorbs it. Check what each consumer actually relies on. Stop following unrelated references.
2. Look beyond calls where relevant. Trace configuration and registration, serialized fields, persisted data, events, external integrations, and documented workflows. Check tests, fixtures, and examples for assumptions about the old behavior. Distinguish a documented guarantee from a test assertion or illustrative example. An example alone cannot establish a requirement.
3. Compare the same input or state before and after the proposal. Look for defaults, adapters, validation, or fallback paths that preserve compatibility. For independently deployed components or durable data, check old and new readers and writers, including rollback where relevant.
4. Validate each claimed effect against the path from the change to the outcome. A matching name alone cannot establish a dependency. An empty search cannot rule out external or dynamically selected consumers.

## Assess the evidence

- **Confirmed** — The evidence shows how the proposed change reaches this consumer and what it would do. Cite the path and relevant symbol, assertion, or documentation section.
- **Conditional** — The outcome depends on a specific unverified condition. State that condition and the smallest check that would settle it.
- **Unknown** — A material boundary is outside the available evidence. Identify what is missing and where to look. Do not invent consumers.

# Output

Report in chat. Lead with the proposed change and the most consequential compatibility finding. If no breakage was found, state the scope inspected and any blind spots.

Group findings by observable effect, highest impact first. Label each group **Confirmed**, **Conditional**, or **Unknown**. Give the dependency path, expected result, and action or check. Separate required edits, optional documentation updates, and verification only. Include a preserved behavior when it rules out a plausible regression.

Finish with the smallest set of regression checks and their expected outcomes. Mention migration or deployment order only when the evidence warrants it. Distinguish checks performed on the baseline from predictions about the proposal.
