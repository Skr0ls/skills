---
name: agents-md-writer
description: >-
  Create, patch, organize, compress, or review AGENTS.md using verified facts
  and user-approved rules. Use for "bootstrap AGENTS.md", "link the relevant
  guides from AGENTS.md", "shorten AGENTS.md without losing rules", "narrow
  this rule", or "check our agent instructions for conflicts". Skip standalone
  documentation, one-off directions, session summaries, general code reviews,
  and enforcement through hooks or CI.
---

# Workflow

Read the target AGENTS.md and relevant parent and nested instructions. Honor the requested location. Otherwise use the narrowest existing file covering the intended scope. If none exists, default to the project root and spell out any narrower path condition.

## Separate facts from rules

- **Project facts** save repeated investigation. Verify useful entry points, paths, commands, and prerequisites against project files. Follow aliases to their implementation. Omit placeholders, secrets, and machine-specific details.
- **Rules** change what an agent must, should, or must never do. Prioritize project decisions an agent could reasonably get wrong even with passing tests, such as where business rules belong or which checks apply to a change. Preserve existing instructions and add obligations only from the user's request or a policy they explicitly selected. A command in CI shows what runs there. It cannot establish when a local agent must run it.
- If a command is unverified, preserve the agreed intent in plain language and report the gap. If a named command conflicts with its intended effect or two rules conflict without a clear resolution, ask one focused question before changing the disputed text. Do not execute a rule just to document it.

## Initialize

Inspect the project's setup docs, task definitions, and relevant entry points. Write a short factual guide even if the user supplied no rules. Describe what a command does, for example "`check` validates the schema". Reserve imperatives for agreed rules and place them separately. Omit empty sections, generic advice, and directory inventories. If neither useful facts nor rules are available, ask what future agents need before creating a file.

If a file exists, preserve it and fill only material gaps. Offer useful policy choices in chat when a project-specific trade-off warrants one. Leave proposals out of the file until accepted.

## Patch

- Change only the requested clause or add it beside related guidance. An explicit removal needs no replacement. Preserve unrelated text, formatting, and pending edits. Do not bootstrap extra sections during a patch.
- Skip an edit only when the effective scope, action, obligation level, and exceptions are equivalent. When narrowing "run tests after every change" to "only for API changes", remove the broader obligation. Check what still applies outside the new scope, including inherited rules.

## Compress

Shorten an existing file only on request. Leave unrelated sections alone during a patch. Treat a request to find redundancy as a read-only review.

1. List the effective rules privately. Track the action, scope, trigger and exceptions. Distinguish requirements, preferences, permissions and prohibitions. Keep inherited rules in their original scope.
2. Cut filler and repeated explanations. Merge equivalent rules only. Preserve distinct constraints, useful facts, exact commands, paths, links and examples that define boundaries. Stop when further cuts would hurt clarity. Do not impose a line target.
3. Check both directions before writing. Every original rule must survive and every proposed rule must have a source. Test a matching case and a near miss against both versions. If behavior could differ, retain the original wording. Flag conflicts or a size limit that cannot be met safely.

Leave an already concise file alone. Report the before and after size in the same unit, what was condensed and any unresolved differences. Keep the comparison out of AGENTS.md.

## Organize linked guidance

Keep a short, coherent file together. A request to shorten or review it does not authorize a split. When asked to organize instructions, look for details that only some tasks need.

- Keep critical rules, exceptions and mandatory checks inline. For path-specific rules, name the affected files or directory when scope is unclear. Opening a nested AGENTS.md does not extend its rules to other paths.
- Say when to read a maintained section and why. If a nearby task could be mistaken for a match, spell out the agreed exclusion. For example, `Before changing public CSV columns, read [Compatibility](docs/exports.md#compatibility) to check column order. Skip this guide for copy-only edits.` Keep optional reading optional. Never invent an exemption.
- Use Markdown links relative to the file containing them. Make the instruction understandable without automatic imports. Preserve existing client-specific imports unless asked to change them.
- Move details only when requested. Preserve conditions, commands and working directories. Rebase relative links from the new location. Keep a single source for the procedure. If a guide is missing or contradicts an approved rule, keep the rule inline and report the gap. Create a guide only when requested.
- Verify each changed link and heading. Trace a matching task, a near miss and any overlapping triggers. For nested projects, check the same target from the root and a subdirectory. Distinguish automatic loading, deliberate reading and compliance. Do not promise token savings.

## When sources disagree

If work items, product commitments and decision records give conflicting directions, check the project's approval process, decision status and scope. A newer ticket or a filename alone cannot establish precedence. Distinguish agreement on a goal from approval of a change. Apply an approved exception only to the behavior and releases it covers.

When organizing or reviewing instructions for a project with recurring conflicts, offer a short rule in chat. Add it only on request. Adapt it to the team's actual decision process without inventing approvers.

> When sources conflict, cite the disputed requirements and check who approved what and for which scope. Preserve compatible requirements. Explain what remains blocked and whose decision is needed before implementing it.

Check the proposed rule against a valid exception and a similar case with missing approval or a different target release. The valid case should proceed within its approved scope.

## Review

Review requests are read-only. Check for missing prerequisites, stale commands, conflicting scopes, ambiguous exceptions, repetition, broken references, and text that neither changes behavior nor saves investigation. Flag links that hide when a rule applies or require unrelated reading. Report actionable findings with a location, concrete consequence, and minimal correction. Separate optional suggestions and allow zero findings.

When a correction could change which instructions reach an agent or when they apply, propose a brief check for the affected task and a nearby task that already works. State what the agent should receive or do in each case after the fix. Use only documented or observed distinctions.

Only when the user requests independent critique, give a separate reviewer the request, relevant instructions, and candidate text. Ask for counterexamples without edits. Evaluate feedback against the evidence and disclose if independent review is unavailable.

# Output

For a draft or unclear write intent, show the proposed Markdown and paths in chat. For edits, use the project's language and style. Change only the target AGENTS.md and any guide explicitly authorized for extraction or updates. Inspect the diff or read back each new file.

For each command, check whether a fresh checkout explains where to run it and how to prepare its environment. In new guidance, include the working directory and prefer a link to the exact setup section. If none exists, give verified prerequisites and activation steps once.

Before finishing, trace each new directive to the user's words or selected policy. Remove unsupported directives or recast them as descriptive facts. Walk through an applicable case and a nearby exception for each changed rule. Report the path, effective changes, and unresolved gaps. Leave tooling and implementation unchanged.
