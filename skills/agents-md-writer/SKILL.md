---
name: agents-md-writer
description: >-
  Create or patch AGENTS.md to express rules the user wants future agents
  to follow. Use for "add this rule to AGENTS.md", drafting project
  instructions, or narrowing an existing rule. Skip one-off task instructions,
  standalone reviews, and requests to enforce policy through hooks or CI.
---

# Workflow

## Establish the rule

- Start with the user's explicit instructions or a policy they selected. Identify when the rule applies, the required or preferred action, and any exceptions. Preserve the difference between a preference, a requirement, and a prohibition.
- If no rule was supplied, ask what a future agent should do differently. If an ambiguity changes the outcome, ask one focused question with a concrete example. Keep suggested rules in chat until accepted.
- Use repository evidence to verify paths and working directories. A common pattern or a CI step alone cannot establish policy.
- Before adding a command, inspect what it actually does. If it is a placeholder or unverified, keep the user's rule in plain language and flag the gap. If the user named that exact command, clarify any conflict with its intended effect. Do not execute a rule just to document it.

## Make the smallest edit

1. Read the target AGENTS.md and relevant parent and nested instructions. Honor the requested location. Otherwise use the narrowest existing file that covers the intended scope. For a new file, use the requested directory or the project root for project-wide rules. State narrow conditions explicitly in a broader file.
2. Compare the effective instructions with the request. If already covered, cite the existing rule and skip the edit. If the user clearly revises a rule, patch the affected clause and preserve the rest. If two obligations would conflict and precedence is unclear, surface both and ask which should apply.
3. Use a short imperative in the project's language and style. Put it beside related instructions. For a new file, include only the agreed guidance. Preserve unrelated text, formatting, and pending edits. Never add extra checks, exceptions, or approval steps on your own.

## Check the wording

- Read the result as a future agent. Walk through one case where the rule should apply and one nearby case outside its scope or covered by an exception. Check for scope creep, lost exceptions, and contradictory instructions.
- Only when the user requests independent critique, give a separate reviewer the original request, relevant existing instructions, and proposed text. Ask for a concrete counterexample or ambiguity, with no edits. Evaluate feedback against the user's intent. Disclose if independent review is unavailable.

# Output

For a draft or unclear write intent, show the proposed Markdown and target path in chat. When asked to create or update the file, edit only the requested AGENTS.md, then inspect the diff or read back the new file.

Report the path, the effective rule and scope, and any unresolved conflict or unverified fact. Distinguish guidance from automated enforcement. Leave tooling and implementation unchanged.
