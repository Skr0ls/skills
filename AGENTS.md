# Portable skills

Build one technology-independent skill per task. Keep code, comments, and documentation in English.

## Context

- Read the relevant `skills/<name>/SKILL.md` first. Follow only the references needed for the task.
- Read `README.md` for repository setup or documentation work. Avoid scanning unrelated skills.
- Use `SKILL_TEMPLATE.md` when creating a skill. Keep drafts and technology-specific ideas outside `skills/`.

## Confidentiality

- Treat this repository and its history as public. Keep private code, patches, transcripts, logs, and raw trial artifacts outside the checkout.
- Build examples and evals from scratch using synthetic data. Preserve only the general behavior under test. Remove identifying names, paths, links, incident details, and distinctive business rules. If the source could still be inferred, keep the case private.
- Before committing or publishing, check the actual diff, commit messages, tag annotations, and any distributed files for private material.

## Authoring

- Name the exact action and result in kebab-case (up to 64 characters). Check for overlap with existing skills.
- Match `name` to the directory name. Use only `name` and `description` in portable skill frontmatter, except for `ps-*` commands. For maintainer skills in `.agents/skills/`, also set `metadata.internal` to `"true"` to exclude them from default CLI discovery.
- Give each portable skill a distinct Codex menu label, a short description and a plugin-qualified starter prompt in [agents/openai.yaml](skills/code-review/agents/openai.yaml). Keep automatic selection enabled for ordinary skills.
- For `ps-*` commands, require `disable-model-invocation: true` and a short `argument-hint`. Follow [ps-review](skills/ps-review/agents/openai.yaml) for the Codex menu and explicit invocation policy. Keep the command ID first in the display name. OpenCode shares the short description.
- Describe the task and result in one short sentence when that uniquely identifies the skill. For overlapping tasks, add the cue that distinguishes the closest alternative and a brief "Skip" clause. Keep workflow steps in the body. The limit is 1024 characters.
- Write short, imperative instructions. Specify the output, allowed changes, and how to verify the result.
- Define the skill's job and result. Leave permissions for tools, dependencies, configuration, and environments to the user's instructions, project policy, and host. Avoid blanket bans on prerequisites. Keep safeguards that protect data, preserve approval boundaries, or make the method valid.
- Add sections only for decisions the agent needs help making. Keep the skill independent of any particular agent runtime.
- Keep each portable `SKILL.md` within 8,000 UTF-8 bytes including frontmatter. Put deterministic work in `scripts/`, reusable output files in `assets/`, and longer guidance in `references/`. Link each resource where it is used.
- Keep scripts safe in an unfamiliar repository. Prefer previews and exclusive file creation. Require explicit user intent for overwrites, deletions, dependency installation, or bulk edits.

## Code readability

Group related statements into logical steps. Use a blank line where distinct steps run together. Keep closely related statements together. When writing or reviewing code, check whether names, conditions, and control flow are easy to follow. In reviews, point out specific reading difficulties and suggest the smallest useful edit, even if you also find bugs. Skip cosmetic preferences.

## Commits

Use [Conventional Commits](CONTRIBUTING.md#commit-messages) for new commits in this repository. Classify changes to skill instructions by their effect on behavior.

## Verification

Run the validator and unit tests from the repository root in the [Python environment described in the README](README.md#add-a-skill).

- For skill changes, run `python scripts/validate_skills.py`.
- For each added or modified skill, check one request that should trigger the skill and a similar request that should skip it. Verify the actual output and any file changes.
- When changing automatic selection, check the relevant [routing cases](evals/routing/README.md) with the full catalog visible. Add a direct case for each new automatically selectable skill.
- Before proposing a behavioral trial, [identify the decision it could change](ROADMAP.md#when-to-run-an-experiment). Use the project-local [skill-test](.agents/skills/skill-test/SKILL.md) for trials and version comparisons. Keep maintainer skills in `.agents/skills/` outside the portable catalog.
- For tooling changes, run `python -m unittest discover` and exercise the affected CLI in a temporary directory.
- For each changed skill, report the change, the single task it serves, resources added, verification, and remaining limitations.
