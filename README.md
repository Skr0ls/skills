<img src="assets/icon.svg" width="88" height="88" alt="Portable Skills" align="right">

# Generic agent skills

A collection of portable skills for coding agents.

Use a skill directly from its directory, [install selected skills](#install-selected-skills), or [install the full collection as a plugin](#install-the-plugin).

| Skill | Use it to |
| --- | --- |
| [adr-writer](skills/adr-writer/SKILL.md) | Record one accepted architectural decision, why it was chosen, and its consequences. |
| [agents-md-writer](skills/agents-md-writer/SKILL.md) | Create, patch, or review AGENTS.md with verified project facts and rules you choose. |
| [architecture-discovery](skills/architecture-discovery/SKILL.md) | Trace how an existing system works across components, interfaces, and data stores. |
| [change-impact-analysis](skills/change-impact-analysis/SKILL.md) | Trace which consumers a proposed change would affect and how to check compatibility. |
| [code-review](skills/code-review/SKILL.md) | Review a change for defects, regressions, and code that is hard to follow. |
| [commit-split](skills/commit-split/SKILL.md) | Group mixed Git changes by intent and create local commits when requested. |
| [context-handoff](skills/context-handoff/SKILL.md) | Save the state of one task for another chat, agent, or teammate. |
| [dead-code-audit](skills/dead-code-audit/SKILL.md) | Find unreachable code and distinguish removal candidates from unresolved uses. |
| [dependency-audit](skills/dependency-audit/SKILL.md) | Find unused or overlapping packages and check the risks of removing or moving them. |
| [grill-me](skills/grill-me/SKILL.md) | Challenge a plan before implementation and record the decisions that matter. |
| [idea-validation](skills/idea-validation/SKILL.md) | Decide whether an idea warrants investment and identify the cheapest test that could change the decision. |
| [implementation-verification](skills/implementation-verification/SKILL.md) | Check delivered behavior against the agreed requirements and identify missing evidence. |
| [overengineering-audit](skills/overengineering-audit/SKILL.md) | Find avoidable complexity in existing code and evaluate simpler alternatives against the same requirements. |
| [plan-proposal](skills/plan-proposal/SKILL.md) | Agree on an implementation plan through numbered recommendations with expandable alternatives. |
| [readme-audit](skills/readme-audit/SKILL.md) | Check README claims, links, and instructions against the project without editing files. |
| [readme-writer](skills/readme-writer/SKILL.md) | Turn a project's code, commands, and examples into a README. |
| [refactoring-safety](skills/refactoring-safety/SKILL.md) | Plan how to preserve observable behavior and side effects during a refactor. |
| [root-cause-analysis](skills/root-cause-analysis/SKILL.md) | Trace a failure to its cause or identify the check that would distinguish the remaining explanations. |
| [skill-audit](skills/skill-audit/SKILL.md) | Check when a skill should activate, what it delivers, and what it changes. |
| [test-gap-analysis](skills/test-gap-analysis/SKILL.md) | Find regressions the current tests could miss and the smallest checks that would catch them. |
| [test-writer](skills/test-writer/SKILL.md) | Write or strengthen automated tests that catch specific regressions in observable behavior. |

## Install the plugin

[Codex](https://developers.openai.com/plugins/build/plugins) and [Claude Code](https://code.claude.com/docs/en/plugins/create-marketplace) can load the entire `skills/` catalog as `portable-skills@skr0ls`. Use one installation method per client to avoid duplicate skills.

Run the commands for your client from any directory.

**Codex**

```sh
codex plugin marketplace add Skr0ls/skills
codex plugin add portable-skills@skr0ls
codex plugin list --marketplace skr0ls
```

**Claude Code**

```sh
claude plugin marketplace add Skr0ls/skills
claude plugin install portable-skills@skr0ls
claude plugin details portable-skills@skr0ls
```

Start a fresh session and look for `portable-skills:grill-me`. The plugin registers only portable skills. The maintainer tools under `.agents/skills/` remain available when working in this repository.

For local development, run the marketplace command from a clean checkout and replace `Skr0ls/skills` with `"$PWD"`. Keep the checkout available for updates. Both clients may copy the whole directory into their caches, so keep private notes and local environments elsewhere.

## Install selected skills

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

For a client-specific copy, use the local checkout and an unused destination. The default paths below were tested with Codex 0.177.4 and [OpenCode](https://opencode.ai/docs/skills/) 2.3.0. Choose one `target` before running the copy.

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

## Try adr-writer

Give your agent the [adr-writer directory](skills/adr-writer/) and the source of an agreed decision, such as a design note or a decision summary from [grill-me](#try-grill-me).

> Create an ADR in this project. We agreed to move CSV exports to background jobs because they can exceed the gateway timeout. The gateway policy prevents increasing it. PDF exports stay synchronous. We haven't picked a queue yet.

The agent follows the project's Architecture Decision Record (ADR) format and links related decisions. It leaves the queue choice open. Ask for a draft to preview the Markdown in chat without writing files.

## Try agents-md-writer

Give your agent the [agents-md-writer directory](skills/agents-md-writer/) and open the project. You can start without a list of rules.

> Initialize AGENTS.md so a new agent can find the setup instructions and available checks. Keep it short.

The agent verifies facts such as where a command runs and which environment it needs. You decide when running it is mandatory. To change one rule, specify its scope and exceptions.

> Update the catalog's AGENTS.md. When changing JSON schemas in `catalog/schema/`, also run the schema check. Documentation-only changes are exempt from that extra check.

Ask for a draft to preview the wording, or a read-only review to find stale commands and conflicting rules. Independent critique is optional. The skill leaves hooks and CI unchanged.

## Try architecture-discovery

Give your agent the [architecture-discovery directory](skills/architecture-discovery/) and point it to a repository, subsystem, or operation.

> Walk me through a handoff in this collection. Who gathers workspace information, who writes the brief, and how does the final path reach the next chat?

The agent maps responsibilities and follows the operation from its entry point to the result. It cites the relevant files and identifies any steps that depend on configuration or systems it cannot inspect. The project stays unchanged.

## Try change-impact-analysis

Give your agent the [change-impact-analysis directory](skills/change-impact-analysis/), the project, and the behavior you want to change. Mention any guarantees you need to keep.

> What would break if `save_handoff.py` printed a single JSON object with a `path` field on success? Users still need a prompt they can paste into another chat. Which consumers need updates and what should we test?

The agent traces each effect to a consumer, explains what would change, and suggests focused checks. It flags assumptions and gaps such as callers outside the repository. The analysis leaves the project untouched.

## Try code-review

Give your reviewer the [code-review directory](skills/code-review/), the change, and its baseline. Include the intended behavior if it is missing from the project.

> Review this change before merge. Retrying a booking must preserve its original position in the queue.

The reviewer compares behavior across revisions, checks each concern against callers and tests, and reads the changed code for clarity. It reports concrete defects separately from readability suggestions and leaves the project unchanged.

For an independent review, start a fresh session with the original task, constraints, and changes. Leave out the author's conclusions.

## Try commit-split

Give your agent access to the [commit-split directory](skills/commit-split/) and open the Git checkout with your changes. To preview the split, ask for a plan.

> How would you split these changes into reviewable commits? The README contains edits for two different tasks.

To create local commits, say which changes to include or leave alone.

> Split the changes into logical commits and commit them. Keep each fix with its tests. Leave my staged notes untouched.

The agent reports commit hashes, verification results, and remaining changes. It never pushes or rewrites existing commits.

## Try context-handoff

Give the agent working on your task access to the [context-handoff directory](skills/context-handoff/). Ask it to preserve anything a fresh session would struggle to recover.

> Prepare a brief handoff for a new chat. Keep the failed approaches, the reason we rejected retries, and which tests still need to run.

The helper saves and verifies a Markdown file under `.ai/handoffs/` in the target project. The agent returns one line you can paste directly into the next chat.

```text
Resume from /absolute/path/to/.ai/handoffs/payment-refactoring.md
```

Reusing a topic creates a numbered file and the prompt includes its actual path. Ask for chat-only output to skip the write. If the recipient cannot access the checkout, share the file and any relevant local changes separately.

The helpers use Python 3.10+ and the standard library. The Git snapshot lists up to 30 paths per category and reports omitted counts. Without Git, the agent can still prepare a handoff. The skill leaves Git staging and ignore rules unchanged.

## Try dead-code-audit

Give your agent the [dead-code-audit directory](skills/dead-code-audit/) and name a symbol, module, or change to inspect.

> Audit the handoff helpers for dead code. I can't find a Python caller for `save_handoff.py`. Is it still used?

The agent checks entry points outside the module, including commands in skill instructions. It cites evidence for each removal candidate and lists unresolved uses separately. The audit leaves files untouched.

## Try dependency-audit

Give your agent the [dependency-audit directory](skills/dependency-audit/) and point it to a package, workspace, or repository.

> Do we still need PyYAML in requirements.txt? I can't find an import named PyYAML.

The agent maps the package to the modules it provides and checks which tools use them. Here, the skill validator imports `yaml` from PyYAML. The audit reports its evidence and leaves the environment unchanged.

## Try grill-me

Give your agent access to the [grill-me directory](skills/grill-me/) so it can read the instructions, review dimensions, and summary template. Open the project you want to discuss and ask for a critical review.

> Grill me on this plan before we write code. Users will be able to retry an interrupted file import. We need to avoid duplicate records.

The agent checks the existing flow, asks about the most consequential open decision, and recommends an option with its trade-offs. You can revise a decision, defer it, or stop. At the end, keep the summary in chat or save it in the project. Give a future session the saved path to resume the discussion.

## Try idea-validation

Give your agent the [idea-validation directory](skills/idea-validation/), the problem, and any evidence about how people handle it today.

> Should we build a custom installer for this collection? We want to install selected skills in two agents without losing local edits. Compare the current workflow with existing tools and suggest a cheap way to test the need.

The agent separates observations from preferences and predictions, recommends whether to proceed, and describes what result would change its assessment. It leaves the experiment unrun and the project untouched. Use [grill-me](#try-grill-me) to challenge a proposed design once the goal is settled.

## Try implementation-verification

Give your agent the [implementation-verification directory](skills/implementation-verification/), the change to inspect, and the original request or existing specification with any corrections.

> Check the current handoff helper against these requirements. Saving twice with the same topic must preserve both files. Each success must print exactly one line starting with `Resume from` and pointing to the file just created. A failed save must produce no resume prompt.

For an [OpenSpec](skills/implementation-verification/references/openspec.md) project, name the change and ask the agent to check its requirements and scenarios. The report cites the source of each requirement separately from the evidence that the implementation satisfies it. A checked task alone cannot establish that the behavior works. The skill leaves code and specifications untouched.

## Try overengineering-audit

Give your agent the [overengineering-audit directory](skills/overengineering-audit/) and specify the change or component to inspect. The default scope is the current working tree changes, including relevant new files.

> Audit the handoff helpers for overengineering. Could we simplify how they save files while keeping existing notes safe when two sessions write at once?

The audit leaves files untouched. Each finding explains a concrete cost, a simpler alternative, its trade-offs, and how to verify that required behavior survives. Questions that could change the verdict appear separately. An audit can return zero findings.

## Try plan-proposal

Give your agent the [plan-proposal directory](skills/plan-proposal/) and the outcome you want. For a critical interview about an existing plan, use [grill-me](#try-grill-me).

> Propose a plan for updating selected skills in two agents. Local edits must survive. Show me the decisions and alternatives before writing code.

Expand a recommendation to see its rationale and alternatives. Selecting options drafts a reply locally. Send the codes in chat to confirm them. For example, `1, 3B` accepts recommendation 1 and the second alternative for item 3. Item 2 stays open.

The [renderer](skills/plan-proposal/scripts/render_plan.py) uses Python 3.10+ and the standard library. Depending on the client, the agent embeds the round, links a standalone HTML page, or presents it in text. Ask for chat only to skip creating a file. Approval leaves the project unchanged.

## Try readme-audit

Give your agent the [readme-audit directory](skills/readme-audit/) and the checkout or release the README describes.

> Check the [Add a skill](#add-a-skill) instructions from a fresh checkout. Where would a contributor get stuck?

The agent follows the steps in order, cites evidence for each mismatch, and separates confirmed problems from unverified claims. It leaves files untouched. Use [readme-writer](#try-readme-writer) to apply corrections.

## Try readme-writer

Open the project you want to document in your coding agent. Give the agent the contents of [SKILL.md](skills/readme-writer/SKILL.md) or point it to that file if it can read this checkout. The skill itself needs no Python setup.

**Preview a full README**

> Draft a README for this project. Show the shortest way to try it from a fresh checkout and how to tell it worked. Return Markdown and leave the files untouched.

**Edit one section in place**

> Update only the setup section of README.md. Check the commands against the current project and tell me which ones you ran.

In both cases, the agent should check commands against the project, distinguish what it ran from what it inspected, and flag missing information outside the README. Use this skill when you want a draft or an edit. Audit-only requests fall outside its scope.

## Try refactoring-safety

Give your agent the [refactoring-safety directory](skills/refactoring-safety/), the current implementation, and the structural change you have in mind.

> I want to separate Git invocation, parsing, and rendering in the handoff snapshot helper. How can we check that it behaves the same before and after each step?

The agent identifies what to observe beyond the returned JSON, which checks already protect it, and which differences should stop the refactor. It leaves the checkout unchanged. Use [test-writer](#try-test-writer) to turn the plan into executable tests.

## Try root-cause-analysis

Give your agent the [root-cause-analysis directory](skills/root-cause-analysis/), a failing example, and any relevant logs or working examples.

> A German request sometimes returns the English page title. The same request succeeds on another worker. Can you reproduce this locally and tell me what the incident logs prove?

The agent reports what it could confirm, which explanations remain plausible, and the next check or correction. It leaves the project unchanged. A local reproduction can establish a bug even when the logs cannot tie it to the incident.

## Try skill-audit

Give your agent the [skill-audit directory](skills/skill-audit/) and the skill you want reviewed, including its helpers. If available, include an original request and the result you received.

> Audit `agents-md-writer`. Would it distinguish a permanent rule from a one-off instruction? Check whether asking for a draft could change my files.

The report compares a request the skill should handle with a similar request it should skip. It separates observations from predictions and suggests a focused check for each finding. Calling a skill by name can demonstrate its behavior but cannot establish automatic selection.

## Try test-gap-analysis

Give your agent the [test-gap-analysis directory](skills/test-gap-analysis/), the behavior to assess, and access to the relevant code and tests.

> Retrying a batch must return the original row count without notifying subscribers again. Would our tests catch a duplicate notification? What is the smallest check that would protect us?

The agent traces the retry through the test setup and assertions. It identifies the check that would fail or explains how the fault could escape. It reports gaps and missing evidence separately and leaves the tests unchanged.

## Try test-writer

Give your agent the [test-writer directory](skills/test-writer/), the code under test, and the behavior to protect. Include a bug report or acceptance example if it explains the expected result.

> Add regression tests for batch retries. A retry must return the original row count even if the input changes. Subscribers should receive exactly one notification across both attempts.

The agent checks existing coverage, writes focused tests using the project's tools, and reports what it ran. If the current code violates the contract, the agent keeps the failing regression test and explains the failure. Ask for a draft to leave files untouched. For a report on missing checks, use [test-gap-analysis](#try-test-gap-analysis).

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

Keep the instructions self-contained. Add `scripts/` for repeatable operations, `references/` for longer guidance, or `assets/` for reusable files only as needed. See [AGENTS.md](AGENTS.md) for the authoring rules.

### Check your work

```sh
python scripts/validate_skills.py
python -m unittest discover
```

The validator uses PyYAML to check names, metadata, directory layout, and unfinished templates. Look for `0 failed` in its summary. The unit tests exercise the authoring tools and handoff helpers.

For plugin releases, bump the version in [plugin.json](plugin.json) and [.claude-plugin/plugin.json](.claude-plugin/plugin.json) together. Run `claude plugin validate --strict .` and `claude plugin validate --strict .claude-plugin/plugin.json`. Check [both installations](#install-the-plugin) from a separate project and compare the registered skills with `skills/`.

Test the skill itself with two similar requests. For the link audit example, “Which links in the contributor guide are broken?” should produce findings without edits. “Fix the broken links in the contributor guide” should skip the audit.

### Check for overlapping triggers

Run `python -B scripts/skill_overlap.py` from the repository root, optionally followed by a portable skill name. The scanner compares the descriptions in `skills/` and prints a review list followed by the full catalog. It flags matching quoted triggers, identical descriptions, or at least two shared words after filtering common words and trailing “Skip” clauses. Matches are advisory. Invalid input stops the scan.

Use the local [skill-overlap](.agents/skills/skill-overlap/SKILL.md) to check whether the same request could actually select both skills, including paraphrases the scanner misses. Use [skill-test](.agents/skills/skill-test/SKILL.md) for isolated behavioral trials.

Both maintainer skills use [`metadata.internal`](https://github.com/vercel-labs/skills/blob/main/docs/creating-skills.md). From this checkout, `npx skills add . --list` should show only the portable catalog. Use `INSTALL_INTERNAL_SKILLS=1 npx skills add . --list` to include maintainer tools. CLI 1.9.0 can also install an internal skill by explicit name from the repository root. Keep the installation source scoped to `skills/`.

## Archived .NET prototypes

Commit `64f7d40` preserves the CQRS generators, examples, and tests. View the backlog with `git show 64f7d40:SKILL_IDEAS.md`. Before reuse, address output paths that can escape the project, ambiguous project selection, and duplicate parameter names.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for pull requests and [SECURITY.md](SECURITY.md) for private vulnerability reports.

## License

[MIT](LICENSE) © 2026 Skr0ls.
