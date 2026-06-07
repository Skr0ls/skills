# Agent Skills

Portable Agent Skills for AI coding agents.

This repository stores small, reusable, tool-assisted skills for coding agents such as Codex, Claude Code, and other Agent Skills-compatible runtimes.

The main principle is:

> Rich tooling, small prompt.

A skill should do exactly one task. Deterministic work belongs in scripts, long explanations belong in references, templates belong in assets, and the main `SKILL.md` should stay small and focused.

## Goals

- Keep skills portable across different AI coding agents.
- Avoid large "do everything" prompts.
- Prefer atomic, composable skills.
- Make repeated coding workflows more reliable with scripts and templates.
- Keep project-specific conventions explicit and reusable.

## Repository layout

```txt
.
├── AGENTS.md
├── README.md
├── SKILL_TEMPLATE.md
├── skills/
│   └── <skill-name>/
│       ├── SKILL.md
│       ├── scripts/
│       ├── references/
│       └── assets/
├── adapters/
│   ├── codex/
│   └── claude-code/
└── scripts/
    ├── validate_skill.py
    ├── list_skills.py
    ├── sync_codex_skills.py
    └── sync_claude_skills.py
```

## Skill structure

Each skill lives in its own directory:

```txt
skills/<skill-name>/
  SKILL.md          # required
  scripts/          # optional deterministic helpers
  references/       # optional long docs, conventions, examples
  assets/           # optional templates, snippets, static files
```

`SKILL.md` is the main entry point. It should contain the trigger contract, expected inputs, output contract, workflow, rules, and links to optional tooling.

## Minimal skill example

```md
---
name: dotnet-cqrs-command-handler
description: Generate exactly one .NET CQRS command handler for an existing command. Do not use for queries, endpoints, validators, tests, or full feature generation.
---

# Purpose

Generate one CQRS command handler that follows the existing project conventions.

# Use when

- A command contract already exists.
- The user asks to create or update one command handler.

# Do not use when

- The user asks to generate a full feature slice.
- The task is about queries, endpoints, validators, or tests.

# Inputs

Required:

- Command name.
- Return type.
- Target feature folder.
- DbContext abstraction, if persistence is needed.

Optional:

- Current user requirements.
- TimeProvider usage.
- Expected ErrorOr errors.

# Output

- Create or update exactly one command handler file.
- Do not create endpoints, validators, tests, commands, or entities.

# Workflow

1. Inspect the existing feature folder.
2. Match the project handler style.
3. Generate the smallest correct handler.
4. Use cancellation tokens in async calls.
5. Report what changed.

# Rules

- Do not wrap normal flow in useless try/catch.
- Do not start manual transactions unless required.
- Use existing project abstractions.
- Preserve the module boundaries.
```

## Naming conventions

Use kebab-case.

Good names:

```txt
dotnet-cqrs-command-handler
dotnet-cqrs-query-handler
dotnet-ef-entity-configuration
dotnet-feature-consistency-check
sql-query-plan-check
markdown-docs-polish
```

Bad names:

```txt
backend-helper
make-feature
full-vsa-generator
code-cleanup
best-practices
```

A skill name should answer:

> What exact task does this skill perform?

## Skill categories

### Generator skills

Create one concrete artifact.

Examples:

- command handler;
- query handler;
- endpoint mapping;
- validator;
- test skeleton;
- EF configuration.

### Checker skills

Inspect existing files and report issues.

Examples:

- feature consistency check;
- module boundary check;
- handler style check;
- error code consistency check.

### Refactoring skills

Apply one bounded transformation.

Examples:

- replace service call with mediator call;
- move inline validation to validator;
- extract EF configuration.

### Orchestrator skills

Choose and sequence smaller skills.

Orchestrators may classify the request, pick relevant atomic skills, and explain the order.

Orchestrators must not generate a full feature slice by themselves.

## Adding a new skill

1. Pick the smallest useful task.
2. Choose a precise kebab-case name.
3. Create a folder in `skills/<skill-name>/`.
4. Add `SKILL.md`.
5. Add scripts, references, or assets only when they improve reliability.
6. Keep the canonical skill portable.
7. Run validation scripts if available.

Example:

```bash
mkdir -p skills/dotnet-cqrs-command-handler/{scripts,references,assets}
touch skills/dotnet-cqrs-command-handler/SKILL.md
```

## Portability policy

Canonical skills should be runtime-agnostic.

Do not put Codex-only or Claude-only behavior directly into `skills/<skill-name>/SKILL.md` unless there is no portable alternative.

Runtime-specific configuration belongs in:

```txt
adapters/codex/
adapters/claude-code/
```

## Validation

Validation scripts may be added under `scripts/`.

Expected checks:

- every skill has `SKILL.md`;
- every skill has `name` and `description`;
- skill names use kebab-case;
- descriptions are not empty;
- no obvious broad skill names like `full-feature`, `backend-helper`, or `best-practices`;
- optional folders use expected names: `scripts/`, `references/`, `assets/`.

Example:

```bash
python scripts/validate_skill.py
```

## Agent instructions

Agents working in this repository must follow [`AGENTS.md`](./AGENTS.md).

In short:

- one task per skill;
- portable by default;
- clear trigger contract;
- tooling over long instructions;
- no large architectural decisions;
- safe in unknown repositories.

## Status

This repository is a work-in-progress personal skills library.

Initial focus:

- .NET CQRS skills;
- feature-slice helpers;
- checker skills;
- small code-generation templates;
- portable skill authoring conventions.

## License
