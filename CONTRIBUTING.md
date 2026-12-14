# Contributing

Start with [the catalog](README.md) and [the authoring rules](AGENTS.md). A portable skill covers one task across technology stacks. Keep tools for maintaining this collection in `.agents/skills/`.

1. Follow [Add a skill](README.md#add-a-skill) to set up Python and scaffold a new skill. For a change to an existing skill, edit its directory in `skills/`.
2. Check [overlapping triggers](README.md#check-for-overlapping-triggers). Update the README example if the expected behavior changes.
3. Run [the validator and tests](README.md#check-your-work). For a changed skill, try a request it should handle and a similar one it should skip.
4. Open a pull request describing the task and the checks you ran. Include the observed responses and file changes for the two requests, with private details removed.

Report security issues [privately](SECURITY.md).
