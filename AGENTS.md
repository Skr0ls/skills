# AGENTS.md

## Purpose

Portable Agent Skills for AI coding agents.

Principle: **rich tooling, small prompt**. Keep prompts small; put deterministic work in scripts, long docs in references, reusable templates in assets, and one task per skill.

## Context policy

Load only the minimum context required for the current task. Do not recursively read repository files.

Read in this order:

1. `AGENTS.md`
2. relevant `skills/<skill-name>/SKILL.md`
3. files explicitly referenced by that skill
4. required assets, scripts, templates, or references
5. additional repository files only when necessary
6. `README.md` only when required

Do not read `README.md` by default. It is human-facing overview documentation and may duplicate `AGENTS.md`.

Read `README.md` only when:

- the user asks to update, check, rewrite, or use it;
- the task is about repository documentation;
- `AGENTS.md` or a skill explicitly requires a README section;
- no other source contains the needed information.

Stop reading when enough context has been gathered. Do not explore unrelated directories, skills, examples, or docs.

## Core rules

1. **One thing per skill.** No broad skills like `create-full-feature`, `build-vsa-slice`, or `implement-module`.
2. **Portable by default.** Keep canonical `SKILL.md` files runtime-agnostic. Put Codex/Claude/vendor-specific behavior in `adapters/`.
3. **Clear trigger contract.** `description` must say when to use and when not to use the skill. Front-load trigger words.
4. **Tooling over instructions.** Deterministic task → script. Repeated layout → template. Long context → reference file.
5. **No architecture invention.** Skills enforce existing conventions and generate/check one artifact. Only analysis/checker skills may reason about architecture.
6. **Safe in unknown repos.** Scripts must not delete, overwrite, install dependencies, or modify many files unless asked. Prefer dry-run, preview, or generated output paths.

## Structure

```txt
skills/<skill-name>/
  SKILL.md
  scripts/
  references/
  assets/
```

Only `SKILL.md` is required.

## Frontmatter

```md
---
name: skill-name
description: Clear trigger contract — when to use and when not to use.
---
```

Do not put vendor-specific fields in canonical skills.

## Skill body

Use this structure:

```md
# Purpose
# Use when
# Do not use when
# Inputs
# Output
# Workflow
# Rules
# Tooling
```

Keep `SKILL.md` short. Move long examples, framework details, templates, and reusable docs into `references/`, `assets/`, or `scripts/`.

## Naming

Use kebab-case. Name the exact task.

Good:

- `dotnet-cqrs-command-handler`
- `dotnet-cqrs-query-handler`
- `dotnet-ef-entity-configuration`
- `dotnet-feature-consistency-check`
- `sql-query-plan-check`
- `markdown-docs-polish`

Bad:

- `backend-helper`
- `make-feature`
- `full-vsa-generator`
- `code-cleanup`
- `best-practices`

## Skill types

- **Generator** — creates one artifact.
- **Checker** — inspects and reports.
- **Refactoring** — performs one bounded transformation.
- **Orchestrator** — selects atomic skills, explains order, stops on missing inputs. Must not generate a full feature slice or bypass atomic skills.

## Authoring workflow

1. Identify the smallest single task.
2. Pick a precise kebab-case name.
3. Write a trigger-focused description with boundaries.
4. Create `SKILL.md`.
5. Add `references/`, `assets/`, or `scripts/` only if they improve reliability.
6. Keep the skill runtime-agnostic.
7. Run validation scripts if available.
8. Report what changed and why.

## Validation checklist

- One task.
- Specific kebab-case name.
- Trigger-focused description with boundaries.
- Short `SKILL.md`.
- Long docs in `references/`.
- Templates in `assets/`.
- Safe scripts.
- No vendor-specific canonical fields.
- Exact output contract.

## Style

Be imperative and direct. Avoid vague advice, motivational text, generic AI concepts, and broad theory.

Good:

```txt
Generate exactly one command handler. Do not create endpoints, validators, tests, or commands.
```

Bad:

```txt
This skill helps you build robust enterprise-grade CQRS applications following best practices.
```

## Answer format

When modifying this repo, report:

1. what changed;
2. which skill was added or updated;
3. why it is atomic;
4. scripts, references, or assets added;
5. assumptions or limitations.
