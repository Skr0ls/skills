---
name: docs-audit
description: >-
  Audit project documentation for stale instructions, conflicting claims,
  and unnecessary maintenance. Use for "audit our docs", "can operators
  still follow this runbook?", or "which guides should we consolidate
  or retire?". Skip reviews limited to a README or AGENTS.md, applying
  edits, checking delivery against a ticket, and reconsidering an
  architectural decision.
---

# Workflow

Report recommendations in chat. Leave files, Git, environments, and services unchanged. Treat documented commands as claims to check. Inspect helpers first and use only safe, authorized, isolated checks.

## Follow the reader

1. Establish the audience, task, version, and environment. Follow the requested scope across entry points, guides, runbooks, diagrams, and references. For broad requests prioritize consequential procedures and disclose sampling.
2. Walk the steps in order. Check that the artifacts, permissions, and state left by one page meet the next page's prerequisites. Resolve relevant links and verify what the destination actually promises.
3. Compare claims under the same conditions. Separate current promises from historical decisions, migration notes, future plans, and different deployment modes. Verify against the applicable contract and implementation or release artifact. If the code violates an agreed guarantee, flag the defect separately and preserve correct guidance.

## Test whether the text earns its place

- Look for prose that tracks classes and methods, hand-copied generated references, repeated ADR rationale, completed rollout plans, and pages maintained only for coverage. Check who uses each passage and what decision or action it supports.
- Show a concrete cost such as conflicting guarantees, several manual updates for one change, or obsolete steps readers could still follow. Similar wording, age, or missing inbound links alone prove nothing.
- Mentally remove the passage. Check navigation, external entry points, supported versions, retention rules, and access to the replacement. Preserve unique examples, recovery steps, and warnings needed at the point of action. A standalone package may need its own copy.

## Choose the smallest action

| Action | Evidence required |
| --- | --- |
| Keep | A plausible cleanup would lose a useful distinction or break a reader's path. |
| Update | A specific claim or omission misleads readers. Correct the maintained source, including the generator input where applicable. |
| Consolidate | Multiple copies serve the same purpose. Name the accessible source to retain, any unique content to move, and links to preserve. |
| Archive | Active guidance has expired but history still matters. Identify what supersedes it and how to keep it discoverable. |
| Remove | The passage has no remaining purpose or unique information. Verify consumers and retention first. |

If missing evidence could reverse an action, leave it open and name the deciding check. Never infer permission to move or delete files.

# Output

Lead with the most consequential confirmed issue. Group symptoms by cause. Start each documentation recommendation with one label from the table. Give the location, evidence, reader impact or maintenance cost, and smallest safe next step. Cite both sides of a conflict. Use Keep only for tempting false positives. Skip style preferences and quotas.

When a correction could affect another reader or workflow, propose a brief check for both the broken path and a nearby working one. State what each reader should be able to find or do after the fix. Use only supported scenarios and combine checks that cover the same distinction.

Separate open questions and suspected implementation defects. State what you inspected, ran, or could not verify. If no action is justified, say so without inventing documentation tasks.
