# Generic agent skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current collection

See the [README](README.md) for available skills and usage examples.

The [authoring tools](README.md#add-a-skill) create a skill from a template and validate the collection. The [.NET prototypes](README.md#archived-net-prototypes) remain archived.

## Handoff follow-up

Keep the [handoff](README.md#try-context-handoff) usable by a fresh agent without a companion skill. Check for stale assumptions by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.

## Candidate skills

Each candidate needs a real example, a nearby request it should skip, and a way to check the outcome before implementation.

### Next skills in priority order

| Priority | Skill | Result |
| --- | --- | --- |
| Very high | `test-gap-analysis` | Find regressions the current tests would miss, even with high coverage. Suggest the smallest checks that catch those failures. |
| High | `agents-md-writer` | Write concise project instructions from verified commands, boundaries, and conventions. Flag stale or redundant guidance. |
| High | `skill-audit` | Check one skill's triggers, scope, output, and side effects against realistic requests. |
| High | `architecture-discovery` | Map existing boundaries and dependency flow with source references. |
| Medium | `dead-code-audit` | Identify removal candidates with evidence and uncertainty about dynamic or external use. |
| Medium | `code-review` | Prioritize concrete defects in a change by impact, with locations and reproduction conditions. |

### Other candidates

| Skill | Result |
| --- | --- |
| `dependency-audit` | Find unused or overlapping dependencies and explain removal risks. |
| `readme-audit` | Report stale README claims and broken instructions without editing the document. |

### Check for overlap before adding a skill

Before building `refactoring-safety`, try [change-impact-analysis](README.md#try-change-impact-analysis) and, once available, `test-gap-analysis` on a refactor of legacy code with sparse tests. Add a separate skill only if the two reports miss important checks for observable behavior, side effects, or undocumented contracts.

### Deferred candidates

| Skill | When to revisit |
| --- | --- |
| `context-budget` | When we can measure both context savings and missed evidence across agents. |
| `task-decomposition` | When OpenSpec or built-in planning repeatedly misses dependencies or independently verifiable steps. |
| `assumption-check` | When [grill-me](README.md#try-grill-me) misses unsupported claims that matter to a plan. |
| `commit-message` | When drafting messages for staged changes needs a workflow beyond [commit-split](README.md#try-commit-split). |
| `convention-check` | After trying project convention checks as part of `code-review`. |
| `pr-description`, `changelog-writer`, `release-notes` | After the engineering quality work, revisit PR summaries, grouped change history, and user-facing upgrade guidance. |

## Collection tooling

- Add behavioral checks for positive and negative triggers, output quality, and unintended file changes. Compare revisions using the same scenarios.
- Detect overlapping skill descriptions and surface ambiguous requests for review.
- Explore selective installation and synchronization for Codex and Claude Code with previews and protection for local edits.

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
