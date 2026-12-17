---
name: plan-proposal
description: >-
  Propose an implementation plan as a short set of decisions for approval,
  with labeled recommendations and alternatives. Use for "propose a plan I can
  approve", "show me options before coding", or "/plan-proposal". Skip
  critical interviews about a proposed design, demand assessment, and
  requests to implement an already agreed plan.
---

# Workflow

Keep the project unchanged. Only create a private presentation outside the project when useful. Never start implementation from approval of a plan.

1. Read the goal, constraints, and relevant project files. Settle factual questions from evidence. Ask one blocking question only if the answer would change the entire proposal.
2. Cover the plan in one short round of independent decisions, usually two to five. Lead with the most consequential choice. Look beyond the obvious blocker for choices about scope, failure handling and verification that would still matter whichever way it goes. Hold back dependent choices. Omit settled requirements and routine steps.
3. Give each decision a stable positive number and a neutral question as its heading. Label the recommendation A and explain its benefit and cost in at most two sentences. Offer one to three distinct, realistic alternatives (B–D), each with a consequence in one sentence. Never pad the list. Keep material risks and assumptions visible.

## Present the round

Use the user's language. Respect explicit delivery preferences first. For chat only, use text without creating a file or launching a browser. Otherwise choose the first usable format based on this session's capabilities:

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

Run from the skill directory or use the script's absolute path. Translate all text including the label values into the user's language. The renderer assigns codes in order and adds a custom answer field to each question.

```json
{"title":"Import retries","labels":{"recommended":"Recommended","custom":"My own answer","copy":"Copy reply"},"items":[{"id":2,"question":"How should the server recognize a retry?","proposal":"Reuse the submission ID.","why":"Users can repeat an import intentionally, but clients must retain the ID.","alternatives":["Deduplicate by file hash if identical submissions must always collapse."]}]}
```

Check the questions and option order before rendering. Verify the codes in the fragment or the printed absolute path for a saved page. If rendering fails, switch to text.

Use an explicit new path only for a requested copy or host attachment. The renderer leaves explicit paths alone during cleanup. Each successful render removes managed temporary pages older than seven days. Only run `python3 scripts/render_plan.py --clean` when explicitly asked to delete all managed pages, including recent ones across projects.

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

End each open round with the choices awaiting approval. When the user stops or all decisions are settled, summarize the agreed flow, remaining blockers, the first implementation step, and an observable check. Keep the summary in chat. Separate unconfirmed proposals from agreed work.
