# Portable Skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current collection

See the [README](README.md) for available skills and usage examples.

The [authoring tools](README.md#add-a-skill) create a skill from a template and validate the collection. Keep stack-specific guidance in the projects that need it. Check existing skills before filling a concrete gap.

Early feedback highlights four useful outcomes. `plan-proposal` made alternatives easier to discuss, `overengineering-audit` challenged unnecessary complexity, `code-review` made reviews more systematic, and `context-handoff` helped resume work in a fresh session.

## What belongs in the public collection

Prioritize skills that improve how agents reason about engineering decisions. Before adding a skill, check all six criteria.

- The problem recurs in real engineering work.
- A concrete example shows where agents struggle.
- The approach works across technology stacks and repository layouts.
- The result improves measurably over a plain request on the same task.
- The benefit carries over to another model or agent.
- Existing tools and skills leave a specific gap.

For each candidate, collect a real request, a similar request it should skip, and a way to check the result. Compare against the closest existing skill before adding another entry to the catalog.

## Human review throughout delivery

Keep the outcome and acceptance criteria in the original work item, whether it lives in an issue tracker, a spec, or a conversation. Start without technical details when the outcome is already clear. Record agreed design and delivery decisions where the intended readers can access them, respecting ownership and visibility. Keep mandatory constraints distinguishable from replaceable implementation choices.

Use [task-decomposition](docs/examples.md#try-task-decomposition) once the direction is agreed. Let the reviewer approve the solution and the delivery order separately when either decision matters. Skip redundant planning for a small fix. A single work item can span several PRs, and several tasks can share one PR. Create child tickets only for independently tracked outcomes.

The smallest useful PR has a clear review question, an observable check, and a safe stopping point after merge. Keep behavior and its tests together. Try a target of 300 changed lines and 10 files, reconsidering the split above 500 lines or 15 files. Local conventions take precedence. Calibrate these guidelines against real review effort, including small changes with high risk.

Keep [TDD](docs/examples.md#try-tdd) optional. Use it when the user, agreed task, or project rules call for test-first work. Either way, check the changed behavior and review the code and tests together.

At delivery, use [implementation-verification](docs/examples.md#try-implementation-verification) to compare the integrated result with the applicable requirements and flag stale guidance. When asked to update it, use [docs-writer](docs/examples.md#try-docs-writer) for the affected readers. Preserve historical rationale in ADRs and record a successor only when a lasting decision changes.

## Documentation and guides

- **Domain language.** Use [domain-glossary](docs/examples.md#try-domain-glossary) when teams use the same word differently or disagree about synonyms. Resolve ambiguity with a domain expert before recording a disputed meaning.
- **Workflow guide.** Try the [workflow recipes](docs/workflow.md) on real changes. Check whether readers can skip unnecessary steps, identify the next human decision, and verify the outcome without running every skill.
- **Documentation scope.** Capture knowledge readers would struggle to recover from code, such as a business exception, a cross-service failure path, or a recovery procedure. Prefer an existing guide, a short example, a decision table, or a diagram. Keep generated reference material in its existing source.

## Deferred candidates

| Skill | When to revisit |
| --- | --- |
| [`implement-task`](experimental/implement-task.md) | Experimental and unstable. Revisit if implementers across models repeatedly miss a required guarantee or silently change agreed behavior despite the [delegation prompt](docs/workflow.md#decide-what-can-ship-separately). |
| `release-readiness` | Use the project's release checklist and [implementation-verification](skills/implementation-verification/SKILL.md) to check the exact candidate. Revisit if real releases repeatedly miss blockers across build artifacts, rollout order or recovery despite these checks. |
| `reproduction-first` | Ask [root-cause-analysis](docs/examples.md#try-root-cause-analysis) for a reproducer alone. Revisit if other developers repeatedly cannot replay the supplied steps from a clean start. |
| `debug-instrumentation` | Use [root-cause-analysis](docs/examples.md#try-root-cause-analysis) for local traces. Revisit if real failures repeatedly require temporary source edits beyond a debugger or one-shot wrapper. |
| `scope-creep-audit` | Use [implementation-verification](docs/examples.md#try-implementation-verification) for changes beyond the agreement. Revisit if real PRs repeatedly hide unrequested behavior or reviewers flag necessary supporting changes as extra work. |
| `solution-comparison` | Use [plan-proposal](skills/plan-proposal/SKILL.md) to compare options for approval. Revisit if real decisions repeatedly turn on inconsistent criteria or missing evidence and a standalone comparison improves the choice. |
| `pr-description`, `release-notes`, `changelog-writer` | Keep project-specific templates and automation local. Revisit when several projects share a recurring gap in PR summaries, upgrade guidance, or change history. |
| `context-budget` | When we can measure both context savings and missed evidence across agents. |
| `commit-message` | When drafting messages for staged changes needs a workflow beyond [commit-split](docs/examples.md#try-commit-split). |
| `convention-check` | When [code-review](docs/examples.md#try-code-review) repeatedly misses explicit project conventions. |
| `design-brief` | When fresh implementers repeatedly fail to recover agreed decisions across sources, even with an accessible plan and handoff. |
| `docs-impact-analysis` | When tracing which instructions a change affects requires more than the checks in `implementation-verification`, `docs-audit`, and `docs-writer`. |
| `runbook-writer` | When repeated operational tasks need dedicated checks for prerequisites, recovery, escalation, and safe rehearsal. |

## Field checks

- Try [domain-glossary](docs/examples.md#try-domain-glossary) with two teams that share a term. Check that a correction in one context preserves the other team's usage and that an internal alias never becomes an agreed name on its own.
- Try [docs-writer](docs/examples.md#try-docs-writer) on a changed user procedure and an internal refactor. Verify that a reader can follow the revised example and that the refactor produces no documentation churn.
- Check [docs-audit](docs/examples.md#try-docs-audit) on separately distributed guides. Verify that consolidation preserves offline instructions, version-specific examples, and warnings readers need at the point of action.
- Compare [plan-proposal](docs/examples.md#try-plan-proposal) and [grill-me](docs/examples.md#try-grill-me) on the same retry scenario. Check whether a Mermaid diagram helps a reviewer spot the risky step and whether the plain text fallback remains clear.
- Check [code-review](docs/examples.md#try-code-review) and [commit-split](docs/examples.md#try-commit-split) on mixed changes and a large cohesive patch. Compare suggested PR boundaries with the actual review effort.
- Verify one work item across several PRs with [implementation-verification](docs/examples.md#try-implementation-verification). Include a reverted change and a mismatch between components that pass in isolation.
- Try [decision-reassessment](docs/examples.md#try-decision-reassessment) on an existing ADR with new measurements. Check whether it preserves unaffected decisions.
- Test [dependency-boundary-audit](docs/examples.md#try-dependency-boundary-audit) on a project with architecture tests. Check whether it finds unscanned dependencies, honors exceptions, and avoids duplicating effective checks.
- Compare [backward-compatibility-audit](docs/examples.md#try-backward-compatibility-audit) on a real release with the predictions from [change-impact-analysis](skills/change-impact-analysis/SKILL.md). Replay an unchanged client and check for silent changes in defaults. Record which upgrade and rollback paths were actually tested.
- Try [work-item-writer](docs/examples.md#try-work-item-writer) in projects with different trackers. Start from acceptance criteria alone, then add a design after another contributor has started work. Check destination discovery, handling of conflicts, preservation of unrelated edits, and verification after a write.
- Try [assumption-check](docs/examples.md#try-assumption-check) on a real integration decision. Compare with a plain request. Check whether the agent distinguishes client tests from provider guarantees and changes its conclusion when given new evidence.
- Try [behavior-specification](docs/examples.md#try-behavior-specification) on overlapping business rules. Change one decision and verify that the agent updates only the affected cases and carries the agreed examples into a test-first task without inventing policy.
- Try [review-triage](docs/examples.md#try-review-triage) on a PR with several revisions. Compare its verdicts with a maintainer's assessment. Check that it distinguishes stale comments from unsupported claims and rejects risky fixes even when the defect is real.
- Try [tdd](docs/examples.md#try-tdd) on a real business rule selected by project instructions. Verify that each new behavior fails for the expected reason before its fix and that requested review pauses occur before production edits. A passing final suite alone cannot establish the sequence.
- Compare [task-decomposition](skills/task-decomposition/SKILL.md) with a plain request on a small fix and a shared contract change. Check for unsafe intermediate states, competing edits, unnecessary PRs, and missed review pauses. Revisit the split if implementation reveals a new responsibility or risk.
- Ask a fresh agent to use [implementation-verification](skills/implementation-verification/SKILL.md) after a substantial OpenSpec change. Check whether each verdict cites a requirement and evidence from the implementation.
- Test [context-handoff](docs/examples.md#try-context-handoff) by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.
- Investigate whether local session events distinguish skill use from reading a file. Separate main-agent and subagent use where supported. Treat missing evidence as unknown. Keep any analysis local and outside the public catalog.

## Collection tooling

- Verify the [directory packages](docs/publishing.md) in the OpenAI and Anthropic portals. Track approval and publication separately for each directory.
- Extend the project-local [skill-test](.agents/skills/skill-test/SKILL.md) scenarios when a real failure merits a regression check. The first pair covers README audits and drafts.
- Run [skill-overlap](README.md#check-for-overlapping-triggers) when adding or changing triggers. Promote ambiguous requests to regression cases when a routing failure is reproducible.
- Use the [existing CLI for selective installation](README.md#install-selected-skills). Revisit a local safeguard if repeated updates need automatic protection across both agent directories. Test a clean copy alongside an edited copy and require a preview that identifies the conflict before any write.
