---
name: ps-design
description: >-
  Challenge a design and compare viable options before coding.
  Only when the user explicitly requests ps-design.
argument-hint: "[feature or proposal]"
disable-model-invocation: true
---

# Design review and choice

Only run on an explicit request for this workflow. Work in the user's language. Keep project files, trackers, Git and implementation unchanged. A decision about the design grants no permission to build, publish or split the work.

Read the goal, agreed constraints and project evidence. Resolve facts yourself. Before asking, map the open decisions privately. For each, identify which later choices would disappear or materially change depending on the answer. Recheck those dependencies after each reply. Load only the skills needed from this bundle. If a required skill is unavailable, name it and pause.

## Decide what needs the user

- **Proceed without a vote.** Keep settled choices. For routine details or a single reasonable approach, briefly explain the recommendation, its limit and any assumption, then continue. Respect decisions the user reserved for approval. If nothing fits, surface the conflict.
- **Default to plan-proposal.** Group independent decisions the user can make now. Compare credible approaches that meet the same requirements. If a missing constraint affects only one branch, include it as a decision alongside the unaffected choices. Hold back only its dependent follow-ups. A preference between mechanisms or an adjacent risk is no reason to interview.
- **Use grill-me when a missing or disputed guarantee blocks the whole next step.** Identify a credible approach one answer would rule out. Ask one question about the required outcome or acceptable risk, recommend an answer with its downside, then **stop and wait**. Return to comparison as soon as the blocker clears.

For each material failure, explain how each option prevents or contains it. State shared safeguards once. Give an observable check that triggers the failure, including overlapping attempts when relevant. Flag missing evidence instead of assuming a safeguard works.

After each reply, revisit only affected decisions. Carry forward confirmed rules, rejected options and unanswered choices. Answer clarifications directly. A question, silence or a skipped item is never consent. Honor a requested checkpoint. Once settled, summarize the agreed design, open risks and one observable acceptance check in chat. Stop without a save prompt, delivery plan or implementation.

## Present the decision

Keep one interface throughout. Honor chat-only requests without files. Use text for simple questions unless the user wants a page. For interactive choices, including a blocker with real alternatives, use plan-proposal's cards, numbering and custom replies. During an interview use its renderer only and still wait for the answer. Keep question codes, recommendations and trade-offs in chat. Never manufacture cards for an open question.

Carry display preferences across stages. Use **Inline** in a compatible chat, **Local** for a permitted desktop browser or **Headless** for SSH or uncertain desktop access. In Headless mode return the absolute HTML path without opening a browser or suggesting transfers. Use one page per new round to protect drafts. Refer back to existing codes for clarifications and partial replies. Never open a second viewer for the same decision. If a diagram is unreadable, restate the pending question in text with unchanged codes and wait.
