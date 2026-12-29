---
name: agents-md-writer
description: >-
  Write, compress or review AGENTS.md using verified facts and approved rules.
---

# Workflow

Read the target AGENTS.md and relevant parent and nested instructions. Use the requested location or the narrowest existing file covering the task. Otherwise use the project root with explicit path conditions.

## Separate facts from rules

- **Project facts** save repeated investigation. Verify useful entry points, paths, commands, and prerequisites against project files. Follow aliases to their implementation. Omit placeholders, secrets, and machine-specific details.
- **Rules** define obligations, preferences and prohibitions. Prioritize decisions tests may miss, such as where business logic belongs or which checks apply. Preserve existing instructions. Add obligations only from the user's request or an explicitly selected policy. CI commands alone cannot establish local obligations.
- If a command is unverified, preserve the agreed intent in plain language and report the gap. If a named command conflicts with its intended effect or two rules conflict without a clear resolution, ask one focused question before changing the disputed text. Do not execute a rule just to document it.

## Initialize

Inspect setup docs, tasks and entry points. Give verified facts even without rules, e.g. "`check` validates the schema". Reserve imperatives for agreed rules in a separate section. Skip boilerplate, empty sections and directory inventories. With neither useful facts nor rules, ask what agents need before creating a file.

Fill only material gaps in existing files. Propose policy trade-offs in chat and wait for acceptance.

## Patch

- Change only the requested clause or add it beside related guidance. An explicit removal needs no replacement. Preserve unrelated text, formatting, and pending edits. Do not bootstrap extra sections during a patch.
- Skip an edit only when the effective scope, action, obligation level, and exceptions are equivalent. When narrowing "run tests after every change" to "only for API changes", remove the broader obligation. Check what still applies outside the new scope, including inherited rules.

## Optional procedures

- Only when asked to shorten instructions, follow the [compression checks](references/compression.md). Preserve effective rules and exceptions. Finding redundancy is a read-only review.
- When organizing or checking how instructions route readers to other files, follow the [linked guidance checks](references/linked-guidance.md). Keep critical rules, exceptions and mandatory checks inline. Move details only on explicit request. Review or compression alone never authorizes a split.

## When sources disagree

If work items, product commitments and decision records give conflicting directions, check the project's approval process, decision status and scope. A newer ticket or a filename alone cannot establish precedence. Distinguish agreement on a goal from approval of a change. Apply an approved exception only to the behavior and releases it covers.

When organizing or reviewing instructions for a project with recurring conflicts, offer a short rule in chat. Add it only on request. Adapt it to the team's actual decision process without inventing approvers.

> When sources conflict, cite the disputed requirements and check who approved what and for which scope. Preserve compatible requirements. Explain what remains blocked and whose decision is needed before implementing it.

Check the proposed rule against a valid exception and a similar case with missing approval or a different target release. The valid case should proceed within its approved scope.

## Review

Review requests are read-only. Check for missing prerequisites, stale commands, conflicting scopes, ambiguous exceptions, repetition, broken references, and text that neither changes behavior nor saves investigation. Flag links that hide when a rule applies or require unrelated reading. Report actionable findings with a location, concrete consequence, and minimal correction. Separate optional suggestions and allow zero findings.

If a fix changes instruction delivery or scope, propose checks for the affected task and a nearby working case. State the expected guidance or action for each using only observed or documented distinctions.

Only on explicit request, give an independent reviewer the task, relevant instructions and draft. Ask for counterexamples without edits. Verify feedback and disclose if independent review is unavailable.

# Output

For a draft or unclear write intent, show the proposed Markdown and paths in chat. For edits, use the project's language and style. Change only the target AGENTS.md and any guide explicitly authorized for extraction or updates. Inspect the diff or read back each new file.

Verify each command's setup and working directory for a fresh checkout. In new guidance, state where to run it and link the exact setup section. If absent, give verified prerequisites and activation steps once.

Trace new directives to user instructions or selected policy. Remove unsupported ones or restate verified facts. Check a matching case and nearby exception per changed rule. Report the path, effective changes and gaps. Leave tools and implementation unchanged.
