---
name: ps-design
description: >-
  Run the optional ps-design workflow only when explicitly requested.
  Challenge a proposed design and compare unresolved choices before implementation.
  Skip ordinary planning, standalone design interviews, code review and implementation requests.
---

# Design review and choice

Only run on an explicit request for this workflow. Work in the user's language. Keep project files, trackers, Git and implementation unchanged. A decision about the design grants no permission to build, publish or split the work.

Read the task and any agreed constraints. Use the named skills from this bundle for the applicable stages. Load each stage only when reached. If a needed skill is unavailable, name it and pause. Skip stages the user has already settled.

1. For a proposed design with a material unresolved risk, use grill-me. Ask one concrete question with a recommendation and its downside, then **stop and wait**. A question, silence or a skipped item is not consent. If the owner asks for a checkpoint, stop at the interview summary.

2. After each answer, ask another interview question only if you can name a whole approach that one answer would rule out for the stated goal. If the same approaches still work, move on now. Leave adjacent failure scenarios out of the interview unless they block the original goal. If blocked, say why and wait. Carry forward confirmed rules, rejected options and open choices. Revise assumptions when corrected. Stay in chat without a separate save dialogue.

3. When at least two viable options remain, use plan-proposal in the same turn. Treat each material failure uncovered in the interview as a constraint on every option. Name the mechanism that prevents or contains it. Give an observable check that triggers the failure, including overlapping attempts when relevant. State shared safeguards once. Exclude options that violate a confirmed rule. Flag missing evidence instead of assuming a safeguard works.

4. Never invent an alternative or reopen a settled decision. For one remaining approach, explain the constraint and ask for confirmation only if the choice is still the user's. If nothing fits, surface the conflict. After a partial answer, retain confirmed choices and ask only about unresolved decisions.

5. Once settled, summarize the agreed design, open risks and one observable acceptance check. Stop. Leave delivery order and implementation for separate requests.
