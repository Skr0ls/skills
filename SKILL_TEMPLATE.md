---
name: skill-name
description: Use this skill to <do one exact task>. Do not use it for <boundaries>.
---

# Purpose

<One sentence: what single task this skill performs.>

# Use when

- <Trigger 1>
- <Trigger 2>

# Do not use when

- <Boundary 1>
- <Boundary 2>

# Inputs

Required:

- <Input 1>
- <Input 2>

Optional:

- <Optional input 1>

# Output

- <Exact artifact/result this skill produces>
- May change: `<allowed files or paths>`
- Must not change: `<forbidden files or paths>`

# Workflow

1. Inspect relevant files.
2. Use referenced tooling/templates if available.
3. Make the smallest correct change.
4. Report changed files and assumptions.

# Rules

- Do exactly one task.
- Follow existing project conventions.
- Do not invent architecture.
- Do not modify unrelated files.

# Tooling

- Scripts: `<scripts/... or none>`
- Assets: `<assets/... or none>`
- References: `<references/... or none>`
