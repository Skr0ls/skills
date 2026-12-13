---
name: adr-writer
description: >-
  Write an Architecture Decision Record (ADR) for one accepted architectural
  decision. Use when asked to document why a design was chosen or turn an
  agreed decision from a discussion, issue, or design note into an ADR.
  Skip requests to choose between options, challenge a proposal, summarize
  a whole meeting, or implement the decision.
---

# Workflow

## Establish the decision

- Identify the chosen approach, its scope, and the constraint or trade-off that drove the choice. Use the user's explicit agreement or a recorded decision. Code can establish current behavior but cannot establish intent or approval.
- Apply later corrections to the affected parts only. Keep proposals and deferred details separate. If the choice, scope, or rationale is missing or disputed, ask one focused question before writing. Never settle an open design question on the author's behalf.

## Fit the project

1. Check the relevant documentation rules, ADR index, template, and nearby records. Follow the project's location, language, naming, numbering, status vocabulary, and structure. If no convention exists, use `docs/adr/NNNN-<short-decision>.md`, starting at `0001`.
2. Look for an existing record of the same decision. If it already covers the request, return its path and flag any gap. For a replacement, link the earlier ADR and specify exactly what changes and what still applies. Preserve the historical rationale.
3. If records are numbered, follow the local sequence and check for ID collisions. Create new files exclusively. If the target is taken, recheck the directory before choosing a new name.

## Write for a future maintainer

Use the project template when available. Otherwise use a title that states the choice, its status, and these sections.

- **Context** — Explain the problem and constraints at the time of the decision.
- **Decision** — State what was chosen, where it applies, and why the deciding constraint favored it. Distinguish acceptance from rollout.
- **Alternatives** — Include only options actually considered and documented reasons for passing them over. Omit unsupported details.
- **Consequences** — Explain the concrete benefit and cost or limitation. Distinguish expected effects from measured outcomes.

Link relevant sources where available. Never invent dates, participants, metrics, or rejection reasons. Omit unknown optional fields. Ask for missing required facts before saving.

# Output

- For a draft or unclear write intent, return the Markdown in chat with a suggested path.
- When asked to create a project ADR, save the record and report its path. Update a manual index only if project rules require it. Change an older record's status or backlink only when explicitly requested. Leave code and unrelated files untouched.

Check the decision and rationale against the sources, verify local links and numbering, and review any file changes. Report unresolved gaps or required follow-up without claiming the decision has been implemented.
