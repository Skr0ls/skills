# Portable Skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current collection

See the [README](README.md) for available skills and usage examples.

The [authoring tools](README.md#add-a-skill) create a skill from a template and validate the collection. Keep stack-specific guidance in the projects that need it. Check existing skills before filling a concrete gap. The [.NET prototypes](README.md#archived-net-prototypes) remain archived.

## Next steps

- Verify the [directory packages](docs/publishing.md) in the OpenAI and Anthropic portals. Track approval and publication separately for each directory.
- Try `pr-description` on a real pull request with several commits. Compare a reviewer-facing summary with [commit-split](docs/examples.md#try-commit-split). Check that the summary separates verified results from untested risks and leaves GitHub unchanged when asked for a draft.
- Revisit `changelog-writer` and `release-notes` after two releases. Compare a maintainer's change log with a user's upgrade instructions before deciding whether separate skills help.

## Handoff follow-up

Keep the [handoff](docs/examples.md#try-context-handoff) usable by a fresh agent without a companion skill. Check for stale assumptions by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.

## Candidate skills

Each candidate needs a real example, a nearby request it should skip, and a way to check the outcome before implementation.

### Deferred candidates

| Skill | When to revisit |
| --- | --- |
| `context-budget` | When we can measure both context savings and missed evidence across agents. |
| `task-decomposition` | When OpenSpec or built-in planning repeatedly misses dependencies or independently verifiable steps. |
| `assumption-check` | When unsupported claims repeatedly slip through [idea validation](docs/examples.md#try-idea-validation) or [plan review](docs/examples.md#try-grill-me). |
| `commit-message` | When drafting messages for staged changes needs a workflow beyond [commit-split](docs/examples.md#try-commit-split). |
| `convention-check` | When [code-review](docs/examples.md#try-code-review) repeatedly misses explicit project conventions. |

## Collection tooling

- Extend the project-local [skill-test](.agents/skills/skill-test/SKILL.md) scenarios when a real failure merits a regression check. The first pair covers README audits and drafts.
- Run [skill-overlap](README.md#check-for-overlapping-triggers) when adding or changing triggers. Promote ambiguous requests to regression cases when a routing failure is reproducible.
- Use the [existing CLI for selective installation](README.md#install-selected-skills). Revisit a local safeguard if repeated updates need automatic protection across both agent directories. Test a clean copy alongside an edited copy and require a preview that identifies the conflict before any write.

## Deferred — agent orchestration

**Parked.** Revisit when repeated delegation mistakes, unnecessary latency, or avoidable rework justify the maintenance cost. Consider a separate project if this requires a persistent service or multiple runtime adapters.

### Two different routing decisions

| Decision | When it happens | Possible owner |
| --- | --- | --- |
| Request routing | Before the primary agent handles an incoming request. Choose the model that should receive it. | A client or gateway with a decision model, inspired by the Prism idea discussed for Auggie. |
| Subagent routing | During a task. Decide whether to delegate a bounded part, then choose a suitable model and reasoning level. | The parent agent using a portable `subagent-router` policy and an optional runtime adapter. |

Both could consult the same model preferences. Either should work independently. A skill running inside an existing session cannot retroactively select the model that received the initial request.

### Smallest experiment if work resumes

1. **Start local.** Use a short setup interview to map task classes to the user's available models and effort levels. Keep personal choices in user-owned configuration. A small CLI could read, validate, and update it. Keep provider IDs and personal rankings out of portable skills.
2. **Check whether delegation pays off.** Consider complexity, risk, independence, context size, latency, and verification cost. Keep short, tightly coupled work local. Give a delegate only the relevant evidence, edit boundaries, and expected result.
3. **Choose among compatible options.** Respect explicit user choices and runtime constraints. Separate architecture analysis from review, research, implementation, and routine lookup. Treat a model's suitability for each as an independent preference. If no suitable option is available, stay local where feasible or surface the gap.
4. **Bound the work.** Limit parallel agents, nesting, and retries. Avoid overlapping edits. Reassess the cause of failure before escalating to a more expensive model.

### Optional extensions

- **Model registry and refresh.** Discover available models from the runtime where possible. Record source and freshness separately for provider facts, user preferences, benchmarks, and observed outcomes. Refresh only new or stale entries on demand. Preserve overrides. Keep ordinary routing offline and usable without link access.
- **Runtime adapters.** Map profiles to supported agent roles or hooks. Verify actual model selection and override precedence per client. Start with observation, then advice, then opt-in enforcement. Keep hook decisions deterministic where possible.
- **MCP service.** Consider shared discovery, cached documentation, and preference lookup if multiple clients need them. Compare the benefit with a local configuration file and CLI before adding a service.
- **Evaluation.** Compare representative tasks by category. Track end-to-end time, verified quality, retries, rework, and token or cost data where available. Keep logs local and exclude prompts and source code. Compare against completing the task without delegation.
