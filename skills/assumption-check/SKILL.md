---
name: assumption-check
description: >-
  Check which claims behind a decision are supported by evidence and which
  assumptions could change the decision. Use for "what are we taking for
  granted?", "separate facts from assumptions", or "does the evidence
  justify this conclusion?". Skip requests for a design interview, a verdict
  on whether to build a product, or verification of a completed change.
---

# Workflow

Report in chat. Keep files, Git, trackers, and live systems unchanged. Ask for the missing decision or claim only if the available context gives you nothing specific to check.

## Find the claims that matter

1. State the decision and what would have to be true for it to work. Include implicit assumptions. Drop a claim if reversing it would change neither the action nor its scope, risk, or timing.
2. Separate requirements and preferences from factual claims. A requirement to prevent duplicate deliveries does not establish that the receiver deduplicates them.
3. Split claims that need different evidence. For a consequential failure, assess separately whether the trigger can occur in the target environment and how the system behaves if it does.

## Check the evidence

- Inspect the strongest relevant sources available. Cite a contract clause, code path, test assertion, dated observation, or explicit user statement. Trace repeated claims back to their origin.
- Match the evidence to the exact conditions of the decision. Check scope, version, environment, and time window where relevant. A fake provider demonstrates the client's behavior only within that setup.
- Look for a counterexample or competing explanation. If sources disagree, show which conditions each covers. Keep the claim open if the conflict cannot be resolved.
- When deployment evidence is missing, still trace the conditional behavior. Give the smallest local example with the trigger and an observable result that would expose a wrong decision. Cite the rule behind the expected result or flag it as unresolved. A simulated trigger alone cannot establish production exposure.
- Use a small, safe local check when it can settle a claim. Distinguish observed results from inference. A failed search or an unrun test cannot disprove a claim.

# Output

Lead with the decision most affected and what can still proceed. Use the user's language. For each consequential claim give its status, evidence or gap, and what changes if it fails.

- **Supported** — State only what the evidence establishes, including relevant limits.
- **Contradicted** — Cite the incompatible fact and identify the decision to revisit.
- **Unverified** — Name the missing fact and the smallest check that could settle it. Say which observable result would change the decision.

Use one short table or a few bullets. Put the most consequential uncertainty first. If the claims hold, say so without inventing risks. Leave implementation, a broader design review, and any proposed external experiment for separate requests.
