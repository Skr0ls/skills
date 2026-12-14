---
name: plan-proposal
description: >-
  Propose an implementation plan as a short set of decisions for approval,
  with expandable reasons and alternatives. Use for "propose a plan I can
  approve", "show me options before coding", or "/plan-proposal". Skip
  critical interviews about a proposed design, demand assessment, and
  requests to implement an already agreed plan.
---

# Workflow

Keep the project unchanged. Only create a private presentation outside the project when useful. Never start implementation from approval of a plan.

1. Read the goal, constraints, and relevant project files. Settle factual questions from evidence. Ask one blocking question only if the answer would change the entire proposal.
2. Cover the plan in one short round of independent decisions, usually two to five. Lead with the most consequential choice. Look beyond the obvious blocker for choices about scope, failure handling and verification that would still matter whichever way it goes. Hold back dependent choices. Omit settled requirements and routine steps.
3. Give each decision a stable positive number. State the proposed behavior in one short sentence. Keep material risks and assumptions visible. Under the disclosure, give a concrete reason and trade-off in at most two sentences. Offer one to three realistic alternatives, each with a consequence in one sentence. Never pad the list.

## Present the round

Use the user's language. Prefer an inline interactive view when the host can embed an HTML fragment. Otherwise link a standalone page if the user can open it. For text-only sessions, an explicit chat-only request, or unavailable tooling, give numbered recommendations in Markdown and offer details by number. Show any requested alternatives with their labels.

For either visual format, feed UTF-8 JSON on stdin to [render_plan.py](scripts/render_plan.py) using the bundled [template](assets/plan.html). Use Python 3.10+ and a fresh output path in a private temporary or host presentation directory. Keep secrets and raw project data out of the presentation.

```sh
python3 scripts/render_plan.py /path/to/new/round.html
```

Add `--fragment` for inline embedding. Run from the skill directory or use the script's absolute path. Pass plain text in this shape:

```json
{"title":"Import retries","items":[{"id":2,"proposal":"Reuse the submission ID for retries.","why":"This preserves intentional repeats but requires clients to retain the ID.","alternatives":["Deduplicate by file hash if identical submissions must always collapse."]}]}
```

Verify the output path, recommendations, numbers, and alternative order against the input. Embed once without repeating the list. For a standalone page, show only the numbered proposal headlines linked to their anchors such as `#p2` and one reply hint. Leave reasons and alternatives inside the page. If rendering fails, keep the same decisions in text.

## Agree on a plan

- Explain once that clicking a number or alternative drafts a reply locally. Ask the user to send the codes or respond in their own words. A number accepts that recommendation, `2A` selects its first alternative, and an explicit "accept all" confirms the displayed recommendations. Nothing else implies consent.
- Wait. Apply only explicit choices. Clarify conflicting or unknown codes. Acknowledge changes briefly, keep unanswered items open, and revisit only affected decisions. Never reuse a code for a changed choice. Give revised options a fresh decision number.

# Output

End each open round with the choices awaiting approval. When the user stops or all decisions are settled, summarize the agreed flow, remaining blockers, the first implementation step, and an observable check. Keep the summary in chat. Separate unconfirmed proposals from agreed work.
