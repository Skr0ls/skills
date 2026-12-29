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

## Test one claim at a time

1. Pick the most consequential claim. What must be true for the proposed mechanism to deliver the promised outcome? Look for conflicting guarantees, unsupported assumptions and evidence that could change your assessment. Use [review dimensions](references/review-dimensions.md) for blind spots.
2. Try to disprove the claim with the smallest plausible counterexample that respects the constraints. Show the expected and actual outcomes at the point they diverge. Label hypothetical inputs. If two commitments conflict, name both and show why they cannot both hold in that case. State a demonstrated flaw directly. Never invent a failure or quiz the user on a fact you can verify.
3. **Ask only if the answer could change the assessment or the next decision.** Test this privately: which two plausible answers lead to different conclusions? If a flaw follows from the stated facts, explain the consequence and the minimum condition for a fix. Let the user respond. Do not ask them to prove the impossible, repeat the diagnosis or approve an obvious correction. A turn can end without a question.
4. When a real uncertainty remains, ask **one neutral question** about the missing constraint, evidence or priority and wait. Skip leading questions and solution menus. Give a recommendation with its cost when the user asks for advice or needs a decision. Honor a calling workflow's explicit question and presentation rules.
5. Test the reply and your own objection against the same case. If the reply changes a premise, explain what changed and withdraw or narrow the objection. If it still fails, show the remaining gap directly. Vary one condition only when useful. Accept a sound answer or an informed trade-off. Never count silence or your own suggestion as agreement.
6. Close the branch once the claim holds within scope, the risk is accepted, or only a specific check remains. Mark unverified claims as open. Continue only for another material risk. Leave routine implementation choices alone. If the plan already holds, say why and stop.

Honor requests to skip, delegate a choice, revisit, summarize, or stop. Mark skipped items as open or deferred. Label delegated decisions and explain the choice. A changed answer reopens only decisions that depended on it.

## Show the risky step

When timing or state matters, trace the events up to the disputed step. Check the sequence against the known flow and update only the affected branch after a correction. Skip the diagram when a sentence suffices.

Keep the challenge and any question in chat, including any advice and its downside. Honor the requested format. Use a few short lines for simple sequences. For races, cancellation or late replies where order matters, prefer step-by-step playback paused at the risky step. In a terminal, show Mermaid source only on request.

Chat-only means no files or browser launch. Prefer inline Mermaid when chat renders it clearly. Never send diagrams to an external renderer.

Only for playback or an HTML page, read the [viewer guide](references/playback.md). Use sanitized or synthetic data. Embed playback only in a chat that runs JavaScript. Otherwise, on a desktop with permission, open once and reuse this interview's page. On SSH or when desktop access is uncertain, return a standalone snapshot's printed absolute path as plain text without launching a browser.

If rendering fails or the user cannot read the visual, give short text steps with the same question and any existing codes. Never retry a denied launch.

## Finish

Stop when blockers and material risks are resolved, explicitly accepted, or deferred, or when the user ends the session. Avoid speculative questions once the next step is clear. If a blocker remains, including a deferred one, mark the affected work as blocked and identify what would unblock it.

# Output

Only when the discussion ends or the user requests a summary, give a concise **Decision Summary** using the [summary template](assets/decision-summary.md). Replace placeholders, omit empty sections, and separate settled decisions from proposals. Include the smallest concrete next step without executing it. For each material risk in the summary, give a concrete check with observable outcomes for both the threatened guarantee and a nearby valid case that must still work.

Offer to save the summary or keep it in chat unless the user already chose. Show the proposed path and the reason to save. Keep it in chat unless the user opts in.

On approval, write only the summary to the agreed project path. Prefer the project's decision directory, otherwise use `.ai/decisions/<topic>.md` with a kebab-case topic. Confirm the target before replacing an existing file. Preserve unrelated content and prior rationale. Exclude secrets and transcripts. Verify the saved decisions and open items against the conversation and report the path.
