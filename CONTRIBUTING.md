# Contributing

Start with [the catalog](README.md) and [the authoring rules](AGENTS.md). A portable skill covers one task across technology stacks. Keep tools for maintaining this collection in `.agents/skills/`.

1. Follow [Add a skill](README.md#add-a-skill) to set up Python and scaffold a new skill. For a change to an existing skill, edit its directory in `skills/`.
2. Check [overlapping triggers](README.md#check-for-overlapping-triggers). For a new portable skill, update the count and [catalog](README.md#skill-catalog) in the README and add a matching [usage example](docs/examples.md). When behavior changes, revise the affected description and example.
3. Run [the validator and tests](README.md#check-your-work). For a changed skill, try a request it should handle and a similar one it should skip.
4. Open a pull request describing the task and the checks you ran. Include the observed responses and file changes for the two requests, with private details removed.

Report security issues [privately](SECURITY.md).

## Commit messages

Use Conventional Commits with a short English imperative subject. Use `type(scope): description` and omit the scope when it adds no context. Use `skills` for a new skill and the skill name for changes to an existing one.

- `feat(skills): add decision-reassessment`
- `feat(plan-proposal): show sequence diagrams alongside decisions`
- `fix(commit-split): preserve unrelated staged changes`
- `docs(roadmap): prioritize field checks`

Choose `feat` or `fix` for behavior changes even when only Markdown changes. Use `docs`, `test`, `refactor`, `perf`, `ci`, or `chore` for the corresponding work. Mark breaking changes with `!` before the colon and explain the migration in the commit body.
