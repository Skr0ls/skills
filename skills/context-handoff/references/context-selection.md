# What the next session needs

Optimize for the next correct action. Keep facts that affect what the recipient should do, verify, or leave untouched. Use the user's latest correction when earlier instructions conflict. Label missing information as unknown when it matters.

| Priority | Keep | Compression rule |
| --- | --- | --- |
| P0 | Current goal, explicit preservation requests, constraints, accepted decisions, blockers, next safe action | Preserve the meaning even if the brief exceeds its budget. |
| P1 | Rejected approaches, surprising behavior, reasons for a choice, verification results | Report the check, result, and remaining uncertainty. Keep reproduction details only when needed to continue or avoid repeating a costly mistake. |
| P2 | Code, architecture, project conventions, prior decision records | Point to the exact file and, when useful, the symbol or helper. Give a reason to open it. Link existing decisions and avoid retelling implementation details. |
| P3 | Superseded proposals, routine steps, repeated discussion, unrelated edits | Omit. |

Use **Confirmed** for explicit decisions, **Observed** for evidence, **Inferred** for your interpretation, **Proposed** for suggestions and **Unresolved** for open questions. Cite the source of a disputed requirement. Preserve competing readings and the check or decision needed to distinguish them. Never promote a guess to a requirement.

## Select paths by purpose

- Name the files the recipient needs to open first, even if they are unchanged or missing from a truncated status list.
- Collapse supporting changes with the same purpose into one directory entry. Keep individual paths when different files require different actions.
- Separate pre-existing edits that could be overwritten from this task's changes. If a file contains both, identify the affected section. Git status alone cannot establish ownership. Mark uncertain ownership explicitly.
- Include a test fixture's flags, paths, or data only if the next action depends on reproducing that scenario. Leave instructions for grading the handoff outside the document.

## Size and portability

Choose a soft budget by task complexity or user preference. Aim for 300–600 tokens for a brief note, 800–1,500 for a standard handoff, or 2,000–3,000 for a detailed investigation. Stop earlier when the next action is clear.

Keep the essential state in the document. Point to deeper context only where needed. If a referenced change exists only in this checkout, warn that another clone may lack it. Passing a path requires access to the same filesystem or a separate transfer by the user.
