---
name: domain-glossary
description: >-
  Clarify project-specific business terms and draft or update a domain
  glossary. Use for "do customer and account mean the same thing here?",
  "align our ubiquitous language", or "add the agreed billing terms to our
  glossary". Skip general definitions, writing a how-to guide, specifying
  business behavior, and renaming identifiers in code.
---

# Workflow

## Find the distinction

1. Start with the requested terms and the conversations or tasks where their meaning matters. For a broad request, focus on terms people could confuse. Skip inventories of classes, fields, and everyday words.
2. Read the relevant glossary, decisions, tickets, and examples. Compare them with actual usage in interfaces, tests, and code. Keep the original wording and a short source reference. Treat identifiers and frequency as evidence of usage only.
3. Group meanings by the business activity or team using them. Keep different meanings of the same word separate. Avoid inventing organizational boundaries from directory names.

## Test the meaning

- Try substituting one term for another in a real example. Would the actor, identity, ownership, or outcome change? One customer paying for several subscriptions rules out treating those terms as synonyms.
- Distinguish an agreed term from an observed alias or a proposed definition. A shared ID, translation, or similar spelling alone cannot establish equivalence. If an approved definition conflicts with code, show the mismatch and preserve the agreement.
- When sources within one context disagree, show the competing meanings and a concrete case where the difference matters. Ask one focused question for the person who owns that decision. Keep unanswered meanings open. Apply corrections only to the affected entries.

## Keep the glossary useful

Answer in chat by default. Write only when asked to create or update a glossary. Use the existing glossary and its conventions or the requested destination. If the destination is unclear, offer the draft in chat.

Save only meanings confirmed by the user or an applicable agreement. Keep proposals and disputes in chat unless explicitly asked for a labeled draft. Preserve unrelated entries and existing edits. Leave code, contracts, tickets, and other documentation untouched. If existing entries already settle the question, cite them and stop without rewriting.

# Output

For a single question, answer it directly. For several terms, group concise definitions by context. Include a distinguishing example and source where useful. Mark unresolved points separately. If evidence is missing, ask for a real usage example instead of inventing a definition.

Check each meaning against its sources and the closest counterexample. After a write, review the diff and report the changed entries and any open question.
