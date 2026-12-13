# Generic agent skills roadmap

Build portable skills for recurring engineering tasks across languages and frameworks. Each skill should produce one useful result that a reader can verify. Keep runtime integrations outside the canonical skill folders.

## Current collection

| Skill | Result |
| --- | --- |
| [context-handoff](skills/context-handoff/SKILL.md) | Save one task's state and next action in a local Markdown file. Return a ready-to-paste `Resume from` prompt with its absolute path. |
| [grill-me](skills/grill-me/SKILL.md) | A critical discussion of a proposal, ending with decisions, risks, and the next step. |
| [readme-writer](skills/readme-writer/SKILL.md) | A README or focused revision grounded in the current project. |

The [authoring tools](README.md#add-a-skill) create a skill from a template and validate the collection. The [.NET prototypes](README.md#archived-net-prototypes) remain archived.

## Handoff follow-up

Keep the [handoff](README.md#try-context-handoff) usable by a fresh agent without a companion skill. Check for stale assumptions by changing a referenced file between capture and resumption. Revisit a dedicated resume skill only if recipients repeatedly miss important changes. Automatic checkpoints remain deferred.

## Candidate skills

The order below reflects current interest. Each candidate needs a real example, a nearby request it should skip, and a way to check the outcome before implementation.

### First candidates after handoff

| Skill | Result |
| --- | --- |
| `overengineering-audit` | Identify complexity with no current requirement and show the simplest viable alternative and its trade-offs. |
| `implementation-verification` | Match each requested outcome to evidence, failures, or an explicit verification gap. |
| `commit-split` | Propose cohesive, independently reviewable commits from a mixed working tree. Preserve unrelated work. |

### Context and project guidance

| Skill | Result |
| --- | --- |
| `context-budget` | Select the smallest set of sources needed to answer a specific question. |
| `agents-md-writer` | Document verified project commands, boundaries, and conventions for future agents. |
| `skill-audit` | Evaluate one skill's trigger, scope, usefulness, and observable behavior. |

### Design and planning

| Skill | Result |
| --- | --- |
| `architecture-discovery` | Map existing boundaries and dependency flow with source references. |
| `change-impact-analysis` | Identify affected callers, contracts, data, and checks for a proposed change. |
| `task-decomposition` | Break agreed work into independently verifiable steps with dependencies. |
| `adr-writer` | Record one accepted architectural decision, alternatives, and consequences. |
| `assumption-check` | Identify unsupported claims in a proposal and the evidence needed to settle them. |

### Engineering quality

| Skill | Result |
| --- | --- |
| `code-review` | Report concrete defects in a change with locations, impact, and reproduction conditions. |
| `root-cause-analysis` | Trace a symptom to a cause and identify a check that distinguishes it from competing explanations. |
| `dead-code-audit` | Report removal candidates with evidence and uncertainty about dynamic or external use. |
| `test-gap-analysis` | Identify significant behavior without meaningful test coverage. |
| `dependency-audit` | Find unused or overlapping dependencies and explain removal risks. |
| `convention-check` | Compare a change with conventions demonstrated by nearby code. |

### Documentation and delivery

| Skill | Result |
| --- | --- |
| `readme-audit` | Report stale README claims and broken instructions without editing the document. |
| `commit-message` | Draft a message from the staged diff. |
| `pr-description` | Summarize the branch changes, validation, and review risks for maintainers. |
| `changelog-writer` | Group notable changes over a selected revision range. |
| `release-notes` | Explain user-visible changes, compatibility, and upgrade actions for one release. |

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
