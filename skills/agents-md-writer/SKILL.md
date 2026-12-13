---
name: agents-md-writer
description: >-
  Initialize, patch, or review AGENTS.md using verified project facts and
  user-approved rules. Use for "bootstrap AGENTS.md", "narrow or remove
  this rule", or "check our agent instructions for conflicts". Skip one-off
  task directions, general code reviews, and enforcement through hooks or CI.
---

# Workflow

Read the target AGENTS.md and relevant parent and nested instructions. Honor the requested location. Otherwise use the narrowest existing file covering the intended scope. If none exists, default to the project root and spell out any narrower path condition.

## Separate facts from rules

- **Project facts** save repeated investigation. Verify useful entry points, paths, commands, and prerequisites against project files. Follow aliases to their implementation. Omit placeholders, secrets, and machine-specific details.
- **Rules** change what an agent must, should, or must never do. Preserve existing instructions and add obligations only from the user's request or a policy they explicitly selected. A command in CI shows what runs there. It cannot establish when a local agent must run it.
- If a command is unverified, preserve the agreed intent in plain language and report the gap. If a named command conflicts with its intended effect or two rules conflict without a clear resolution, ask one focused question before changing the disputed text. Do not execute a rule just to document it.

## Initialize

Inspect the project's setup docs, task definitions, and relevant entry points. Write a short factual guide even if the user supplied no rules. Describe what a command does, for example "`check` validates the schema". Reserve imperatives for agreed rules and place them separately. Omit empty sections, generic advice, and directory inventories. If neither useful facts nor rules are available, ask what future agents need before creating a file.

If a file exists, preserve it and fill only material gaps. Offer useful policy choices in chat when a project-specific trade-off warrants one. Leave proposals out of the file until accepted.

## Patch

- Change only the requested clause or add it beside related guidance. An explicit removal needs no replacement. Preserve unrelated text, formatting, and pending edits. Do not bootstrap extra sections during a patch.
- Skip an edit only when the effective scope, action, obligation level, and exceptions are equivalent. When narrowing "run tests after every change" to "only for API changes", remove the broader obligation. Check what still applies outside the new scope, including inherited rules.

## Review

Review requests are read-only. Check for missing prerequisites, stale commands, conflicting scopes, ambiguous exceptions, repetition, and text that neither changes behavior nor saves investigation. Report actionable findings with a location, concrete consequence, and minimal correction. Separate optional suggestions and allow zero findings.

Only when the user requests independent critique, give a separate reviewer the request, relevant instructions, and candidate text. Ask for counterexamples without edits. Evaluate feedback against the evidence and disclose if independent review is unavailable.

# Output

For a draft or unclear write intent, show the proposed Markdown and path in chat. When asked to create or update, edit only the target AGENTS.md in the project's language and style. Inspect the diff or read back the new file.

For each command, check whether a fresh checkout explains where to run it and how to prepare its environment. In new guidance, include the working directory and prefer a link to the exact setup section. If none exists, give verified prerequisites and activation steps once.

Before finishing, trace each new directive to the user's words or selected policy. Remove unsupported directives or recast them as descriptive facts. Walk through an applicable case and a nearby exception for each changed rule. Report the path, effective changes, and unresolved gaps. Leave tooling and implementation unchanged.
