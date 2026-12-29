<img src="assets/icon.svg" width="88" height="88" alt="Portable Skills" align="right">

# Portable Skills

[![Checks](https://github.com/Skr0ls/skills/actions/workflows/checks.yml/badge.svg?branch=main)](https://github.com/Skr0ls/skills/actions/workflows/checks.yml)
[![Latest release](https://img.shields.io/github/v/release/Skr0ls/skills)](https://github.com/Skr0ls/skills/releases/latest)
[![MIT license](https://img.shields.io/github/license/Skr0ls/skills)](LICENSE)

Give your coding agent a specific job, from challenging a design to checking a patch or handing off unfinished work. The 44 skills include six optional [Workflow Commands](#run-a-workflow-command) that combine related tasks.

[Documentation](https://skr0ls.github.io/skills/) · [Quick start](#quick-start) · [See an example](#one-task-three-skills) · [Workflow guide](docs/workflow.md) · [Skill catalog](#skill-catalog) · [Installation options](#installation-options) · [Updating](#updating) · [Contributing](CONTRIBUTING.md)

## Quick start

### Install the plugin

Choose your client to install the full catalog. Use individual skills directly or try an optional combination from the [workflow guide](https://skr0ls.github.io/skills/workflows/).

**[Codex](https://developers.openai.com/plugins/build/plugins)**

```sh
codex plugin marketplace add Skr0ls/skills
codex plugin add portable-skills@skr0ls
codex plugin list --marketplace skr0ls
```

**[Claude Code](https://code.claude.com/docs/en/plugins/create-marketplace)**

```sh
claude plugin marketplace add Skr0ls/skills
claude plugin install portable-skills@skr0ls
claude plugin details portable-skills@skr0ls
```

**[OpenCode 2](https://opencode.ai/docs/plugins/)** (tested with 2.6.7)

Run in a terminal. If the first listing is empty, check again after OpenCode finishes loading plugins.

```sh
opencode plugin add github:Skr0ls/skills
opencode plugin list
```

OpenCode exposes one skill per ID. The plugin skips IDs already registered by another source. A project skill such as `.opencode/skills/code-review/SKILL.md` can also override the bundled `code-review`. The plugin creates no aliases. Run `opencode api skill.list` in the project and check the `path` for that ID. To use the bundled version, move the conflicting copy outside the skill directories and check the path again. The six `ps-*` commands appear separately in `opencode api command.list`.

**[Kimi Code](https://moonshotai.github.io/kimi-code/en/customization/plugins.html)** (tested with 2.9.1)

Run these commands inside Kimi Code, one at a time. Use a release that includes the Kimi manifest (v0.4.1 or later).

```text
/plugins install https://github.com/Skr0ls/skills
/reload
/plugins info portable-skills
```

**[GitHub Copilot CLI](https://docs.github.com/en/copilot/reference/copilot-cli-reference/cli-plugin-reference)** (tested with 1.0.129)

```sh
copilot plugin marketplace add Skr0ls/skills
copilot plugin install portable-skills@skr0ls
copilot skill list
```

Look under **Plugin skills**. A personal or project skill with the same name can hide a plugin skill. Check `copilot skill list --json` for the winning source and path.

**[Cursor](https://cursor.com/docs/plugins)** (local plugin)

Clone once, then reload Cursor. Local plugin imports must be allowed. For one CLI session instead, run `cursor-agent --plugin-dir /absolute/path/to/skills-repo` from your project.

```sh
git clone https://github.com/Skr0ls/skills.git "$HOME/.cursor/plugins/local/portable-skills"
```

**[Antigravity CLI](https://antigravity.google/docs/plugins/)** (tested with 1.5.3)

Install from a fresh clone. The client copies the directory, so avoid a working tree with private files.

```sh
git clone https://github.com/Skr0ls/skills.git portable-skills
agy plugin install ./portable-skills
agy plugin list
```

### Install selected skills

For OpenCode or another [supported agent](https://github.com/vercel-labs/skills/blob/main/docs/agents.md), use Node.js with `npx`. This example installs two skills for your user account. Check the destinations before confirming. [Some clients share a directory](#global-installation).

```sh
npx skills add Skr0ls/skills/skills --global --agent opencode --skill grill-me plan-proposal --copy
```

### Try it

Start a fresh session in your project. Look for `portable-skills:grill-me` in Codex, Claude Code or GitHub Copilot CLI. In Kimi Code, type `/skill:portable-skills:grill-me`. In Cursor or Antigravity, search for `grill-me` in the slash menu. In OpenCode or after a selective install, ask for `grill-me` by name. You can also give an agent the [skill directory](skills/grill-me/) directly.

> Grill me on this plan. If a CSV import times out, the client resends the file. The server recognizes retries by file contents. Users can also import the same file twice on purpose.

Expect a concrete example that tests the assumption behind the retry rule and a question about how the server distinguishes user intent.

### Optional skill descriptions in Codex CLI

If Codex skips a relevant skill or confuses two similar ones, try `codex --disable omit_skill_descriptions` for one session. Since version 0.176.0, [Codex CLI](https://learn.chatgpt.com/docs/build-skills) lists only skill names and paths by default. Our short descriptions help distinguish tasks such as checking module boundaries and finding gaps in behavior tests.

To keep descriptions enabled, set this option under the existing `[features]` section of `~/.codex/config.toml` (create the section if missing), then restart Codex.

```toml
[features]
omit_skill_descriptions = false
```

This uses extra context across all installed collections. The six `ps-*` commands still require explicit invocation. Remove the setting to restore the default.

### Run a workflow command

Choose a command when you want several steps in one conversation. For example, `ps-review` reviews a diff and checks whether the whole task is complete. For a diff alone, use `code-review`.

| Command | Start with | Where it stops |
| --- | --- | --- |
| [ps-design](docs/examples.md#try-ps-design) | A proposed design | Asks only about blockers. You can decide several independent questions in one round. |
| [ps-debug](docs/examples.md#try-ps-debug) | A failure and the expected behavior | Drafts a regression check. Ask explicitly to write tests or fix the bug. |
| [ps-refactor](docs/examples.md#try-ps-refactor) | A boundary you want to move | Maps affected callers to checks and proposes the first safe step. |
| [ps-review](docs/examples.md#try-ps-review) | A diff, task and delivery target | Reports merge risk and task completion separately. |
| [ps-feedback](docs/examples.md#try-ps-feedback) | Review comments and the current revision | Waits for approval, then applies and verifies only agreed fixes. |
| [ps-ship](docs/examples.md#try-ps-ship) | Local changes and their acceptance criteria | Stops on blockers or proposes commits. Never stages or publishes. |

With the full plugin, choose a command and append your request. For example, after selecting `ps-review`, type “Compare this branch with main. Does it meet EXP-5, including the empty CSV case?”

| Client | How to start with the full plugin |
| --- | --- |
| Codex Desktop | Type `/` and search for `ps-review` in the menu. If missing, type `$ps-review` and select the matching command. |
| Codex CLI | Type `$ps-` and select the entry starting with `ps-review`. For plain text or `codex exec`, use `$portable-skills:ps-review`. |
| Claude Code | `/portable-skills:ps-review` |
| OpenCode 2 (interactive) | `/ps-review` |
| Kimi Code | `/skill:portable-skills:ps-review` |
| GitHub Copilot CLI | `/portable-skills:ps-review` |
| Cursor | Type `/` and select `ps-review`. |
| Antigravity CLI (interactive) | `/ps-review` |

In Codex CLI, type `$portable-skills:ps-` to narrow the menu to this plugin's commands. In a shell, quote the prompt with single quotes so the shell preserves `$`.

For a selective install, run one line below to include the supporting skills. Select the installed skill by name, for example `$ps-review` in Codex. OpenCode slash commands require the native plugin and its interactive client.

```sh
npx skills add Skr0ls/skills/skills --skill ps-design grill-me plan-proposal
npx skills add Skr0ls/skills/skills --skill ps-debug root-cause-analysis test-writer
npx skills add Skr0ls/skills/skills --skill ps-refactor change-impact-analysis refactoring-safety
npx skills add Skr0ls/skills/skills --skill ps-review code-review implementation-verification
npx skills add Skr0ls/skills/skills --skill ps-feedback review-triage implementation-verification
npx skills add Skr0ls/skills/skills --skill ps-ship code-review implementation-verification commit-split
```

## One task, three skills

**[grill-me](docs/examples.md#try-grill-me)** challenges an assumption. Here is a sample first turn.

> The server saves the rows, but its reply never arrives. Retrying the same file should add nothing. Tomorrow, a user deliberately starts a new import with identical contents. That should add rows again.
>
> File contents alone cannot distinguish the two. What other submission metadata, if any, does the existing client send?

**[plan-proposal](docs/examples.md#try-plan-proposal)** turns the open decisions into choices. Suppose the server already recognizes repeated IDs and users can import identical files on purpose.

> Show me a plan for retrying timed-out imports. Let me choose how retries work before we write code.

![Plan preview with recommendation 1A and alternative 2B selected. The reply reads 1A, 2B.](assets/plan-proposal.png)

Select a card or write your own answer for each question. **Copy reply** copies your choices locally. If automatic copying fails, copy the highlighted reply manually. Send `1A, 2B` in chat to reuse the import ID and let the user click **Retry**. The agent summarizes the agreed design in chat and waits for an implementation request.

When the cards work in chat, the plan stays there. Otherwise, on your computer, the renderer opens the plan in your default browser when permitted. Ask for **chat only** to use the same codes in text without creating a file or launching a browser.

**[context-handoff](docs/examples.md#try-context-handoff)** carries that decision into a new session.

> Save a handoff for another agent. Keep our retry decisions and flag the missing retention period.

Paste the returned line into a new chat with access to the same checkout. Your absolute path will differ.

```text
Resume from /path/to/csv-demo/.ai/handoffs/csv-retries.md
```

For a different machine without access to the checkout, ask for a portable handoff. The agent gives you the brief in chat and identifies local changes that need a separate transfer.

<details>
<summary>Read the sample handoff</summary>

> **Handoff — CSV retries**
>
> **Goal and constraints**
>
> Prevent duplicate imports when a request times out. The same file can be imported twice on purpose.
>
> **Decisions and pitfalls**
>
> - Confirmed — Keep the same import ID on retry. Show a Retry button after a timeout.
> - Unresolved — How long does the server remember an ID?
>
> **Next step**
>
> Check how the server handles a repeated ID after the first request succeeds.

</details>

For a team example, see [how to carry a decision through delivery](docs/examples.md#carry-one-decision-through-delivery) when the ticket belongs to someone else and the next developer uses another machine.

The renderers, handoff helpers and [commit inventory](docs/examples.md#try-commit-split) use Python 3.10+ and the standard library. [grill-me](docs/examples.md#try-grill-me) and [plan-proposal](docs/examples.md#try-plan-proposal) show complex visuals inline in compatible chats, open a local browser when permitted, or return an absolute HTML path on headless hosts. Both support step-by-step playback and can use a trusted local Mermaid CLI (`mmdc`) for static SVGs. Ask for chat only to skip files and browser launches.

## Skill catalog

Choose a skill to read its instructions, or open an example for a prompt and the expected result.

### Choose a direction

| Skill | Use it to | Example |
| --- | --- | --- |
| [project-goals](skills/project-goals/SKILL.md) | Agree on who should benefit, how to measure success and what would stop a rollout. | [Try it](docs/examples.md#try-project-goals) |
| [design-principles](skills/design-principles/SKILL.md) | Turn recurring design trade-offs into guidance with clear limits and exceptions. | [Try it](docs/examples.md#try-design-principles) |
| [empirical-research](skills/empirical-research/SKILL.md) | Compare a proposed change with the current approach using reproducible evidence and project goals. | [Try it](docs/examples.md#try-empirical-research) |
| [idea-validation](skills/idea-validation/SKILL.md) | Decide whether an idea warrants investment and identify the cheapest test that could change the decision. | [Try it](docs/examples.md#try-idea-validation) |
| [architecture-discovery](skills/architecture-discovery/SKILL.md) | Trace how an existing system works across components, interfaces, and data stores. | [Try it](docs/examples.md#try-architecture-discovery) |
| [decision-reassessment](skills/decision-reassessment/SKILL.md) | Revisit an accepted decision when the facts behind it change. | [Try it](docs/examples.md#try-decision-reassessment) |
| [assumption-check](skills/assumption-check/SKILL.md) | Identify which assumptions a decision depends on and what evidence would change it. | [Try it](docs/examples.md#try-assumption-check) |
| [grill-me](skills/grill-me/SKILL.md) | Test a plan for contradictions and hidden assumptions using concrete counterexamples. | [Try it](docs/examples.md#try-grill-me) |
| [threat-modeling](skills/threat-modeling/SKILL.md) | Trace what could break a design's guarantees, prioritize risks, and define checks for the proposed safeguards. | [Try it](docs/examples.md#try-threat-modeling) |
| [behavior-specification](skills/behavior-specification/SKILL.md) | Review expected behavior through concrete examples, decision tables, or diagrams before coding. | [Try it](docs/examples.md#try-behavior-specification) |
| [work-item-writer](skills/work-item-writer/SKILL.md) | Draft, file, update, or comment on a ticket as requirements and design decisions settle. | [Try it](docs/examples.md#try-work-item-writer) |
| [plan-proposal](skills/plan-proposal/SKILL.md) | Agree on an implementation plan by choosing between labeled options for each open question. | [Try it](docs/examples.md#try-plan-proposal) |
| [change-impact-analysis](skills/change-impact-analysis/SKILL.md) | Trace which consumers a proposed change would affect and how to check compatibility. | [Try it](docs/examples.md#try-change-impact-analysis) |
| [task-decomposition](skills/task-decomposition/SKILL.md) | Break an agreed change into small, independently reviewable PRs and identify what can run in parallel. | [Try it](docs/examples.md#try-task-decomposition) |

### Implement a change

| Skill | Use it to | Example |
| --- | --- | --- |
| [tdd](skills/tdd/SKILL.md) | Implement one behavior at a time through a failing test, a minimal fix, and refactoring with tests passing. | [Try it](docs/examples.md#try-tdd) |

### Review a change

| Skill | Use it to | Example |
| --- | --- | --- |
| [code-review](skills/code-review/SKILL.md) | Review a change for defects, regressions, readability, and review effort. | [Try it](docs/examples.md#try-code-review) |
| [dependency-boundary-audit](skills/dependency-boundary-audit/SKILL.md) | Check dependencies against agreed boundaries and see what architecture tests miss. | [Try it](docs/examples.md#try-dependency-boundary-audit) |
| [backward-compatibility-audit](skills/backward-compatibility-audit/SKILL.md) | Check whether older clients, scripts, or saved data still work with a changed implementation. | [Try it](docs/examples.md#try-backward-compatibility-audit) |
| [review-triage](skills/review-triage/SKILL.md) | Check existing review comments against the code and decide which fixes are justified. | [Try it](docs/examples.md#try-review-triage) |
| [implementation-verification](skills/implementation-verification/SKILL.md) | Check delivery against requirements and distinguish failures from design deviations. | [Try it](docs/examples.md#try-implementation-verification) |
| [test-gap-analysis](skills/test-gap-analysis/SKILL.md) | Find regressions the current tests could miss and the smallest checks that would catch them. | [Try it](docs/examples.md#try-test-gap-analysis) |
| [test-writer](skills/test-writer/SKILL.md) | Write or strengthen automated tests that catch specific regressions in observable behavior. | [Try it](docs/examples.md#try-test-writer) |
| [root-cause-analysis](skills/root-cause-analysis/SKILL.md) | Reproduce a failure for a ticket or trace it locally to distinguish competing causes. | [Try it](docs/examples.md#try-root-cause-analysis) |

### Simplify a codebase

| Skill | Use it to | Example |
| --- | --- | --- |
| [refactoring-safety](skills/refactoring-safety/SKILL.md) | Plan how to preserve observable behavior and side effects during a refactor. | [Try it](docs/examples.md#try-refactoring-safety) |
| [overengineering-audit](skills/overengineering-audit/SKILL.md) | Find avoidable complexity in existing code and evaluate simpler alternatives against the same requirements. | [Try it](docs/examples.md#try-overengineering-audit) |
| [dead-code-audit](skills/dead-code-audit/SKILL.md) | Find unreachable code and distinguish removal candidates from unresolved uses. | [Try it](docs/examples.md#try-dead-code-audit) |
| [dependency-audit](skills/dependency-audit/SKILL.md) | Find unused or overlapping packages and check the risks of removing or moving them. | [Try it](docs/examples.md#try-dependency-audit) |

### Write project documentation

| Skill | Use it to | Example |
| --- | --- | --- |
| [adr-writer](skills/adr-writer/SKILL.md) | Record one accepted architectural decision, why it was chosen, and its consequences. | [Try it](docs/examples.md#try-adr-writer) |
| [docs-writer](skills/docs-writer/SKILL.md) | Write a guide for a specific reader or update instructions affected by a change. | [Try it](docs/examples.md#try-docs-writer) |
| [docs-audit](skills/docs-audit/SKILL.md) | Find stale instructions, conflicts, and redundant documentation. Recommend what to keep or change without editing files. | [Try it](docs/examples.md#try-docs-audit) |
| [domain-glossary](skills/domain-glossary/SKILL.md) | Clarify business terms in context and record agreed meanings when requested. | [Try it](docs/examples.md#try-domain-glossary) |
| [readme-writer](skills/readme-writer/SKILL.md) | Turn a project's code, commands, and examples into a README. | [Try it](docs/examples.md#try-readme-writer) |
| [readme-audit](skills/readme-audit/SKILL.md) | Check README claims, links, and instructions against the project without editing files. | [Try it](docs/examples.md#try-readme-audit) |
| [agents-md-writer](skills/agents-md-writer/SKILL.md) | Create, patch, shorten, or review AGENTS.md and link task-specific guides while preserving rules and exceptions. | [Try it](docs/examples.md#try-agents-md-writer) |
| [skill-audit](skills/skill-audit/SKILL.md) | Check when a skill should activate, what it delivers, and what it changes. | [Try it](docs/examples.md#try-skill-audit) |

### Finish or transfer work

| Skill | Use it to | Example |
| --- | --- | --- |
| [commit-split](skills/commit-split/SKILL.md) | Group mixed Git changes by intent and create local commits when requested. | [Try it](docs/examples.md#try-commit-split) |
| [context-handoff](skills/context-handoff/SKILL.md) | Pass the state of one task to another chat, agent, or teammate across checkouts or machines. | [Try it](docs/examples.md#try-context-handoff) |
| [retro](skills/retro/SKILL.md) | Review a session with your agent, keep what worked and choose one improvement to try. | [Try it](docs/examples.md#try-retro) |

### Workflow Commands

| Command | Use it to | Example |
| --- | --- | --- |
| [ps-design](skills/ps-design/SKILL.md) | Group independent choices with plan-proposal. Use grill-me when a missing constraint blocks the whole next step. | [Try it](docs/examples.md#try-ps-design) |
| [ps-debug](skills/ps-debug/SKILL.md) | Trace a failure to a regression check and verify a fix when requested. | [Try it](docs/examples.md#try-ps-debug) |
| [ps-refactor](skills/ps-refactor/SKILL.md) | Identify affected consumers and plan checks to preserve behavior during a refactor. | [Try it](docs/examples.md#try-ps-refactor) |
| [ps-review](skills/ps-review/SKILL.md) | Combine code-review and implementation-verification to assess merge risks and task completion in one report. | [Try it](docs/examples.md#try-ps-review) |
| [ps-feedback](skills/ps-feedback/SKILL.md) | Triage review comments, apply approved fixes and verify the result. | [Try it](docs/examples.md#try-ps-feedback) |
| [ps-ship](skills/ps-ship/SKILL.md) | Check merge risk and task delivery before proposing a local commit split. | [Try it](docs/examples.md#try-ps-ship) |

## Installation options

Clients may cache the entire local plugin directory, including ignored files such as `.ai/handoffs/`, `.tmp/`, and `.venv/`. For local testing, [extract the commit you want to test](docs/publishing.md#check-the-release). For Codex and Claude Code, run the [plugin installation commands](#install-the-plugin) from the extracted directory, replacing `Skr0ls/skills` with `"$PWD"`. Keep that directory available while the marketplace uses it.

For OpenCode 2, append the absolute path of the extracted directory to the `plugins` array in `opencode.json`. Remove that entry to uninstall a local copy. For Kimi Code, use `/plugins install /absolute/path/to/source` inside the client. Kimi copies the directory at install time. Point both clients at the directory containing `skills/`. The skills-only ZIP attached to releases omits the native OpenCode and Kimi plugins.

List the portable catalog with [the skills CLI](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-add). Use Node.js with `npx` or an existing `skills` executable.

```sh
collection=Skr0ls/skills/skills
npx skills add "$collection" --list
```

The final `/skills` limits discovery to the portable catalog. To use a local checkout, set `collection="$PWD/skills"` from its root instead.

### Global installation

Choose **one** command for your user account. Check the destination paths before confirming.

```sh
npx skills add "$collection" --global --agent codex --skill grill-me plan-proposal --copy
```

```sh
npx skills add "$collection" --global --agent opencode --skill grill-me plan-proposal --copy
```

Replace the agent ID with any [supported agent](https://github.com/vercel-labs/skills/blob/main/docs/agents.md). To install the whole catalog for that target, replace the skill selection with `--skill '*'`. The `--all` flag selects all agents too.

**Codex and OpenCode share a directory.** With CLI 1.9.0, either command writes to `~/.agents/skills/`, even with `--copy`. Both clients can discover those skills. Check the installed paths with `npx skills list --global --agent codex` or substitute `opencode`.

### Keep a skill in one client's directory

For a client-specific copy, start at the root of a local checkout and choose an unused destination. The default paths below were tested with Codex 0.177.4 and [OpenCode](https://opencode.ai/docs/skills/) 2.3.0. Choose one `target` before running the copy.

```sh
collection="$PWD/skills"
target="${CODEX_HOME:-$HOME/.codex}/skills"
# target="${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills"

mkdir -p "$target" &&
  mkdir "$target/grill-me" &&
  cp -R "$collection/grill-me/." "$target/grill-me/"
```

The second `mkdir` stops the copy if the skill already exists. This also works without Node.js. Manual copies have no CLI lock entry. Check for an existing shared copy if the skill still appears in another client.

### Project installation

From the **destination project**, use the same `collection` value and omit `--global`. Choose **Project** if prompted.

```sh
npx skills add "$collection" --skill grill-me plan-proposal --agent codex claude-code --copy
```

CLI 1.9.0 creates separate copies under `.agents/skills/` and `.claude/skills/` plus `skills-lock.json`. A local source in the lock file can depend on your checkout layout. Without Node.js, copy each complete skill directory into an unused path under the appropriate project directory.

### Before reinstalling

Compare **each destination** with the local source and save any edits you want to keep. For example, check both project copies of `grill-me` from the destination project, using the absolute local `collection` path.

```sh
diff -ru "$collection/grill-me" .agents/skills/grill-me
diff -ru "$collection/grill-me" .claude/skills/grill-me
```

Repeat for each selected skill. For global installs, check the paths shown by the CLI. In 1.9.0, `skills list --json` missed an edit made only in the Claude Code copy. Decline unexpected overwrites. Passing `-y` skips confirmation and can replace edited files.

## Updating

Choose the method you used to install the skills. A plugin update covers the whole collection. If you ran `npx skills add`, use [the skills CLI](#update-individual-skills) even if your agent is Codex or Claude Code.

### Codex plugin

Run these commands in a terminal from any directory. The first refreshes the [Codex marketplace](https://developers.openai.com/plugins/build/plugins) for this repository and updates the installed plugin. The second shows its version.

```sh
codex plugin marketplace upgrade skr0ls
codex plugin list --marketplace skr0ls
```

Look for `portable-skills@skr0ls` with status `installed, enabled`. Start a new session to use the updated skills.

### Claude Code plugin

Run these commands in a terminal from any directory. Check the version on the first line of the final command's output.

```sh
claude plugin marketplace update skr0ls
claude plugin update portable-skills@skr0ls
claude plugin details portable-skills@skr0ls
```

Run `/reload-plugins` in Claude Code or restart it. To [enable automatic updates](https://code.claude.com/docs/en/plugins/install#turn-auto-update-on-or-off-for-a-marketplace), open `/plugin` → **Marketplaces** → **skr0ls** and turn on auto-update. Claude Code leaves it off by default for third-party marketplaces.

### OpenCode plugin

For the GitHub installation, use the same package target you installed. Start a fresh session and ask the agent to load `plan-proposal`. If an older copy wins, check your project and shared skill directories for the same ID.

```sh
opencode plugin update github:Skr0ls/skills
opencode plugin list
```

To uninstall, run `opencode plugin remove github:Skr0ls/skills`.

### Kimi Code plugin

Repeat the [installation commands](#install-the-plugin) inside Kimi Code and check the version in `/plugins info portable-skills`. To uninstall, run `/plugins remove portable-skills`, confirm removal and use `/reload`.

### GitHub Copilot CLI plugin

```sh
copilot plugin marketplace update skr0ls
copilot plugin update portable-skills@skr0ls
copilot plugin list
```

Start a new session. To uninstall, run `copilot plugin uninstall portable-skills@skr0ls`.

### Cursor local plugin

Run `git -C "$HOME/.cursor/plugins/local/portable-skills" pull --ff-only` and reload Cursor. To uninstall, move the clone outside the local plugins directory. For a one-session mount, update the source checkout and restart with the same `--plugin-dir`.

### Antigravity CLI plugin

From the parent of the fresh clone, run `git -C portable-skills pull --ff-only`. Save any edits to the installed copy, then repeat `agy plugin install ./portable-skills`. Check the version with `agy plugin list --json`. To uninstall, run `agy plugin uninstall portable-skills`.

### Update individual skills

[Save any local edits](#before-reinstalling) first. For a global install, run these commands one at a time in a terminal. Replace `plan-proposal` with the name of the skill you installed.

```sh
npx skills check --global plan-proposal
npx skills update --global plan-proposal
npx skills check --global plan-proposal
```

The first check reports available updates. After updating, the last check should find the skill with no pending update. If it finds no matching skill, check the name and where you installed it. For a project install, run the commands from the project root and replace `--global` with `--project`.

You can [list several skill names](https://github.com/vercel-labs/skills/blob/main/docs/commands.md#skills-update) separated by spaces. Running `update` without names updates **all tracked skills** in that scope, including skills from other collections.

If you copied files by hand, compare your copy with the new skill directory and merge the changes manually.

## Add a skill

Each directory under [skills/](skills/) holds one task. To create and validate a skill, use Python 3.10+ and run the following from the repository root in a POSIX shell.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Choose an unused kebab-case name. This example starts a skill for checking links in documentation.

```sh
python scripts/new_skill.py docs-link-audit
```

The generator creates `skills/docs-link-audit/SKILL.md` from the [template](SKILL_TEMPLATE.md) and refuses to overwrite an existing directory. Replace every `[TODO: ...]` marker. Describe when the skill applies, what it may change, and how to verify its output.

Keep each portable `SKILL.md` within 8,000 UTF-8 bytes including frontmatter and line endings. We observed Codex CLI 0.177.4 truncate longer files on explicit invocation. Keep decisions, safeguards and output requirements inline. Link optional details in `references/` where needed. Use `scripts/` for repeatable operations and `assets/` for reusable files. See [AGENTS.md](AGENTS.md) for the authoring rules.

Add [agents/openai.yaml](skills/code-review/agents/openai.yaml) for the Codex menu. Use a distinct display name of up to 27 characters and a short description of up to 39 characters for an 80-column terminal. Start the example prompt with `Use $portable-skills:<name> to`. Omit `policy` for ordinary skills so Codex can select them automatically.

Reserve the `ps-` prefix for [Workflow Commands](#run-a-workflow-command). Include all supporting skills in the selective install command above. The site reuses that line. Follow [ps-review](skills/ps-review/SKILL.md) for the Claude Code argument hint and the explicit invocation flag shared with Kimi. In [agents/openai.yaml](skills/ps-review/agents/openai.yaml), disable implicit invocation, lead with the command ID in the display name and use the full plugin name in the starter prompt. The [OpenCode plugin](integrations/opencode/index.js) uses the same short description as Codex.

For each new portable skill, update the skill count at the top of this README and add one row to the [catalog](#skill-catalog). Link the name to `skills/<name>/SKILL.md` and **Try it** to `docs/examples.md#try-<name>`. In [docs/examples.md](docs/examples.md), add a `## Try <name>` section with a link to the skill directory, a request in a Markdown blockquote (`> `), and the expected result.

### Check your work

```sh
python scripts/validate_skills.py
python -m unittest discover
```

The validator checks names, metadata, directory layout, size and unfinished templates. It follows local Markdown links and images from `SKILL.md` through linked Markdown files and checks explicit `<skill-dir>/` paths in code. Use exact filenames inside the skill directory. Symlinks are rejected along these paths. Remote URLs and heading anchors are outside this check.

Look for `0 failed` in the summary. The tests also compare portable skills with the README count, catalog links, and usage examples.

For the OpenCode integration, run `bun test tests/opencode.test.js`. For changes to interactive pages, run the browser checks from the repository root with Python 3.10+ and Node.js 24. The first two commands install test dependencies and Chromium. The tests use temporary files and offline browser contexts.

```sh
npm --prefix tests ci --ignore-scripts
tests/node_modules/.bin/playwright-core install --only-shell chromium
node --test tests/browser.mjs
```

For plugin changes, follow the [release and directory checks](docs/publishing.md).

Test the skill itself with two similar requests. For the link audit example, “Which links in the contributor guide are broken?” should produce findings without edits. “Fix the broken links in the contributor guide” should skip the audit.

### Check for overlapping triggers

Run `python -B scripts/skill_overlap.py` from the repository root, optionally followed by a portable skill name. The scanner compares the descriptions in `skills/` and prints a review list followed by the full catalog. It flags matching quoted triggers, identical descriptions, or at least two shared words after filtering common words and trailing “Skip” clauses. Matches are advisory. Invalid input stops the scan.

Use the local [skill-overlap](.agents/skills/skill-overlap/SKILL.md) to check whether the same request could actually select both skills, including paraphrases the scanner misses. Use [skill-test](.agents/skills/skill-test/SKILL.md) for isolated behavioral trials.

The [skill routing suite](evals/routing/README.md) checks automatic selection across the catalog, including ambiguous requests and cases where no skill should load.

The [retro regression suite](evals/retro/README.md) checks whether a retrospective explains avoidable rework, preserves uncertainty and leaves a clean session alone. It includes labeled examples for calibrating a judge and prepares blind comparisons in two orders.

The [code review regression suite](evals/code-review/README.md) covers conflict recovery, observable side effects, compatibility, concurrent edits and readability. It includes paired controls, a routing check and examples for calibrating a judge. Unit tests check the fixtures and scoring logic offline. Agent trials run separately.

The [documentation audit regression pair](evals/docs-audit/README.md) checks whether an agent catches a missing prerequisite across two guides even when every link works.

The [approval scenarios](evals/agents-md-writer/README.md) test instructions for resolving conflicts between a ticket, product commitments and an ADR. Compare a valid exception with missing approval and an exception for an earlier release.

The [startup context case](evals/context-limit/README.md) checks whether reviewers spot a rule lost to a UTF-8 byte limit and propose testing both the affected jobs and a working exception.

Both maintainer skills use [`metadata.internal`](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md). From this checkout, `npx skills add . --list` should show only the portable catalog. Use `INSTALL_INTERNAL_SKILLS=1 npx skills add . --list` to include maintainer tools. CLI 1.9.0 can also install an internal skill by explicit name from the repository root. Keep the installation source scoped to `skills/`.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for pull requests and [SECURITY.md](SECURITY.md) for private vulnerability reports.

## License

[MIT](LICENSE) © 2026 Skr0ls.
