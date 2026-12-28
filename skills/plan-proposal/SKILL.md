---
name: plan-proposal
description: >-
  Present implementation options for approval or summarize an agreed design.
  Skip critical interviews, demand checks and implementation.
---

# Workflow

Keep the project unchanged. Only create a private presentation outside the project when useful. Never start implementation from approval of a plan.

1. Check the goal, constraints and relevant files. Resolve facts from evidence. For an agreed design, summarize actual choices directly. Ask one blocking question only if it changes the whole proposal.
2. Present two to five independent decisions when possible, highest impact first. Include scope, failure handling and verification choices that survive either answer to the main question. Defer dependent choices. Skip settled requirements and routine steps.
3. Compare under equal conditions. Exclude options violating hard requirements. Mark unknowns. Rank by the user's priorities and state what would change the ranking, such as a lower cost within the latency limit.
4. With fewer than two viable options, explain the constraint or blocking check in chat without choice codes. Otherwise use a stable positive number and neutral question per decision. Give recommendation A's benefit and cost in at most two sentences. Show risks and assumptions. Give one to three realistic alternatives (B–D) with one sentence each on consequences. Never pad the list.

## Illustrate a decision

When a diagram clarifies a choice, use sequences for timing, flowcharts for routing, state diagrams for transitions or ER diagrams for ownership. Explain each outcome in words so the choice stands on its own.

Show **every viable option** on the same concrete input. Prefer one shared diagram with a common prefix and labeled branches (e.g. `alt 1A`, `else 1B`). Show the observable result of each branch. If that gets crowded, give each code its own small diagram with matching actors and order. Label any current behavior or hypothetical failure separately. Check the arrows and captions against the choices and update them together after a correction.

Use short text steps for simple sequences. Use inline Mermaid only if the chat can display it clearly or the user requests it. For complex comparisons in a local terminal, prefer a browser plan. For races, cancellation or late replies where order matters, prefer step-by-step playback. Read the [HTML illustration formats](references/illustrations.md). Never upload project data to a rendering service.

If a diagram is unreadable, restate the same choices and codes in chat, one short text trace per branch. Avoid repeating the failed format in the summary.

## Present the round

Use the user's language and requested format. Keep simple questions in chat unless the user wants a page. Chat-only means no files or browser launch. Otherwise choose the first supported mode. Keep each question, short coded options, recommendation and trade-off in chat with one reply hint.

1. **Inline.** If the chat can run the plan's JavaScript, embed stdout from `--fragment` once. Skip browser launch and reopen instructions. Never use a fragment in a terminal.
2. **Local.** On a desktop with permission to open a browser, use `--open` without a path. Never launch a browser separately.
3. **Headless.** On SSH, a headless host or when desktop access is uncertain, use `--headless` for a standalone HTML page. Return the printed absolute path as plain text. Skip browser launches, link schemes and transfer instructions.

If rendering fails, keep the same full codes in text (e.g. `2A` recommended, `2B` alternative). Invite custom answers by question number.

### Render an interactive plan

For interactive HTML, read the [commands and JSON example](references/rendering.md). Feed UTF-8 JSON on stdin to [render_plan.py](scripts/render_plan.py) with its [template](assets/plan.html) using Python 3.10+. Keep secrets and raw project data out. Choose one command per round. Translate labels too. The renderer assigns codes in option order and adds a custom answer field per question.

Check the questions and option order before rendering. Verify the codes in the fragment or the printed absolute path for a saved page.

For a requested copy or attachment, use a new path without delivery flags. Each successful render removes unchanged managed pages older than seven days. Cleanup skips explicit paths, edited or replaced pages, and legacy pages without a verifiable file identity. Only run `python3 scripts/render_plan.py --clean` when explicitly asked to delete all managed pages, including recent ones across projects.

### Local browser only

- For a local page, show one command the user can run to reopen it. Quote the printed path without a `sandbox:` prefix or anchor. Use `open` on macOS, `xdg-open` on Linux, or `Invoke-Item -LiteralPath` in Windows PowerShell.
- Check stderr even on success. If the renderer reports `Plan saved, but the browser could not be opened.`, keep the page, give the choices in text and do not retry. If execution was denied before saving, give only the text choices.

## Agree on a plan

- Explain once that users can select a card, write their own answer or skip each question. Ask them to send the drafted reply in chat. Copying sends nothing.
- Read `2 — retry once after confirmation` as the user's own choice for question 2. Keep the wording and any indented continuation lines together. Clarify material ambiguity before treating it as agreed.
- Interpret codes against the round actually shown, including older plans with different labels. In new rounds a bare number identifies only a question. An explicit "accept all" confirms the displayed recommendations. Never infer approval from a recommendation badge.
- Wait. Apply only explicit choices. Clarify conflicting or unknown codes. Acknowledge changes briefly, keep unanswered items open, and revisit only affected decisions. Never reuse a code for a changed choice. Give revised options a fresh decision number.

# Output

End each open round with the choices awaiting approval. When the user stops, asks for a summary, or settles the decisions, give a compact technical design in chat. Keep a simple choice to a sentence.

- Identify the task and source revision when known. Express confirmed choices in words, including custom answers and later corrections. Separate required guarantees from the chosen mechanism and explain the decisive trade-off.
- For a complex flow, keep the useful diagram in editable form. Redraw it for the accepted path, including the relevant failure case. Check that the diagram and prose agree. Omit rejected branches, temporary page links, and option codes.
- List remaining blockers separately. Give the first safe implementation step and an observable check. The summary alone authorizes neither publication nor implementation.
