# Contributing

Start with [the catalog](README.md) and [the authoring rules](AGENTS.md). A portable skill covers one task across technology stacks. Keep tools for maintaining this collection in `.agents/skills/`.

1. Follow [Add a skill](README.md#add-a-skill) to set up Python and scaffold a new skill. For a change to an existing skill, edit its directory in `skills/`.
2. Check [overlapping triggers](README.md#check-for-overlapping-triggers). For a new portable skill, update the count and [catalog](README.md#skill-catalog) in the README and add a matching [usage example](docs/examples.md). When behavior changes, revise the affected description and example.
3. Run [the validator and tests](README.md#check-your-work). For a changed skill, try a request it should handle and a similar one it should skip.
4. Open a pull request describing the task and the checks you ran. Include the observed responses and file changes for the two requests, with private details removed.

Report security issues [privately](SECURITY.md).

## Preview the documentation site

The [Astro and Starlight site](site/) reads the catalog and setup instructions from the README, the [examples](docs/examples.md), and the [workflow guide](docs/workflow.md). Keep the catalog rows and the matching `## Try <skill-name>` headings in sync with `skills/`. The build checks that all three lists match.

Run these commands from the repository root with Node.js 24, npm, and Python 3.10+ (`python3` on macOS and Linux, `python` on Windows). The build uses the skill's Python renderer for the [interactive example](site/src/plan-demo.json).

```sh
npm --prefix site ci
npm --prefix site run build
npm --prefix site run preview
```

Open [the local catalog](http://127.0.0.1:4321/skills/). Use the built preview to check search. For layout changes, run `npm --prefix site run dev` and restart it after changing Markdown outside `site/`.

Pull requests and pushes to `main` build the site. To publish, select **GitHub Actions** as the source in **Settings → Pages**, then run [Documentation site](.github/workflows/site.yml) manually on `main`. Only `site/dist/` is deployed.

## Commit messages

Use Conventional Commits with a short English imperative subject. Use `type(scope): description` and omit the scope when it adds no context. Use `skills` for a new skill and the skill name for changes to an existing one.

- `feat(skills): add decision-reassessment`
- `feat(plan-proposal): show sequence diagrams alongside decisions`
- `fix(commit-split): preserve unrelated staged changes`
- `docs(roadmap): prioritize field checks`

Choose `feat` or `fix` for behavior changes even when only Markdown changes. Use `docs`, `test`, `refactor`, `perf`, `ci`, or `chore` for the corresponding work. Mark breaking changes with `!` before the colon and explain the migration in the commit body.
