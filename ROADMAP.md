# Portable Skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current mode · Maintenance

Maintain the [existing catalog](README.md#skill-catalog). Prioritize regressions, client compatibility, safe updates and accurate documentation. The research backlog has no scheduled experiments.

- Start with a concrete report from everyday use, a relevant client change or a recurring unmet need. A short [retro](skills/retro/SKILL.md) can capture what happened, what was expected and where a person had to intervene.
- Reproduce the problem with a minimal synthetic example. Fix the smallest responsible part and keep a regression check when practical. Use the experiment criteria below if the decision still depends on agent behavior.
- Track the decision and the evidence that would change it in the private GitHub Project. Keep raw session material private. Update this roadmap when the direction changes.

## What belongs in the public collection

Prioritize skills that improve how agents reason about engineering decisions. Before adding a skill, check all six criteria.

- The problem recurs in real engineering work.
- A concrete example shows where agents struggle.
- The approach works across technology stacks and repository layouts.
- The result improves measurably over a plain request on the same task.
- The benefit carries over to another model or agent.
- Existing tools and skills leave a specific gap.

For each candidate, collect a real request, a similar request it should skip, and a way to check the result. Compare against the closest existing skill before adding another entry to the catalog.

## When to run an experiment

Before proposing a trial, name the decision it could change. State what you will do if the hypothesis holds and what you will do if it fails. Pick the smallest case that can separate those outcomes and define what would count as a regression. If both outcomes lead to the same action, skip the trial.

Check prior results and recent field reports first. Reproduce a concrete failure with an automated test when possible. Use model trials for questions that still depend on agent behavior. Start with a small comparison and expand only when the extra evidence could change the decision.

Record the decision, evidence, limitations and a reason to reopen it in the project tracker. Stop once the decision is clear. Revisit it when real use exposes a new failure, the task changes or a relevant client or model change invalidates the evidence.

## Project context and documentation

When an agent misses a local rule, check whether a short, task-specific pointer in `AGENTS.md` helps it find the authoritative document. Check that unrelated tasks can skip the extra reading.

Keep essential rules in `AGENTS.md`. Use a focused guide when it helps someone make a recurring decision. Product principles define scope, architecture diagrams show current boundaries, and ADRs explain past decisions. Keep threat models separate from vulnerability reporting. Try [agents-md-writer](skills/agents-md-writer/SKILL.md), [docs-writer](skills/docs-writer/SKILL.md) and [docs-audit](skills/docs-audit/SKILL.md) together before introducing another documentation skill.

## Visual explanations

Keep explanations in [plan-proposal](skills/plan-proposal/SKILL.md) and [grill-me](skills/grill-me/SKILL.md) readable in the current client. Use short steps for simple sequences, inline Mermaid where supported and interactive playback when timing matters. Revisit the format when readers struggle with a real sequence. Compare accuracy and time with readers before adding another format. Explore video export only on explicit request.

## Human review throughout delivery

Keep requirements in the original work item. Let reviewers agree on the design and delivery order separately when either decision matters. Each PR should have a clear review question, a way to check the result and a safe stopping point. Use 300 changed lines and 10 files as a starting target. Above 500 lines or 15 files, look for a safe split. Let local conventions and cohesion guide the decision.

Verify the integrated outcome across PRs, including earlier decisions a later change could undo.

Use the [workflow recipes](docs/workflow.md) on real changes. Keep individual skills usable on their own, including optional [test-first development](skills/tdd/SKILL.md). Pause for test review when requested.

## Evaluation and distribution

Compare skill selection and task outcomes separately. Pair [synthetic regression cases](evals/code-review/README.md) with corrected controls and calibrated graders. Existing examples cover [changes to agreed behavior](evals/behavior-change/README.md) and [worker rollback](evals/compatibility-rollback/README.md).

Check [plugin packages](docs/publishing.md) and selective installation across clients. Test upgrades on both clean installations and locally edited copies.
