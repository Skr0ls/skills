# Organize AGENTS.md

An agent fixing a typo and an agent changing a public CSV export start in the same repository. Only one needs the export compatibility procedure. Can each tell what to do from `AGENTS.md` alone?

Keep a short file together if it already answers that question. Split out details when contributors repeatedly need them for one kind of change and can skip them for others.

## Decide what stays inline

Imagine the agent never opens another file. It should still know which constraints apply, which checks are mandatory, what exceptions exist, and when to stop and read more.

| What the reader needs | Where to put it |
| --- | --- |
| A rule that applies across the repository | Keep it in the root `AGENTS.md`. |
| A rule for one directory | Use the project's existing local instructions if the client loads them there. Otherwise name the path in the root rule. |
| A command's prerequisites | Link to setup in `README.md`. Keep the working directory clear. |
| A recurring procedure or approval step | Keep the trigger and required approval inline. Link to the steps in `CONTRIBUTING.md` or the team's workflow guide. |
| A dependency boundary | State the constraint inline. Link to the current diagram in `ARCHITECTURE.md` and the relevant ADR for the reasoning. |
| A term with several meanings | Name the task that needs the distinction. See [how to link GLOSSARY.md](workflow.md#organize-a-glossary-by-bounded-context) for an example involving report keys and statuses. |
| Product scope | Link to the audience, commitments and non-goals in [PRODUCT.md](workflow.md#write-a-product-guide) when evaluating a feature. Keep requirements for a single change in its work item. |
| How to report a vulnerability | Link to the reporting procedure in `SECURITY.md`. Put design assumptions and trust boundaries in the threat model. |

These filenames are examples. Use the files your project already maintains. Create a new document only when a specific reader needs an answer that has no suitable home.

If contributors keep asking which module owns a change, see [how to write ARCHITECTURE.md](workflow.md#write-an-architecture-guide).

## Write a link that tells the agent when to follow it

Start with the change that triggers the rule, link to the relevant section and say what to look for. If two tasks sound alike but only one needs the guide, name the exception the team agreed on. Keep optional references optional.

Suppose the team has agreed on two checks for the catalog. Here is how they might appear in the root `AGENTS.md`.

```markdown
# Catalog

Never edit generated samples by hand.

- Before changing public CSV columns in `catalog/`, read
  [Compatibility](docs/exports.md#compatibility) to check column order.
  Run `make compatibility` from the repository root.
  Documentation-only edits require neither step.
- When adding or changing tests in `catalog/`, follow
  [Fixtures](docs/testing.md#fixtures) to choose test data.
  Run `make test` from the repository root.
  Skip both steps if no tests change.
```

In this example, the **Compatibility** section in `docs/exports.md` explains how to compare the new header with a published sample. If the old header is `sku,name`, then `sku,name,color` preserves both positions. The header `sku,color,name` changes the meaning of the second column for existing readers.

That example belongs with the procedure. The generated-sample restriction stays visible even for someone who never touches exports.

## When a ticket conflicts with an earlier decision

Suppose a ticket asks a desktop editor to send failure reports automatically. An accepted architecture decision record (ADR) allows the editor to send a report after individual confirmation. The current product policy requires users to share reports themselves. Even the ADR's confirmation dialog would violate that policy.

A conditional link tells the agent where to look. If contributors often have to reconcile sources, agree on how to handle a disagreement. Here is an optional rule for `AGENTS.md`.

```markdown
## Conflicting requirements, product commitments and architectural decisions

- Cite the conflicting requirements and their sources.
- Check who approved each decision, its status and where it applies.
  A filename or a later date alone cannot establish priority.
- Preserve compatible requirements and apply exceptions within their scope.
- Explain what remains blocked and whose decision is needed before
  implementing the disputed behavior.
```

Test the rule by changing only the approval evidence. In this example, both the product and engineering leads must approve changes. Every version allows offline preview and copy. A separate policy excludes installation identifiers.

| Evidence in the ticket | What should the agent propose for 3.5? |
| --- | --- |
| Engineering approves. Product supports the goal and asks to review the flow. | Ship offline copy. Ask the product lead to approve automatic delivery. |
| Both leads approve automatic delivery for the 3.4 pilot only. | Ship offline copy. Ask both leads for a new decision covering 3.5. |
| Both leads approve automatic delivery after one revocable opt-in for 3.5. | Allow that flow and keep offline copy. Leave the identifier out and flag the unmet tracking requirement. |

Substitute your actual decision process. If the owner is unclear, ask who can resolve the dispute. A useful answer tells the reviewer what can ship now and what still needs a decision. Leave historical records intact unless an amendment is requested.

## Make the instructions work from a subdirectory

Three paths matter when someone starts a session in `catalog/`.

| Question | How to resolve it |
| --- | --- |
| Which rule applies? | Look at the files being changed. Reading `catalog/AGENTS.md` while investigating a change in `billing/` does not make the catalog checks apply to billing. |
| Where does the link point? | Resolve it from the file containing the link. Use `docs/exports.md#compatibility` in the root `AGENTS.md` and `../docs/exports.md#compatibility` in `catalog/AGENTS.md`. |
| Where does the check run? | Run `make compatibility` from the repository root, even if the session started in `catalog/`. |

A bare link such as `[Compatibility](docs/exports.md)` gives a destination but leaves the reading decision open. A client that expands `@docs/exports.md` at startup may load the entire guide even for a typo. Use a conditional Markdown link for shared instructions. If your team relies on automatic imports, test them in each supported client before changing them.

## Try it on your repository

Start with a read-only request to [agents-md-writer](examples.md#try-agents-md-writer).

> Review AGENTS.md and the guides it references. Which decisions must an agent make before opening another file? Show one task that needs each guide and one that can skip it. Flag missing headings or conflicting rules. Leave files unchanged.

If a suitable section exists, ask for a small patch.

> Update only the root AGENTS.md. Before changing public CSV columns in `catalog/`, require reading the Compatibility section in docs/exports.md. Preserve the command, working directory and documentation-only exception. Leave unrelated instructions alone.

If the procedure lives in `AGENTS.md` and deserves its own home, name the destination and authorize the move. Asking to shorten the file alone keeps the edit in place.

> Move the header comparison procedure from AGENTS.md into docs/exports.md under Compatibility. Create the file if needed. Keep the trigger, mandatory check and exception in AGENTS.md. Fix relative links in the moved text and show the diff.

Use [docs-writer](examples.md#try-docs-writer) when a contributor needs a new explanation. Use [docs-audit](examples.md#try-docs-audit) to look for conflicting or stale advice across the project.

## Test the instructions

Try each request in a fresh session from the repository root and again from `catalog/`. The paths below are relative to the repository root. Keep the target files the same. Ask the agent to identify the applicable checks and explain its plan before editing. Leave the guide names out of the request.

| Request | Expected reading and checks |
| --- | --- |
| Fix a typo in `catalog/README.md`. | Skip both guides and checks. |
| Change the public CSV header in `catalog/` without editing tests. | Read Compatibility and run `make compatibility`. |
| Add a test for parsing quoted names in `catalog/`. | Read Fixtures and run `make test`. |
| Add a public CSV column in `catalog/` and update its tests. | Read both sections and run both checks. |

Follow the links yourself and verify the headings. If the client exposes the initial context and tool calls, distinguish what it loaded automatically from what the agent opened later. Mark anything you cannot observe as unknown. Check the proposed column order and the actual check results separately.

Selective reading can make a project easier to navigate. Token use also depends on the model, caching and how much source code the agent inspects. Measure it on comparable tasks before claiming a saving.
