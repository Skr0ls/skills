---
name: skill-name
description: Clear trigger contract. State when to use this skill and when not to use it.
---

# Purpose

Describe the single task this skill performs.

Keep this section short. One or two sentences are enough.

# Use when

- Use this skill when ...
- Use this skill when ...
- Use this skill when ...

# Do not use when

- Do not use this skill when ...
- Do not use this skill for broad feature generation.
- Do not use this skill when another more specific skill exists.

# Inputs

Required:

- Input 1.
- Input 2.
- Input 3.

Optional:

- Optional input 1.
- Optional input 2.

# Output

This skill may:

- Create or update ...
- Generate ...
- Report ...

This skill must not:

- Modify unrelated files.
- Create a full feature slice.
- Make architectural decisions outside the requested task.

# Workflow

1. Inspect the relevant existing files.
2. Identify the smallest correct change.
3. Use `references/` only when additional context is required.
4. Use `assets/` when a template exists.
5. Use `scripts/` when deterministic generation or validation is available.
6. Apply the change or produce the requested output.
7. Report what changed and what was intentionally not changed.

# Rules

- Do exactly one task.
- Follow existing project conventions.
- Prefer the smallest correct change.
- Do not invent missing architecture.
- Do not touch files outside the output contract.
- Do not add dependencies unless explicitly requested.

# Tooling

Use these only when present and relevant:

- `scripts/` for deterministic generation or validation.
- `assets/` for templates, snippets, or static files.
- `references/` for long conventions, examples, or decision rules.

# Safety

- Do not delete files unless explicitly requested.
- Do not overwrite existing files without checking their current contents.
- Do not run destructive commands.
- Prefer dry-run or preview mode when available.

# Report format

When finished, report:

1. What changed.
2. Which files were created or updated.
3. Why the change is atomic.
4. Any assumptions or limitations.
