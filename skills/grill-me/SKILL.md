---
name: grill-me
description: >-
  Challenge a technical plan through focused questions before coding. Skip
  demand assessment, approval proposals and code review.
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

When timing or state matters, trace one concrete counterexample before asking. Label hypothetical steps. State the consequence and the transition the decision changes in plain language. Compare responses at that same step. Check the sequence against the known flow and update only the affected branch after a correction. Skip the diagram when a sentence suffices.

Keep the question, options, recommendation and downside in chat. Honor the requested format. Use a few short lines for simple sequences. For races, cancellation or late replies where order matters, prefer step-by-step playback paused at the risky step. In a terminal, show Mermaid source only on request.

### Deliver a complex visual

Chat-only means no files or browser launch. Otherwise choose the first supported mode for the visual.

1. **Inline.** Show compact Mermaid when chat renders it clearly. For playback, embed `--fragment` output once only if chat runs JavaScript. Never use a fragment in a terminal.
2. **Local.** On a desktop with permission to open a browser, use `--open` once. Reuse the printed path with `--update` for this interview. Let the viewer validate the file without reading its HTML into context. If missing or changed, stay in text unless the user requests a fresh page.
3. **Headless.** On SSH, a headless host or when desktop access is uncertain, use `--headless` for a standalone HTML snapshot. Return the printed absolute path as plain text. Skip browser launches, link schemes and transfer instructions.

Read the [examples and commands](references/playback.md). Check that every playback step has identical `states` keys. Pipe sanitized or synthetic UTF-8 JSON to the [interview viewer](scripts/show_interview.py) for local or headless delivery or the [playback renderer](scripts/render_playback.py) for inline HTML or an explicit copy. Never send diagrams to an external renderer.

If rendering fails or the user cannot read the visual, give short text steps with the same question and codes. Never retry a denied launch. Ask one question and wait.

## Finish

Stop when blockers and material risks are resolved, explicitly accepted, or deferred, or when the user ends the session. Avoid speculative questions once the next step is clear. If a blocker remains, including a deferred one, mark the affected work as blocked and identify what would unblock it.

# Output

Only when the discussion ends or the user requests a summary, give a concise **Decision Summary** using the [summary template](assets/decision-summary.md). Replace placeholders, omit empty sections, and separate settled decisions from proposals. Include the smallest concrete next step without executing it. For each material risk in the summary, give a concrete check with observable outcomes for both the threatened guarantee and a nearby valid case that must still work.

Offer to save the summary or keep it in chat unless the user already chose. Show the proposed path and the reason to save. Keep it in chat unless the user opts in.

On approval, write only the summary to the agreed project path. Prefer the project's decision directory, otherwise use `.ai/decisions/<topic>.md` with a kebab-case topic. Confirm the target before replacing an existing file. Preserve unrelated content and prior rationale. Exclude secrets and transcripts. Verify the saved decisions and open items against the conversation and report the path.
