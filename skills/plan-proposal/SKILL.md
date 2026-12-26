---
name: plan-proposal
description: >-
  Propose an implementation plan as a short set of decisions for approval,
  with labeled recommendations and alternatives. Use for "propose a plan I can
  approve", "show me options before coding", "summarize the design we
  just agreed on", or "/plan-proposal". Skip
  critical interviews about a proposed design, demand assessment, and
  requests to implement an already agreed plan.
---

# Workflow

Keep the project unchanged. Only create a private presentation outside the project when useful. Never start implementation from approval of a plan.

1. Read the goal, constraints, and relevant project files. Settle factual questions from evidence. For an agreed design summary, go straight to the output using the actual choices. Ask one blocking question only if the answer would change the entire proposal.
2. Cover the plan in one short round of independent decisions, usually two to five. Lead with the most consequential choice. Look beyond the obvious blocker for choices about scope, failure handling and verification that would still matter whichever way it goes. Hold back dependent choices. Omit settled requirements and routine steps.
3. Compare options under the same conditions. Exclude any option that already violates a hard requirement. Mark missing evidence as unknown. Rank viable options by the user's priorities. If the choice could change, explain what would beat the recommendation under those same priorities (e.g. cost less than the current pick while meeting the latency limit).
4. If fewer than two viable options remain, explain the constraint or blocking check in chat without offering a coded choice. Otherwise give each decision a stable positive number and a neutral question as its heading. Label the recommendation A and explain its benefit and cost in at most two sentences. Keep material risks and assumptions visible. Offer one to three distinct, realistic alternatives (B–D), each with a consequence in one sentence. Never pad the list.

## Illustrate a decision

Default to Mermaid whenever a diagram clarifies the choice, including in a text plan. Skip diagrams for obvious choices. Use a sequence for timing, a flowchart for routing, a state diagram for transitions or an ER diagram for ownership.

Show **every viable option** on the same concrete input. Prefer one shared diagram with a common prefix and labeled branches (e.g. `alt 1A`, `else 1B`). Show the observable result of each branch. If that gets crowded, give each code its own small diagram with matching actors and order. Label any current behavior or hypothetical failure separately. Check the arrows and captions against the choices and update them together after a correction.

For chat, put the Mermaid fence(s) beside the question, or give one plain arrow trace per code if diagrams cannot display. Never upload project data to a rendering service.

### Optional interactive playback

Only when the user explicitly asks for animation or interactive playback, replace the diagram on that question with `playback`. Interactive decision cards alone do not request animation. Use the same delivery rules below. The plan renderer embeds the [player](scripts/render_playback.py) and [template](assets/playback.html) locally. If unavailable, keep the comparison in Mermaid or arrows.

```json
{"playback":{"title":"Timeout after the server accepted the import","steps":[{"event":"Submit import","from":"Client","to":"Service","states":{"1A":"Waiting","1B":"Waiting"}},{"event":"Timeout","states":{"1A":"Retry using the same ID","1B":"Wait for user confirmation"},"pause":true}]}}
```

Give the state **after** each shared event for exactly the full codes on the question. Include `from` and `to` together only for shared messages. Set `pause` where outcomes diverge. Translate the title, steps and optional `playback.labels` (`previous`, `play`, `pause`, `next`, `step`, `speed`). Playback never selects an answer. Pass plain JSON directly to the plan CLI. Leave HTML, styles and behavior to the renderer. Do not patch its output.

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

For one shared diagram, add these fields to the item. For separate diagrams, use `diagrams` instead, keyed by every full code, each with its own `mermaid` and `caption`. Use only plain diagram source you composed and checked, without external resources, links, markup, styles, or directives.

```json
{"caption":"1A retries immediately. 1B waits for confirmation.","mermaid":"sequenceDiagram\n  Client->>API: Import\n  API--xClient: Reply lost\n  alt 1A\n    Client->>API: Retry same ID\n    API-->>Client: Original result\n  else 1B\n    Note over Client: Wait for confirmation\n  end"}
```

Add `--mermaid` to the chosen command when a trusted local `mmdc` is available and permitted. This embeds a self-contained SVG image. Otherwise the page shows the caption and escaped source. Keep that fallback on a diagram warning. Never install a renderer for a plan.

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
