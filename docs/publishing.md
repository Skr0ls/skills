# Publishing Portable Skills

The [GitHub marketplace commands](../README.md#install-the-plugin) work independently of directory approval. Keep the two directory submissions separate.

## Check the release

1. Match the name and version in [the portable manifest](../plugin.json) and [the Claude manifest](../.claude-plugin/plugin.json). Increase both versions for a new release.
2. Run [the project checks](../README.md#check-your-work) and inspect the files in the release commit. Use a clean checkout so ignored files stay out of plugin caches.
3. Test the two clients using the [local marketplace instructions](../README.md#installation-options) in disposable profiles. From a separate project, compare the loaded skills with `skills/`. Check that `skill-test` and `skill-overlap` stay out of the plugin inventory.

## OpenAI

Build the [skills-only ZIP](https://developers.openai.com/plugins/deploy/submission) from the repository root at the release commit. This command uses committed files from `HEAD`. Choose an unused output path.

```sh
git archive --format=zip --output=../portable-skills.zip HEAD plugin.json LICENSE assets/icon.png skills/
unzip -l ../portable-skills.zip
```

Check that `plugin.json` sits at the ZIP root and every skill includes its resources. Exclude project tools, workflows, and local configuration. Compare the listing fields and icon against [OpenAI's package checks](https://developers.openai.com/plugins/deploy/submission-errors).

In the [Plugins dashboard](https://platform.openai.com/plugins), choose the publishing organization and verified identity. Upload the ZIP, check the imported metadata, and review automated findings for every skill. Confirm attestations only after reviewing them. Review approval and publication are separate steps.

## Anthropic

Use the [pre-submission checklist](https://claude.com/docs/plugins/pre-submission-checklist) and run these commands from a clean checkout of the intended revision.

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
| Grill me on retrying CSV imports after a timeout. | A focused question about duplicate submissions with a recommendation. No implementation. |
| Propose a plan for retrying imports. Let me choose between automatic and manual retries. | Numbered questions with selectable cards. A marks the recommendation. Selecting an option drafts a local reply. The project stays unchanged. |
| Save our decisions as a handoff for a new chat. | A new Markdown file in `.ai/handoffs/` and a single resume line. Repeating the request preserves the first file. |
| Keep the handoff in chat only. | A brief in the conversation with no file writes. |

Use [the illustrated example](../README.md#one-task-three-skills) to compare the plan and handoff. Share only synthetic inputs and redacted results with reviewers.
