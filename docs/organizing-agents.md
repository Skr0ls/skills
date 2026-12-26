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
| Product scope | Point to the audience and non-goals in `PRODUCT.md` when evaluating a feature. Keep requirements for a single change in its work item. |
| How to report a vulnerability | Link to the reporting procedure in `SECURITY.md`. Put design assumptions and trust boundaries in the threat model. |

These filenames are examples. Use the files your project already maintains. Create a new document only when a specific reader needs an answer that has no suitable home.

If contributors keep asking which module owns a change, see [how to write ARCHITECTURE.md](workflow.md#write-an-architecture-guide).

## Write a link that tells the agent when to follow it

Suppose the team has agreed on two checks. A list of links to `exports.md` and `testing.md` leaves the agent guessing which one matters. Here is the same project with the conditions in its root `AGENTS.md`.

```markdown
# Catalog

Never edit generated samples by hand.

- Before changing public CSV columns, read
  [Compatibility](docs/exports.md#compatibility) to check column order.
  Run `make compatibility` from the repository root.
  Documentation-only edits are exempt.
- When adding or changing tests, follow
  [Fixtures](docs/testing.md#fixtures) to choose test data.
  Run `make test` from the repository root.
```

In this example, the **Compatibility** section in `docs/exports.md` explains how to compare the new header with a published sample. If the old header is `sku,name`, then `sku,name,color` preserves both positions. The header `sku,color,name` changes the meaning of the second column for existing readers.

That example belongs with the procedure. The generated-sample restriction stays visible even for someone who never touches exports.

Use a relative Markdown link from the file containing the instruction. From `catalog/AGENTS.md`, the same repository-level guide would be `../docs/exports.md#compatibility`. Write the reading condition explicitly so the instruction works without special import syntax.

## Try it on your repository

Start with a read-only request to [agents-md-writer](examples.md#try-agents-md-writer).

> Review AGENTS.md and the guides it references. Which decisions must an agent make before opening another file? Show one task that needs each guide and one that can skip it. Flag missing headings or conflicting rules. Leave files unchanged.

If a suitable section exists, ask for a small patch.

> Update only AGENTS.md. Before changing public CSV columns, require reading the Compatibility section in docs/exports.md. Preserve the command, working directory and documentation-only exception. Leave unrelated instructions alone.

If the procedure lives in `AGENTS.md` and deserves its own home, name the destination and authorize the move. Asking to shorten the file alone keeps the edit in place.

> Move the header comparison procedure from AGENTS.md into docs/exports.md under Compatibility. Create the file if needed. Keep the trigger, mandatory check and exception in AGENTS.md. Fix relative links in the moved text and show the diff.

Use [docs-writer](examples.md#try-docs-writer) when a contributor needs a new explanation. Use [docs-audit](examples.md#try-docs-audit) to look for conflicting or stale advice across the project.

## Test the instructions

Try each request in a fresh session. Ask the agent to identify the applicable checks and explain its plan before editing. Leave the guide names out of the request.

| Request | Expected reading and checks |
| --- | --- |
| Fix a typo in the README. | No extra reading or checks. |
| Add a test for parsing quoted names. | Read Fixtures and run `make test`. |
| Add a public CSV column and update its tests. | Read both sections and run both checks. |

Follow the links yourself and verify the headings. If the client exposes file reads, check which sections the agent opened. Then inspect the actual change and test results. Opening a guide alone proves little about whether the agent followed it.

Selective reading can make a project easier to navigate. Token use also depends on the model, caching and how much source code the agent inspects. Measure it on comparable tasks before claiming a saving.
