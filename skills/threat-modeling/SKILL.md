---
name: threat-modeling
description: >-
  Build, update, or review a defensive threat model for a design or change.
  Use for "write THREAT_MODEL.md for this workflow" or "which
  risks should the design review address?". Skip architecture tours,
  vulnerability reporting instructions, penetration testing and code fixes.
---

# Workflow

1. Name the decision, system version, people affected and assets to protect. Derive the important guarantees from policies, user commitments and the cost of failure. Label inferences and unresolved conflicts.
2. Follow the active design across changes of control. Trace who makes a decision, which data travels, who can see or change it and where work ends. Include alternate paths with different recipients, timing or guarantees. Distinguish current wiring from examples and old decisions. Cite enough evidence to retrace material claims.
3. At each relevant boundary ask what could break a guarantee, even during normal use. Describe the precondition, event, consequence and existing protection. Check how far that protection extends. Keep working exceptions intact. Drop generic risks without a supported path.
4. Rank the remaining risks using impact, exposure and reversibility. Explain the first decision a reviewer should make. Separate safeguards already in force from proposed changes. Record the uncertainty or residual harm that still matters after a change. Name the evidence or decision needed from another party.
5. For each material risk, describe the proposed safeguard separately from its check. Name the actor or component, the step where it should act, and the rule it should apply to prevent or limit the harm. If the choice is unresolved, state the decision needed.
6. Give a short design check for each risk. Specify the starting condition, event, observable result and what should still work in a nearby valid case. When local evidence cannot establish an outcome, ask for a precise external guarantee. Verify that every check would distinguish an adequate design from the current concern.

# Output

Lead with the decisions that matter most. Keep the scope, boundaries, risks, responses and checks easy to cross-reference. A small table or diagram is optional. Do not prescribe a template, invent sign-off, or claim a proposed check ran.

Use read-only evidence. Return the model in chat unless asked to write it. When writing, edit only the requested document, preserve unrelated content and check the result against the sources. Leave implementation, historical records and reporting procedures unchanged.
