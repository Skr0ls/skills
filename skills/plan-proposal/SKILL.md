---
name: plan-proposal
description: >-
  Present implementation options for approval or summarize an agreed design.
  Skip critical interviews, demand checks and implementation.
---

# Workflow

Keep the project unchanged. Only create a private presentation outside the project when useful. Never start implementation from approval of a plan.

1. Check the goal, constraints and relevant files. Resolve facts from evidence. Summarize an agreed design directly. Stay within scope. For one decision, stay on it.
2. Before asking and after each reply, identify which later decisions each answer changes or removes. Defer those. Group independent choices, highest impact first, usually two to five. Flag a blocked branch and continue with unaffected choices. Skip votes on safeguards, settled requirements and routine steps.
3. If a disputed assumption or conflict blocks the whole plan, test it with grill-me when available or show a counterexample yourself. Ask one question only if the answer changes the plan, then wait. For genuine trade-offs, use this proposal's numbered options even during grilling. Say which constraint each would relax and seek approval. Ask for a missing fact in plain text. Resume when clear.
4. Compare under equal conditions. Exclude designs violating hard requirements. Mark unknowns. Rank by the user's priorities and say what would change the ranking.
5. Ask and wait on owner-reserved choices. Otherwise, if a binding rule settles a choice, state it and why. Skip codes and confirmation for it. Preferences only guide recommendations. With fewer than two viable options, explain the constraint or check without codes. Otherwise use a neutral question. Give recommendation A's benefit and cost in at most two sentences. Show risks and assumptions. Give one to three realistic alternatives (B–D) with one sentence each on consequences. Never pad the list.
6. For each material failure, explain how each option prevents or contains it. State shared safeguards once. Give a concrete check with a trigger and observable result, including overlapping attempts when relevant. Flag unverified safeguards.

## Illustrate a decision

When a diagram clarifies a choice, use sequences for timing, flowcharts for routing, state diagrams for transitions or ER diagrams for ownership. Explain each outcome in words so the choice stands on its own.

Show **every viable option** on the same concrete input. Prefer one shared diagram with a common prefix and labeled branches (e.g. `alt 1A`, `else 1B`). Show the observable result of each branch. If that gets crowded, give each code its own small diagram with matching actors and order. Label any current behavior or hypothetical failure separately. Check the arrows and captions against the choices and update them together after a correction.

Use short text steps for simple sequences. Use inline Mermaid only if the chat can display it clearly or the user requests it. For complex comparisons in a local terminal, prefer a browser plan. For races, cancellation or late replies where order matters, prefer step-by-step playback. Never upload project data to a rendering service.

If a diagram is unreadable, restate the same choices and codes in chat, one short text trace per branch. Avoid repeating the failed format in the summary.

## Present the round

Before each round, check prior codes in this discussion, including earlier pages. Preserve codes and meanings for unchanged choices. For each new or revised question, use the next integer above the highest number ever shown, including retired numbers. Start at 1 only if none exist. Check for collisions before sending or rendering.

Use the user's language and requested format. Keep simple questions in chat unless the user wants a page. Chat-only means no files or browser launch. Otherwise choose the first supported mode. Keep each question, short coded options, recommendation and trade-off in chat with one reply hint.

Only for HTML, read the [rendering guide](references/rendering.md) before generating a page, fragment or copy. For diagrams or playback inside HTML, also read the [illustration formats](references/illustrations.md). Keep secrets and raw project data out.

1. **Inline.** Embed a fragment only if chat runs JavaScript. Never use a fragment in a terminal.
2. **Local.** On a desktop with permission, let the renderer open the page once. Never launch a browser separately. If the page was saved, always give the user one command to reopen its quoted path, even when automatic opening failed.
3. **Headless.** On SSH or when desktop access is uncertain, return the standalone page's printed absolute path as plain text. Skip browser launches, link schemes and transfer instructions.

If rendering fails, keep the same full codes in text (e.g. `2A` recommended, `2B` alternative). Invite custom answers by question number. Never retry a denied launch.

## Agree on a plan

- Explain once that users can select a card, write their own answer or skip each question. Ask them to send the drafted reply in chat. Copying sends nothing.
- Read `2 — retry once after confirmation` as the user's own choice for question 2. Keep the wording and any indented continuation lines together. Clarify material ambiguity before treating it as agreed.
- Interpret codes against the round actually shown, including older plans with different labels. In new rounds a bare number identifies only a question. An explicit "accept all" confirms the displayed recommendations. Never infer approval from a recommendation badge.
- Wait. Apply only explicit choices. Accept late replies to unchanged open options. For retired, conflicting, ambiguous or unknown codes, explain the mismatch and ask about that item only. Never transfer an old answer to a replacement. Keep other confirmed choices and unanswered items intact. Revisit only affected decisions.

# Output

End each open round with the choices awaiting approval. When the user stops, asks for a summary, or settles the decisions, give a compact technical design in chat. Keep a simple choice to a sentence.

- Identify the task and source revision when known. Express confirmed choices in words, including custom answers and later corrections. Separate required guarantees from the chosen mechanism and explain the decisive trade-off.
- For a complex flow, keep the useful diagram in editable form. Redraw it for the accepted path, including the relevant failure case. Check that the diagram and prose agree. Omit rejected branches, temporary page links, and option codes.
- List remaining blockers separately. Give the first safe implementation step and an observable check. The summary alone authorizes neither publication nor implementation.
