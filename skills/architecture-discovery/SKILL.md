---
name: architecture-discovery
description: >-
  Map how an existing project or subsystem works, with source references
  for its boundaries, dependencies, and execution paths. Use for "walk me
  through this codebase", "where does this request go?", or "which component
  owns this data?" Skip designing a new architecture, reviewing a proposed
  plan, assessing the impact of a change, and diagnosing a failure.
---

# Workflow

Keep discovery read-only. Inspect the requested revision or current workspace. Leave files, Git state, and external systems unchanged.

## Set the scope

- For a specific operation, start at its public entry point and follow only relevant dependencies. For a broad tour, identify the main components and trace a representative operation. State what the sample covers.
- In a large workspace, use build targets, manifests, startup configuration, or public exports to locate the relevant units. If several entry points fit and the choice changes the answer, ask one focused question.

## Map responsibilities

1. Establish what each relevant component does, how others reach it, and which state it reads or changes. Distinguish source modules, running processes, and external systems. A directory or package alone does not establish a deployment boundary.
2. Locate where implementations are selected. Check registrations, configuration, defaults, and overrides. Distinguish a dependency in source from the direction of a runtime call. A component that reads shared data need not own it.
3. Use diagrams, ADRs, and names as leads. Compare them with current wiring. Explain a mismatch when it changes the reader's understanding. Use an architectural pattern name only if the observed dependencies support it.

## Trace an operation

- Follow a concrete input from its trigger through calls, transformations, and state changes to an observable result. Identify the contract at each boundary. Include a failure or alternate path when it changes who handles the work or what the caller sees.
- For asynchronous work, distinguish acceptance from completion. Trace publication and consumption separately. Verify the channel, message contract, and consumer registration before connecting them. Stop at the last supported handoff.
- Cross-check important links against callers, configuration, tests, or traces. Tests with substitutes establish only the paths they exercise. A possible implementation, an empty search, or a matching name cannot prove what runs in production.

# Output

Answer in chat. Lead with the direct answer or a short system overview. Include only the detail needed for the question.

- **Boundaries** — Identify responsibilities, interfaces, and the direction of dependencies. Use a compact diagram when it clarifies the flow. Label arrows with their meaning.
- **Flow** — Walk through the operation in order. Cite paths with symbols, configuration keys, or section headings for material claims so another developer can retrace it.
- **Limits** — Distinguish verified facts from inferences. For each material unknown, name the missing evidence and the smallest check that would resolve it. State when the analysis relied on static inspection alone.

Keep the focus on the current system. Omit unrelated inventories, design critiques, and proposed refactors.
