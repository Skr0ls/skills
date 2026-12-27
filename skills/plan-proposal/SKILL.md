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

Use Mermaid when it clarifies a choice, even in text plans. Use sequences for timing, flowcharts for routing, state diagrams for transitions or ER diagrams for ownership.

Show **every viable option** on the same concrete input. Prefer one shared diagram with a common prefix and labeled branches (e.g. `alt 1A`, `else 1B`). Show the observable result of each branch. If that gets crowded, give each code its own small diagram with matching actors and order. Label any current behavior or hypothetical failure separately. Check the arrows and captions against the choices and update them together after a correction.

For chat, put the Mermaid fence(s) beside the question, or give one plain arrow trace per code if diagrams cannot display. Never upload project data to a rendering service.

For HTML diagrams or animation, read the [illustration formats](references/illustrations.md). Only animate on explicit request. Interactive cards alone do not request animation.

## Present the round

Use the user's language and requested format. Chat-only means text without files or browser launch. Otherwise choose the first supported format.

1. **Inline first.** If the chat can run the plan's JavaScript, use `--fragment` without a path. Embed the HTML from stdout once. Skip browser launch and reopen instructions.
2. **Local browser.** If inline interaction is unavailable (including static previews), use `--open` without a path on the user's desktop when permitted. The renderer manages the temporary page. Never launch a browser separately.
3. **File only.** Omit both flags for a requested file or a host-provided attachment. In remote, headless or uncertain environments, never use `--open`. Only share a file the user can access.
4. **Text.** If rendering or delivery is unavailable, show each question with the same full codes as the page (e.g. `2A` recommended, `2B` alternative). Mark the recommendation explicitly. Invite custom answers by question number.

### Render an interactive plan

Feed UTF-8 JSON on stdin to [render_plan.py](scripts/render_plan.py) using Python 3.10+ and the bundled [template](assets/plan.html). Keep secrets and raw project data out of the presentation. Choose one command per round.

```text
python3 scripts/render_plan.py --fragment
python3 scripts/render_plan.py --open
python3 scripts/render_plan.py /path/to/new/round.html
```

Run from the skill directory or use an absolute script path. Translate labels too. The renderer assigns codes in order and adds a custom answer field per question.

```json
{"title":"Import retries","labels":{"recommended":"Recommended","custom":"My own answer","copy":"Copy reply"},"items":[{"id":2,"question":"How should the server recognize a retry?","proposal":"Reuse the submission ID.","why":"Users can repeat an import intentionally, but clients must retain the ID.","alternatives":["Deduplicate by file hash if identical submissions must always collapse."]}]}
```

Check the questions and option order before rendering. Verify the codes in the fragment or the printed absolute path for a saved page. If rendering fails, switch to text.

Use an explicit new path only for a requested copy or host attachment. Each successful render removes unchanged managed pages older than seven days. Cleanup skips explicit paths, edited or replaced pages, and legacy pages without a verifiable file identity. Only run `python3 scripts/render_plan.py --clean` when explicitly asked to delete all managed pages, including recent ones across projects.

### Deliver a standalone page

- For a local page, show one command the user can run to reopen it. Quote the printed path without a `sandbox:` prefix or anchor. Use `open` on macOS, `xdg-open` on Linux, or `Invoke-Item -LiteralPath` in Windows PowerShell.
- Check stderr even on success. If the renderer reports `Plan saved, but the browser could not be opened.`, keep the page, give the choices in text and do not retry. If execution was denied before saving, give only the text choices.
- For a delivered page, give the numbered questions and one reply hint. Link individual anchors such as `#p2` only when the host supports them. Leave the options inside the page.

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
