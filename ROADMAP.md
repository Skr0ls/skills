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

## Next skills to test

### 1. `review-triage`

Agents sometimes accept a reviewer's diagnosis without checking it. Given a set of review comments, verify each against the current code and requirements. Reproduce suspected defects where possible. Report the evidence, impact, verdict, and smallest justified action for each comment. Leave edits for a separate request. A fresh review of a patch belongs to [code-review](skills/code-review/SKILL.md).

Try a review containing a real duplicate delivery, an outdated API claim, and a speculative request for another abstraction. Check that the agent catches the defect, refutes the stale claim, and explains what would justify the abstraction. Keep unresolved findings open when evidence is missing.

### 2. `assumption-check`

Find decisions that depend on unsupported claims. Separate verified facts, assumptions, and unknowns. For each consequential assumption, name the evidence that would settle it and what changes if it fails. Try a retry plan that assumes the receiving service deduplicates requests. Compare with [idea-validation](skills/idea-validation/SKILL.md) and [grill-me](skills/grill-me/SKILL.md).

### 3. `task-decomposition`

Break an agreed change into independently verifiable tasks. Record each task's goal, allowed edits, dependencies, completion criteria, and checks. Reuse an existing OpenSpec task list when present. Try a shared contract change and verify that the plan identifies prerequisites, safe parallel work, conflicting edits, and the final integration check.

## Other candidates and possible extensions

| Candidate | What to test before adding a skill |
| --- | --- |
| `backward-compatibility-audit` | Run an old consumer against a changed API, CLI, data format, or default behavior. Compare with the pre-change analysis in [change-impact-analysis](skills/change-impact-analysis/SKILL.md). |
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

- Ask a fresh agent to use [implementation-verification](skills/implementation-verification/SKILL.md) after a substantial OpenSpec change. Check whether each verdict cites a requirement and evidence from the implementation.
- Test [context-handoff](docs/examples.md#try-context-handoff) by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.
- Investigate whether local session events distinguish skill use from reading a file. Separate main-agent and subagent use where supported. Treat missing evidence as unknown. Keep any analysis local and outside the public catalog.

## Collection tooling

- Verify the [directory packages](docs/publishing.md) in the OpenAI and Anthropic portals. Track approval and publication separately for each directory.
- Extend the project-local [skill-test](.agents/skills/skill-test/SKILL.md) scenarios when a real failure merits a regression check. The first pair covers README audits and drafts.
- Run [skill-overlap](README.md#check-for-overlapping-triggers) when adding or changing triggers. Promote ambiguous requests to regression cases when a routing failure is reproducible.
- Use the [existing CLI for selective installation](README.md#install-selected-skills). Revisit a local safeguard if repeated updates need automatic protection across both agent directories. Test a clean copy alongside an edited copy and require a preview that identifies the conflict before any write.
