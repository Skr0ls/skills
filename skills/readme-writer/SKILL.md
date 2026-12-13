---
name: readme-writer
description: >-
  Write, rewrite, or update a README from the current repository. Use for a project,
  package, or component README, including a focused section such as setup or usage.
  Skip audit-only requests, translation or formatting alone, and other documentation.
---

# Workflow

## Choose the target

- Identify the reader, project boundary, and requested change. In a monorepo, distinguish workspace commands from package commands. Ask if multiple targets remain plausible.
- Read the existing README and local contribution rules. Follow the requested language, then the existing README or nearby docs. Preserve the filename and generated sections. For a focused edit, apply the steps below only to the requested section.

## Establish the facts

- Trace the main user task from an entry point or public interface to its implementation. Check examples or tests for real inputs, observable results, and limitations.
- For setup, inspect the relevant manifests, lockfiles, task definitions, configuration examples, and CI steps. Follow aliases to their targets. Distinguish required versions from versions used in CI, and local development from published installation.
- Treat old prose as a lead. Resolve conflicts against the current implementation for behavior and the actual build or run definitions for commands. Check claims of publication, support, or licensing against explicit evidence.
- Omit unsupported claims. If a missing fact blocks a usable first step, ask one focused question or deliver the verified portion and flag the gap separately. Never fill gaps with conventional commands, guessed URLs, badges, or roadmap items.
- Use configuration names and safe example values. Keep secrets, private environment files, and machine-specific paths out of the README.

## Write for first use

- Open with the project name and one concrete sentence about what the reader can accomplish. Lead with the shortest supported path to a useful result. If the project is a prototype, state what works today.
- Give a minimal example with prerequisites, working directory, ordered steps, and a recognizable success signal where applicable. For a library, show a public call. For a service, show how to check readiness. For a content collection, show how to use one item.
- Add sections only when they answer a real reader question. Separate contributor tasks from usage. Link to deeper material with relative paths. Preserve relevant warnings, attribution, and intentional manual instructions.
- Use specific verbs, short headings, and fenced examples. Cut marketing claims, repeated summaries, generic advice, empty sections, and guessed output.

## Verify

- Walk through the example from the stated starting point. Check each command, flag, import, and configuration key against its source. Resolve local links from the README directory.
- Run a small example only when safe and authorized. Inspect scripts before running them. Avoid installs, external writes, or service changes solely to verify documentation.
- Remove or correct any example that fails. Review the diff for unrelated edits, lost guidance, and claims without evidence. Keep verification notes outside the README.

# Output

Create or update only the target README (default `README.md`). For a draft request, return Markdown without editing files.
Briefly report the target, what was verified by execution or inspection, and any material gaps.
