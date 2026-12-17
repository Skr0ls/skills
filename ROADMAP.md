# Portable Skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current collection

See the [README](README.md) for available skills and usage examples.

The [authoring tools](README.md#add-a-skill) create a skill from a template and validate the collection. Keep stack-specific guidance in the projects that need it. Check existing skills before filling a concrete gap. The [.NET prototypes](README.md#archived-net-prototypes) remain archived.

Early feedback from a hosting project highlights four useful outcomes. `plan-proposal` made alternatives easier to discuss, `overengineering-audit` challenged unnecessary complexity, `code-review` made reviews more systematic, and `context-handoff` helped resume work in a fresh session.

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

Keep the outcome and acceptance criteria in the original work item, whether it lives in an issue tracker, a spec, or a conversation. Keep review rules in the project's contribution guide. Use a short-lived diagram, example, or decision table when it helps someone challenge the design. Preserve lasting rationale in an ADR when warranted.

Use [task-decomposition](docs/examples.md#try-task-decomposition) once the direction is agreed. Let the reviewer approve the solution and the delivery order separately when either decision matters. Skip redundant planning for a small fix. A single work item can span several PRs, and several tasks can share one PR. Create child tickets only for independently tracked outcomes.

The smallest useful PR has a clear review question, an observable check, and a safe stopping point after merge. Keep behavior and its tests together. Try a target of 300 changed lines and 10 files, reconsidering the split above 500 lines or 15 files. Local conventions take precedence. Calibrate these guidelines against real review effort, including small changes with high risk.

## Next skills to test

### 1. `tdd`

Apply Red–Green–Refactor one behavior at a time for the agreed task. Allow an explicit request, a project rule, or an approved task to select this approach. Clarify consequential ambiguity. Offer a human review of scenarios or tests before implementation when requested. A request to change tests alone belongs to [test-writer](skills/test-writer/SKILL.md).

Try a billing boundary with insufficient funds and an exact balance. Verify the run sequence and the reason for the initial failure. A passing final suite alone cannot establish that the agent followed TDD.

### 2. `review-triage`

Agents sometimes accept a reviewer's diagnosis without checking it. Given a set of review comments, verify each against the current code and requirements. Reproduce suspected defects where possible. Report the evidence, impact, verdict, and smallest justified action for each comment. Leave edits for a separate request. A fresh review of a patch belongs to [code-review](skills/code-review/SKILL.md).

Try a review containing a real duplicate delivery, an outdated API claim, and a speculative request for another abstraction. Check that the agent catches the defect, refutes the stale claim, and explains what would justify the abstraction. Keep unresolved findings open when evidence is missing.

### 3. `behavior-specification`

Turn complex business rules into examples, a decision table, or a state diagram for human validation. Try a suspended account with two possible reasons for suspension. Check whether a top-up restores access only in the agreed cases. Keep open questions visible and avoid creating a second requirements file.

### 4. `assumption-check`

Find decisions that depend on unsupported claims. Separate verified facts, assumptions, and unknowns. For each consequential assumption, name the evidence that would settle it and what changes if it fails. Try a retry plan that assumes the receiving service deduplicates requests. Compare with [idea-validation](skills/idea-validation/SKILL.md) and [grill-me](skills/grill-me/SKILL.md).

### 5. `issue-writer`

Draft a tracker-independent work item with the agreed outcome, constraints, exclusions, and observable acceptance criteria. Leave PR boundaries and local delivery rules out. Compare the draft with the project's existing template before adding a skill.

### 6. `backward-compatibility-audit`

Run an old consumer against a changed API, CLI, data format, or default behavior. Compare with the pre-change analysis in [change-impact-analysis](skills/change-impact-analysis/SKILL.md).

## Improvements to existing skills

- Try Mermaid or PlantUML diagrams in `plan-proposal` and `grill-me` when a sequence or state transition makes a decision easier to inspect. Pair ambiguous branches with concrete examples.
- Check a work item across multiple PRs with `implementation-verification`. Trace each acceptance criterion to evidence in the integrated result.
- Teach `code-review` to flag unrelated responsibilities and explain the actual review difficulty. Let `commit-split` flag potential PR boundaries while preserving its focus on existing edits.

## Other candidates and possible extensions

| Candidate | What to test before adding a skill |
| --- | --- |
| `scope-creep-audit` | Trace extra behavior in a completed change to the original request. Check whether [implementation-verification](skills/implementation-verification/SKILL.md) already distinguishes necessary work from unrelated additions. |
| `solution-comparison` | Evaluate viable options against the same constraints before picking a favorite. Check whether [plan-proposal](skills/plan-proposal/SKILL.md) gives alternatives a fair comparison. |
| `reproduction-first` | Capture the smallest failing case before attempting a fix. Try this as a first step in [root-cause-analysis](skills/root-cause-analysis/SKILL.md). |
| `decision-reassessment` | Recheck the assumptions behind an accepted decision against current constraints. Explain whether to keep or revisit it before asking [adr-writer](skills/adr-writer/SKILL.md) to record a new decision. |
| `debug-instrumentation` | Identify the smallest temporary observation that distinguishes competing explanations and how to remove it. Try extending [root-cause-analysis](skills/root-cause-analysis/SKILL.md) first. |
| `dependency-boundary-audit` | Verify a suspected boundary violation against documented decisions and actual dependencies mapped by [architecture-discovery](skills/architecture-discovery/SKILL.md). |
| `release-readiness` | Check whether a release has unresolved blockers across checks, compatibility, migrations, artifacts, and rollback. Compare with a project-specific release checklist. |

## Deferred candidates

| Skill | When to revisit |
| --- | --- |
| `pr-description`, `release-notes`, `changelog-writer` | Keep project-specific templates and automation local. Revisit when several projects share a recurring gap in PR summaries, upgrade guidance, or change history. |
| `context-budget` | When we can measure both context savings and missed evidence across agents. |
| `commit-message` | When drafting messages for staged changes needs a workflow beyond [commit-split](docs/examples.md#try-commit-split). |
| `convention-check` | When [code-review](docs/examples.md#try-code-review) repeatedly misses explicit project conventions. |

## Field checks

- Compare [task-decomposition](skills/task-decomposition/SKILL.md) with a plain request on a small fix and a shared contract change. Check for unsafe intermediate states, competing edits, unnecessary PRs, and missed review pauses. Revisit the split if implementation reveals a new responsibility or risk.
- Ask a fresh agent to use [implementation-verification](skills/implementation-verification/SKILL.md) after a substantial OpenSpec change. Check whether each verdict cites a requirement and evidence from the implementation.
- Test [context-handoff](docs/examples.md#try-context-handoff) by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.
- Investigate whether local session events distinguish skill use from reading a file. Separate main-agent and subagent use where supported. Treat missing evidence as unknown. Keep any analysis local and outside the public catalog.

## Collection tooling

- Verify the [directory packages](docs/publishing.md) in the OpenAI and Anthropic portals. Track approval and publication separately for each directory.
- Extend the project-local [skill-test](.agents/skills/skill-test/SKILL.md) scenarios when a real failure merits a regression check. The first pair covers README audits and drafts.
- Run [skill-overlap](README.md#check-for-overlapping-triggers) when adding or changing triggers. Promote ambiguous requests to regression cases when a routing failure is reproducible.
- Use the [existing CLI for selective installation](README.md#install-selected-skills). Revisit a local safeguard if repeated updates need automatic protection across both agent directories. Test a clean copy alongside an edited copy and require a preview that identifies the conflict before any write.
