# Publishing Portable Skills

The [GitHub marketplace commands](../README.md#install-the-plugin) work independently of directory approval. Keep the two directory submissions separate.

## Check the release

Update the version together in [the portable manifest](../plugin.json), [Claude Code](../.claude-plugin/plugin.json), [Kimi Code](../.kimi-plugin/plugin.json), [Cursor](../.cursor-plugin/plugin.json) and [OpenCode](../package.json). Commit the changes before testing.

Clients can cache ignored files even when `git status` is clean. From the repository root, activate the [Python environment](../README.md#add-a-skill) and extract only the committed files into a fresh directory. Keep the environment outside the extracted tree.

```sh
stage=$(mktemp -d) &&
  git archive --format=tar --prefix=source/ --output="$stage/source.tar" HEAD &&
  tar -xf "$stage/source.tar" -C "$stage" &&
  (cd "$stage/source" && python -B scripts/validate_skills.py && python -B -m unittest discover)
```

After the checks pass, inspect `"$stage/source"`. Run the [local marketplace installation](../README.md#installation-options) from that directory in disposable Codex and Claude Code profiles. From a separate project, compare the loaded skills with `"$stage/source/skills"`. Check that all maintainer skills under `.agents/skills/`, including `report`, `skill-test` and `skill-overlap`, stay out of the plugin inventory and that neither cache contains local handoffs, temporary files, or a virtual environment.

## OpenCode and Kimi Code

Run the [OpenCode and browser checks](../README.md#check-your-work) in the extracted source. The OpenCode package includes only the paths and resource patterns in `package.json` plus npm's standard package files. When adding a new resource format, update the patterns and check the package against the tracked catalog in CI. Use [local installation](../README.md#installation-options) in disposable profiles. Start the clients in an unrelated directory so the repository's maintainer skills cannot mask discovery errors.

- In OpenCode 2, wait for `portable-skills` to become active. Compare `opencode api skill.list` with the catalog excluding the `ps-` commands. All commands should appear in `opencode api command.list` only. Add a project fixture at `.opencode/skills/code-review/SKILL.md`. Verify that the list of IDs stays unchanged and `code-review` points to the fixture. Remove it and confirm the bundled path returns. Check `npm pack --dry-run --ignore-scripts` for the plugin entry point and skill resources.
- In Kimi Code, check `/plugins info portable-skills` and try `/skill:portable-skills:grill-me` with a sample plan. Verify that only the public catalog appears under this plugin.
- In both installations, render a sample `plan-proposal` fragment using the installed helper and template. Check the [public commands](../README.md#install-the-plugin) after publishing. OpenCode reads the Git package. Kimi uses the repository archive at the release tag.

## Copilot CLI, Cursor and Antigravity

Use the extracted repository root and an unrelated working directory in disposable profiles. Compare each inventory with `skills/*/SKILL.md`, including the six workflows. Check that no maintainer skills appear.

- GitHub Copilot CLI uses the root manifest. Run `copilot plugin marketplace add "$stage/source"`, `copilot plugin install portable-skills@skr0ls` and `copilot skill list --json`. Filter by `source == "plugin"`. Repeat with the GitHub marketplace after publishing.
- Check the [Cursor manifests](../.cursor-plugin/) against the [official schemas](https://github.com/cursor/plugins/tree/main/schemas). Start `cursor-agent --plugin-dir "$stage/source"` and check the skill menu in a signed-in session. Record manifest validation and interactive verification separately.
- Antigravity uses the root manifest. Run `agy plugin validate "$stage/source" --json`, `agy plugin install "$stage/source"` and `agy plugin list --json`. The repository's `AGENTS.md` is for maintainers. A warning that it is ignored as a plugin rule is expected.

## Check the optional workflows

Try [each workflow command](../README.md#run-a-workflow-command) in each supported client. Use the interactive OpenCode client for slash commands. Check that the task reaches the same session and the agent can load the supporting skills.

- Run [ps-design](examples.md#try-ps-design) on the audit example. A settled decision should end the conversation without starting implementation.
- Run [ps-review](examples.md#try-ps-review) on the export example. Expect one report with separate merge and completion decisions. Check that a review-only request skips the workflow and that both requests leave the project and tracker unchanged.
- Run [ps-debug](examples.md#try-ps-debug) on the empty export. Verify that only the follow-up fix request changes files.
- Run [ps-refactor](examples.md#try-ps-refactor) and check for both consumers and an observable stop condition. Expect no edits.
- Run [ps-feedback](examples.md#try-ps-feedback) and approve only C1. Verify the fix, preserved audit count and unchanged threads.
- Run [ps-ship](examples.md#try-ps-ship) with and without the missing audit count. Only the safe version should produce a plan. Check that Git state stays unchanged.

## OpenAI

Build the [skills-only ZIP](https://developers.openai.com/plugins/deploy/submission) from the repository root at the release commit. This command uses committed files from `HEAD`. Choose an unused output path.

```sh
git archive --format=zip --output=../portable-skills.zip HEAD plugin.json LICENSE assets/icon.png skills/
unzip -l ../portable-skills.zip
```

Check that `plugin.json` sits at the ZIP root and every skill includes its resources, including `agents/openai.yaml` for every `ps-` workflow command. Exclude project tools, GitHub Actions workflows, and local configuration. Compare the listing fields and icon against [OpenAI's package checks](https://developers.openai.com/plugins/deploy/submission-errors).

In the [Plugins dashboard](https://platform.openai.com/plugins), choose the publishing organization and verified identity. Upload the ZIP, check the imported metadata, and review automated findings for every skill. Confirm attestations only after reviewing them. Review approval and publication are separate steps.

## Anthropic

Use the [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) and run these commands from the [extracted release directory](#check-the-release) (`"$stage/source"`).

```sh
claude plugin validate --strict --profile directory .
claude plugin validate --strict .claude-plugin/plugin.json
```

In the [developer portal](https://claude.ai/directory/manage), use `https://github.com/Skr0ls/skills` and the repository root. Select the `portable-skills` plugin if the portal detects the marketplace. Prefer a published release tag when you want updates to follow reviewed releases. Check the icon, publisher identity, and name availability before submitting. Local validation cannot establish directory acceptance.

## Reviewer walkthrough

**Listing summary** — Plan changes, review code, and carry decisions between sessions. The plugin bundles skills and local helpers. It has no MCP server, hooks, sign-in flow, or external service of its own.

Use a disposable project with synthetic data. The agent can read project files, run commands, and write files depending on the selected task and host permissions. The interactive plan and handoff helpers use Python 3.10+.

| Request | Expected result |
| --- | --- |
| Grill me on this plan. We detect retries by file contents, but users can deliberately import the same CSV twice. | A counterexample shows why identical files can require different outcomes. A question follows only if the answer could change the assessment. No implementation. |
| Propose a plan for retrying imports. Let me choose between automatic and manual retries. | Numbered questions with selectable cards. A marks the recommendation. Selecting an option drafts a local reply. The project stays unchanged. |
| Save our decisions as a handoff for a new chat. | A new Markdown file in `.ai/handoffs/` and a single resume line. Repeating the request preserves the first file. |
| Keep the handoff in chat only. | A brief in the conversation with no file writes. |

Use [the illustrated example](../README.md#one-task-three-skills) to compare the plan and handoff. Share only synthetic inputs and redacted results with reviewers.
