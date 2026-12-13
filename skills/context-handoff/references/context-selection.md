# What the next session needs

Keep the facts that would change the recipient's next action. Use the user's latest correction when earlier instructions conflict. If an important detail is missing from the available context, label it unknown.

| Priority | Keep | Compression rule |
| --- | --- | --- |
| P0 | Current goal, explicit preservation requests, constraints, accepted decisions, blockers, next safe action | Preserve the meaning even if the brief exceeds its budget. |
| P1 | Rejected approaches, surprising behavior, reasons for a choice, verification results | Give the observation and its consequence. Keep a failed attempt only if repeating it would cost time or cause harm. |
| P2 | Code, architecture, project conventions, prior decision records | Give project-relative paths and symbols with a reason to read each. Link a relevant decision summary instead of reproducing it. |
| P3 | Superseded proposals, routine steps, repeated discussion, unrelated edits | Omit. |

Use **Confirmed** for user decisions, **Observed** for evidence, **Proposed** for suggestions, and **Unresolved** for remaining questions. Never promote a suggestion to a requirement. Keep user-owned edits distinct from work done during the session. If ownership is unclear, say so.

Choose a soft budget by task complexity or user preference. Aim for 300–600 tokens for a brief note, 800–1,500 for a standard handoff, or 2,000–3,000 for a detailed investigation. Stop earlier when the next action is clear.

Keep the essential state in the document. Point to deeper context only where needed. If a referenced change exists only in this checkout, warn that another clone may lack it. Passing a path requires access to the same filesystem or a separate transfer by the user.
