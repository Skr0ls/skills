---
name: grill-me
description: >-
  Stress-test a proposed plan, architecture, feature spec, or implementation idea through
  focused questions. Use for "grill me", "/grill-me", or any request for a critical
  review of a plan before implementation. Skip requests to propose a plan for approval,
  assess demand, review existing code, or implement a change without design review.
---

# Workflow

## Ground the discussion

- Keep the review read-only. Do not write implementation code, edit source files, or start building after the review.
- Read the proposal and relevant project constraints first. Trace the affected flow through existing interfaces, tests, and conventions. Resolve factual questions from those sources. If no project is available, work from the supplied plan and label assumptions.
- When resuming, read the selected decision summary. Check its assumptions against current evidence. Keep settled decisions unless new facts or a changed goal invalidate them. Start with the highest-impact unresolved or invalidated choice.
- Identify the intended outcome, the smallest useful scope, and the decision that shapes the most downstream work. If the goal itself is missing, start there.

## Follow one branch at a time

1. Pick the most consequential open decision. Start with blockers, then costly or hard-to-reverse risks. Use [review dimensions](references/review-dimensions.md) to check for blind spots. Leave routine, reversible details to project conventions.
2. Describe a concrete scenario, its consequence, and the choice it exposes. Give a recommendation with its reasoning and main downside for **every** question. Distinguish evidence from a hypothetical failure.
3. Ask **one question per turn** by default. Group up to three closely related questions only if none depends on another answer. Prefer native interactive questions when available. Otherwise ask in chat. Offer two to four meaningful options when useful, mark the recommendation, and allow a free answer. Use open questions when choices would be artificial.
4. **Wait for the answer.** A default, silence, or a recommendation is never agreement. Track the decision and rationale, discard irrelevant branches, and reassess what matters next.
5. Challenge a risky answer with a specific counterexample and a safer alternative. Respect an informed choice and record the accepted risk. If answers conflict, explain the conflict and resolve it before relying on either answer.

Honor requests to skip, delegate a choice, revisit, summarize, or stop. Mark skipped items as open or deferred. Label delegated decisions and explain the choice. A changed answer reopens only decisions that depended on it.

## Show the risky step

When the question turns on message order or a state transition, default to a small Mermaid `sequenceDiagram` or `stateDiagram-v2` in chat before asking. Use plain arrows if the host cannot display it. Trace one concrete counterexample, label hypothetical steps, and point to the exact transition the answer would change. If comparing responses, show their consequences at the same step. Check the arrows against the known flow. Update only the affected branch after a correction. Skip the diagram when a sentence suffices. Never send it to an external renderer.

### Optional interactive playback

Only when the user asks for animation or interactive playback, pipe UTF-8 JSON to the bundled [renderer](scripts/render_playback.py) with its [template](assets/playback.html). Use `python3 scripts/render_playback.py --fragment` from the skill directory (Python 3.10+). Embed stdout once if the chat runs JavaScript. For an explicitly requested HTML copy, replace `--fragment` with a new private HTML path outside the project. Otherwise stay in chat. Fall back to Mermaid or arrows if playback is unavailable.

```json
{"title":"What does cancellation change?","steps":[{"event":"Cancel request 7","from":"Client","to":"Worker","states":{"Latest ID":"7","Active ID":"None"}},{"event":"Result 7 arrives","from":"Worker","to":"Client","states":{"Latest ID":"Shown","Active ID":"Ignored"},"pause":true}]}
```

Give the state **after** each event, with the same named columns throughout. Use one column for a single failure trace. Include both endpoints or neither. Set `pause` at the risky step. Translate the title, steps and optional `labels` (`previous`, `play`, `pause`, `next`, `step`, `speed`). Keep inputs synthetic or sanitized. Ask the same single question in chat and wait.

## Finish

Stop when blockers and material risks are resolved, explicitly accepted, or deferred, or when the user ends the session. Avoid speculative questions once the next step is clear. If a blocker remains, including a deferred one, mark the affected work as blocked and identify what would unblock it.

# Output

Only when the discussion ends or the user requests a summary, give a concise **Decision Summary** using the [summary template](assets/decision-summary.md). Replace placeholders, omit empty sections, and separate settled decisions from proposals. Include the smallest concrete next step without executing it. For each material risk in the summary, give a concrete check with observable outcomes for both the threatened guarantee and a nearby valid case that must still work.

Offer to save the summary or keep it in chat unless the user already chose. Show the proposed path and the reason to save. Keep it in chat unless the user opts in.

On approval, write only the summary to the agreed project path. Prefer the project's decision directory, otherwise use `.ai/decisions/<topic>.md` with a kebab-case topic. Confirm the target before replacing an existing file. Preserve unrelated content and prior rationale. Exclude secrets and transcripts. Verify the saved decisions and open items against the conversation and report the path.
