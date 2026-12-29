# How to combine skills

Start with the next decision you need to make. Replace the sample details with your own, send one prompt at a time, and review the result before continuing.

| What do you know so far? | Start here |
| --- | --- |
| We have a faster prototype. Would it help users? | [Evaluate a change against project goals](#evaluate-a-change-against-project-goals) |
| Someone has proposed a feature. I need to decide whether to build it. | [Test an idea](#test-an-idea) |
| I have a design with unresolved risks and want to choose a way forward. | [Agree on a design](#agree-on-a-design) |
| I know what should happen and can show a failure. | [Fix a small bug](#fix-a-small-bug) |
| The outcome needs agreement or several changes. | [Deliver a feature across PRs](#deliver-a-feature-across-prs) |
| Different features keep raising the same question about product scope. | [Write PRODUCT.md](#write-a-product-guide) |
| Contributors need to know where a change belongs and how a request crosses modules. | [Write ARCHITECTURE.md](#write-an-architecture-guide) |
| The same word means different things across teams. | [Organize GLOSSARY.md](#organize-a-glossary-by-bounded-context) |
| I need to understand what callers rely on before changing code. | [Refactor unfamiliar code](#refactor-unfamiliar-code) |
| My local changes pass the tests. I want a second opinion before opening a PR. | [Prepare a PR](#prepare-a-pr) |
| I need to decide whether to merge a PR and whether to close the task. | [Check the combined result](#check-the-combined-result) |
| A reviewer has proposed a fix. I need to decide whether to apply it. | [Triage review feedback](#triage-review-feedback) |

## When to use Workflow Commands

If you want several steps in one conversation, [run a workflow command](../README.md#run-a-workflow-command). The agent carries evidence between steps. You still decide what to change. Use an individual skill when you already have the inputs for that step.

| Your next decision | Command | What carries forward |
| --- | --- | --- |
| Which design should we build? | [ps-design](examples.md#try-ps-design) | Your constraints narrow the options. Independent decisions share one proposal. |
| Can we prove the bug is fixed? | [ps-debug](examples.md#try-ps-debug) | The failing input becomes a regression check. Ask for a fix to replay it after editing. |
| What must survive this refactor? | [ps-refactor](examples.md#try-ps-refactor) | Each affected caller gets a check before the first move. |
| Can we merge this PR and close the task? | [ps-review](examples.md#try-ps-review) | The diff and delivery target support two separate verdicts. |
| Which review comments should we act on? | [ps-feedback](examples.md#try-ps-feedback) | Approved findings become checks on the corrected code. |
| How should we commit this work? | [ps-ship](examples.md#try-ps-ship) | Review blockers stop the split. A safe change gets a commit plan. |

For example, after `ps-review` finds a bug, give the finding to `ps-debug` and ask for a fix with tests. When you run `ps-ship`, the agent must recheck the edited code. If nothing changed since the review, it can reuse the findings. Give a separate instruction to create commits.

## Evaluate a change against project goals

Suppose a report builder returns the first page twice as fast. The people closing the books need the whole report. Start at the first unanswered question.

1. **What counts as success?** Ask [project-goals](examples.md#try-project-goals) to define the outcome with you. Agree on when the clock stops and what would rule out a rollout.
2. **Which trade-offs have we accepted?** Give [design-principles](examples.md#try-design-principles) the decisions on downloads and previews. Check whether permission to show a sample applies to the new view.
3. **Does this change help?** Give [empirical-research](examples.md#try-empirical-research) the agreed criteria and comparable runs. Check time to a complete download and missing rows for the same jobs.

If the team already knows its goals and constraints, send them directly with the measurements. All three steps can stay in chat.

## Test an idea

Suppose support asks for a bulk role editor. Give [idea-validation](examples.md#try-idea-validation) a few recent requests and the current procedure.

```text
Use idea-validation to check whether admins need bulk role changes.
Compare a new editor with the existing CLI and a saved command.
What evidence would make us drop the editor? Leave the project unchanged.
```

If most tickets concern finding the right role, investigate search first. If repeated changes really are the bottleneck, decide what happens when one update fails.

```text
Use grill-me on this proposal. Apply each role change independently
and let admins retry failed rows. Start with a timeout after some
updates succeeded. Ask one question at a time.
```

Choose [grill-me](examples.md#try-grill-me) to find where a proposed design breaks. Expect a concrete counterexample and the minimum condition for a fix. The agent asks a question only when the answer could change the conclusion or the next decision. If you correct an assumption, it checks whether the objection still holds. Use [plan-proposal](examples.md#try-plan-proposal) to compare viable alternatives.

## Agree on a design

Start with [plan-proposal](examples.md#try-plan-proposal) to compare options. The [ps-design command](../README.md#run-a-workflow-command) is a shortcut for a design discussion that ends with an acceptance check. Say which decisions you want to approve yourself.

- If the requirements conflict, the agent can use `grill-me` or show a counterexample itself. When the whole design depends on a trade-off, expect one numbered choice showing what each option gives up. A missing fact calls for a plain question.
- After each reply, the agent checks which decisions still matter. You can settle independent choices together while one branch waits for clarification.
- For each significant failure, look for how the options handle it and a concrete way to check the outcome.

For example, suppose an offline display may have to go blank. Whether it may keep showing the current image determines whether you need to choose a cache. You can still decide how a separate controller reports faults in the same round.

Approval ends at the design. Ask separately for a delivery order or implementation.

## Fix a small bug

Suppose the role picker crashes when a search has no matches. The expected behavior is an empty list. If the cause is unclear, start with [root-cause-analysis](examples.md#try-root-cause-analysis).

```text
Use root-cause-analysis on the role picker crash. Compare a search with
no matches to one with a single match. Find where the empty result
first causes a failure. Leave the code unchanged.
```

If you already know the cause, go straight to the fix.

```text
Fix the empty result crash. Add a regression test and show that a single
match still appears. Keep the change local to the picker.
```

Review the diff and both outcomes. If the fix also changes which roles a user may see, pause and settle the permission rule. Otherwise one PR is enough.

**TDD is optional.** For any implementation step, request [tdd](examples.md#try-tdd) if you want to work test-first, or follow the project's TDD rule. To review a business rule before implementation, add “Show me the failing test and wait for my approval before changing production code.”

## Deliver a feature across PRs

Suppose AUTH-42 lets administrators change roles through the web console and CLI. Every successful change must have an audit record. Keep the acceptance criteria in the original ticket, spec, or conversation.

### Agree on behavior

The ticket says what happens on success. Ask for [concrete examples](examples.md#try-behavior-specification) of what happens on failure.

```text
Use behavior-specification on AUTH-42. Show what the administrator sees
and what gets stored if the audit write fails. Flag any open questions.
```

**Ask the owner.** Should the request fail immediately or stay pending for a retry? Suppose the owner chooses immediate failure. If you can edit the acceptance criteria, add the agreed rule there. Otherwise, [draft a comment](examples.md#try-work-item-writer) for the team.

Pick the next step that fits your team. These examples work with a single skill, a plugin, or a task in your existing planning process.

| What do you already have? | What could you ask? |
| --- | --- |
| A rule, with several ways to implement it | Use [plan-proposal](examples.md#try-plan-proposal) to compare ways to keep the role change and its audit record consistent. |
| A proposed design you want to challenge | Use [grill-me](examples.md#try-grill-me) on our plan to send the audit event after saving the role. What happens if the process stops between those steps? |
| An approved design and a small, agreed task | Implement the API change in AUTH-42 with its regression test. Leave the CLI untouched. |

If the work already fits one PR, you can skip the breakdown below. Share the agreed design [where the team can access it](examples.md#carry-one-decision-through-delivery) if someone else needs it.

### Decide what can ship separately

```text
Use task-decomposition for AUTH-42. Show what a reviewer can verify
in each PR and what would happen if we stopped after merging it.
```

Start with one PR. In this [example split](examples.md#try-task-decomposition), the API can ship before either client. Shipping audit logging later would leave a window for unrecorded changes, so it belongs with the API.

```mermaid
flowchart TD
    accTitle: Delivery order for the role change API and its clients
    A{"Can the API ship safely alone?"}
    A -->|No| D["Keep one PR with both clients"]
    A -->|Yes| B["Review API, permissions, audit and tests"]
    B --> E["Web console and tests"]
    B --> F["CLI and tests"]
    D --> G["Verify both clients against the integrated API"]
    E --> G
    F --> G
```

**Review the order separately from the design.** If the API can ship first, ask for that change explicitly.

```text
Implement the API change only. Test a successful update, a denied
request, and a failed audit write. Both failures must return an error
and leave the role unchanged. Show the resulting role and audit records
in each case. Stop for review.
```

**When delegating**, give the implementer the agreed behavior and stopping point above. Name any required skill in the assignment. For example, add “Use [tdd](examples.md#try-tdd)” if the team chose test-first development. A skill available to the lead may never be selected by the implementer.

```text
Preserve existing guarantees and test what must stay unchanged.
Explain any deviation from the proposed approach. If a guarantee
blocks part of the task, finish independent work and ask the owner
one concrete question with a recommendation.
```

For example, if the proposed audit queue can reject a write after the role has changed, the implementer can choose an existing atomic write path. If no supported path can keep that guarantee, bring the decision back to the owner before changing what success means.

If the edits are already mixed together, [commit-split](examples.md#try-commit-split) can suggest how to group them. Use [code-review](examples.md#try-code-review) on the diff. If feedback conflicts with the agreed rule, use [review-triage](examples.md#try-review-triage) to check the claim before applying it.

Once the API passes review, the clients can proceed in parallel if they share no pending edits or fixtures. On rejection, check that the console still shows the old role and the CLI returns a failure status.

### Check the combined result

When you need both a PR review and a decision about the whole task, use [ps-review](examples.md#try-ps-review). Give it the diff range and the revision that represents delivery. These can cover different amounts of work.

```text
Use ps-review on the CLI changes in main...HEAD. Check AUTH-42 on HEAD,
including the API and console changes already merged into main.
Can we merge the CLI change? Can we close AUTH-42?
```

The report separates defects introduced by the CLI change from unmet requirements elsewhere. If a later PR broke a previously working case, expect evidence from both revisions. You decide whether to merge or close the task.

For a delivery check alone, use [implementation-verification](examples.md#try-implementation-verification).

```text
Use implementation-verification on AUTH-42 against the merged revision.
Trace a role change from each client to its audit record. Check a denied
request and a failed audit write. Identify any missing evidence.
```

An API test can pass while the CLI still uses an older endpoint. Give the verifier the current requirements and the integrated revision. If you switch sessions, use [context-handoff](examples.md#try-context-handoff) to carry the remaining checks forward.

If operators now need different instructions, [update the affected guide](examples.md#try-docs-writer). Record a lasting architectural decision in an [ADR](examples.md#try-adr-writer) when the rationale will matter later. A routine change may need neither.

## Write a product guide

Can the editor require an account to move preferences between computers? Can it send a failure report directly to support? If the same commitments shape multiple features, give contributors one place to check them. Reuse an existing product brief when it already serves that purpose.

**1. Confirm the commitments with a person.** Ask who the product serves, what those people must be able to do, which trade-offs the team accepts and who can approve exceptions. A login screen shows how one feature works today. It cannot tell you whether all features may require sign-in.

**2. Draft the smallest useful guide.** Give [docs-writer](examples.md#try-docs-writer) the approved sources or the decisions you just confirmed.

```text
Draft PRODUCT.md in chat for contributors choosing how the desktop
editor moves data. Use the approved decisions above. State the audience,
constraints, non-goals and who can change them. Link to the supporting
decisions. Flag any open questions separately. Leave files unchanged.
```

Here is an example of the durable part of that draft.

```markdown
# Desktop editor

Illustrators move work between their own machines, often without internet.

## Product commitments

- Core editing and moving preferences must work without an account or
  internet connection. Local transfer is acceptable.
- Customers must be able to preview and copy a diagnostic report offline.
  They share it themselves. The editor must not transmit it directly.
- A report may include only app build, OS family, failure code and renderer
  mode. Tracking installations across reports is outside our scope.

Changes require approval from both the product and engineering leads.
```

**3. Review the boundary before saving.** Check the draft against the sources. Keep acceptance criteria and temporary release exceptions in the work item. Link to the ADR for the reasoning behind an implementation choice. Once the commitments are confirmed, ask the agent to save just the approved text in the maintained guide.

**4. Make it discoverable.** If the team wants a reading rule, use [agents-md-writer](examples.md#try-agents-md-writer) to add a conditional link. Keep mandatory restrictions visible in the applicable instructions.

```text
Update only the root AGENTS.md. Before choosing a design for a new
user-facing capability, data transfer or service dependency, require
reading Product commitments in PRODUCT.md. Verify the heading and link.
Preserve existing rules and exceptions.
```

A fresh reader should be able to explain why an account-only transfer would fail at an offline event. A change to the sort order of internal test fixtures should need no product context. If a ticket appears to grant an exception, try the approval cases in [Organize AGENTS.md](organizing-agents.md).

## Write an architecture guide

Use [architecture-discovery](examples.md#try-architecture-discovery) → [docs-writer](examples.md#try-docs-writer) when the same questions about ownership or dependencies keep coming up. For a one-off walkthrough, stop after discovery. If a guide already answers the question, update just the part that changed.

Suppose a contributor needs to change how visitor badges print. The original decision record describes inline printing. The tests still run inline, but the application can also dispatch work through a broker.

**1. Trace the current behavior in chat.** Start with a request a contributor can follow through the system.

```text
Use architecture-discovery to follow one badge request from submission
to the stored print file. Identify who owns each state change, which
dependencies are allowed, and what happens if dispatch fails. Cite the
wiring, tests and relevant ADR. What can't we tell from this checkout?
Leave files unchanged.
```

**2. Review the evidence.** Look at the code that selects the delivery mode. Can you tell which path the tests exercise? Does a successful response guarantee the file exists? Resolve any disagreement about the rules before turning them into contributor instructions.

**3. Write the guide in the same conversation.** If you switch sessions, pass along the source references and open questions with the findings.

```text
Use docs-writer to create ARCHITECTURE.md at the repository root for
a developer changing badge printing. Use the verified findings above.
Map responsibilities to source files, state the dependency rules and
show the default request path in an editable Mermaid diagram. Explain
what a dispatch failure leaves behind. Distinguish the default from
the mode the tests exercise and the original design in the linked ADR.
For unknowns that affect the change, tell readers where to check.
Leave the ADR and implementation unchanged.
```

An excerpt from the example guide might look like this.

| What needs to change? | Start here |
| --- | --- |
| Accepted names and badge styles | `folio/core/rules.py` validates the request. |
| Printable bytes and output key | `folio/worker.py` renders and stores the badge. |
| Selection of the delivery adapter | `folio/bootstrap.py` wires the application. Core cannot import a concrete adapter. |

The arrows show runtime events in the default configuration. The two branches after publication can progress independently.

```mermaid
flowchart TD
    accTitle: Badge submission returns a ticket while a worker handles printing
    Desk["Desk accepts a valid request"] --> Pending["Core records a pending ticket"]
    Pending --> Publish["Publish ticket ID to broker"]
    Publish -->|Publish returns| Accepted["Desk returns 202 and ticket"]
    Publish -->|Broker delivers event| Worker["Worker stores the print file"]
    Worker --> Ready["Ledger records the file key and marks the ticket ready"]
```

> A `202` confirms submission. Check the ledger for `ready` and a file key before downloading. If publishing fails with a connection error, the desk returns `503` and the ticket can remain pending. The repository defaults to broker delivery, while the tests use inline delivery. Check the host's call to `wire` for the deployed mode and the broker configuration for retry behavior.

**4. Check the result.** Follow the diagram against the actual calls and open the source and ADR links. Give a fresh reader only the guide. Ask where to change the maximum name length and where to change the printed text encoding. If they cannot distinguish validation from rendering, clarify those two responsibilities.

## Organize a glossary by bounded context

Can a disabled account still have an active service agreement? The answer depends on what each team calls an *Account*. A **bounded context** is the part of the business where a particular meaning applies.

Keep a term used by one interface in its contract. When people repeatedly need to translate between contexts, use [domain-glossary](examples.md#try-domain-glossary) to record the distinctions and [agents-md-writer](examples.md#try-agents-md-writer) to tell agents when to look them up.

**1. Compare meanings before editing.** Start with a decision someone could get wrong.

```text
Use domain-glossary to compare Account and Active in access, customer
service and accounting. Can I join the three reports on account number?
Check agreements, examples and the export code. Cite the sources and
show a case where substituting one meaning for another changes the
answer. Flag disagreements in chat. Leave files unchanged.
```

If service staff use *Owner* for both the internal representative and the customer who signed the agreement, ask which one the report should show. Leave that entry open. If a filter contradicts an approved definition, report the discrepancy separately.

**2. Save the agreed meanings.** Review the evidence, then name the destination.

```text
Use domain-glossary to create or update GLOSSARY.md at the repository
root. Under "Matching accounts", group the agreed meanings by business
activity. Include each record's key, a source for each definition and
an example tracing one sign-in to its posting destinations. Keep
proposals and open questions in chat. Preserve unrelated entries and
edit only GLOSSARY.md.
```

For example, a **Matching accounts** section could summarize three agreements. Replace the source names with links to your project's decisions or contracts.

| Context | Account and its key | Active means | Source |
| --- | --- | --- | --- |
| Access | A sign-in identity (`subject_id`), also called a Principal | Sign-in is enabled | Access policy |
| Customer service | A relationship under one agreement (`service_id`) | The agreement is in force | Service terms |
| Accounting | A posting destination (`book`, `number`) | The destination accepts new entries | Posting rules |

An assignment connects an identity to a service agreement. Allocations connect that agreement to posting destinations. The same number can occur in two books.

```mermaid
flowchart TD
    accTitle: Disabled sign-in 42 is assigned to active service 75, which allocates to two distinct accounts numbered 42
    A["Sign-in 42 · disabled"] -->|Assignment| B["Service 75 · in force"]
    B -->|Allocation| C["Lake / 42 · open"]
    B -->|Allocation| D["Pine / 42 · frozen"]
```

**3. Link the decision to the glossary.** With both files at the root and a `## Matching accounts` heading in the glossary, ask for a narrow patch.

```text
Use agents-md-writer to update only AGENTS.md. Before joining account
reports or changing how Active is calculated, require reading Matching
accounts in GLOSSARY.md. Keep the rule against matching by number alone
inline. Verify the relative link and heading.
```

The resulting [conditional instruction](organizing-agents.md) can be this short.

```markdown
Never match accounts by number alone. Before joining account reports
or changing how Active is calculated, read
[Matching accounts](GLOSSARY.md#matching-accounts) for the keys and relationships.
```

**4. Check it in a fresh session.** Give the reader a new case without naming the files.

> Sign-in 18 is assigned to service 63. Its agreement is in force. Service 63 allocates to East / 18 and West / 18. If I disable sign-in 18, should the report mark service 63 inactive or merge the posting rows?

The agreement stays active. The two books make these distinct destinations. Check that the reader used the assignment and allocations to explain both answers. A spelling fix in the README should need no glossary lookup.

## Refactor unfamiliar code

Suppose you want to extract a shared role check. Start with [architecture-discovery](examples.md#try-architecture-discovery) if you cannot yet trace the callers.

```text
Use architecture-discovery to follow a denied role change from the web
console and CLI. Show where each path checks permissions, writes state,
and returns an error.
```

Use [refactoring-safety](examples.md#try-refactoring-safety) to turn that trace into a before-and-after check.

```text
Use refactoring-safety before extracting the shared role check.
What could change even if both clients still report “access denied”?
Show how to detect a role write or a missing audit event.
```

**Your decision.** If the clients log denials differently, establish whether either behavior is required. Keep any intentional policy change separate. Once you know what must stay the same, request the refactor and compare both paths from equivalent starting states.

## Prepare a PR

Suppose your working tree contains the role update and an unrelated CLI cleanup. Start with [code-review](examples.md#try-code-review). If a test looks reassuring but its assertions are unclear, follow up with [test-gap-analysis](examples.md#try-test-gap-analysis).

```text
Use code-review on my uncommitted changes. Can a failed audit write
leave the new role in place? If the tests look green, use
test-gap-analysis to identify which assertion would catch that fault.
Flag unrelated edits. Leave the working tree and index untouched.
```

An assertion on the error response alone leaves the stored role unchecked. Close that gap before deciding what belongs together.

```text
Use commit-split to propose commits for the current changes. Keep the
role update and its regression test together. Could the CLI cleanup
ship separately? Show the plan only.
```

Skip [commit-split](examples.md#try-commit-split) if the change already answers one review question. Give a separate instruction to create commits.

## Triage review feedback

Give [review-triage](examples.md#try-review-triage) the original comment, the revision it refers to, and the current diff. A reviewer can spot a real bug and suggest a fix that breaks a requirement.

```text
Use review-triage on this comment from the previous revision of AUTH-42.
“A slow audit write holds up role changes. Save the role first and
write the audit record in the background.”
Check the delay and the proposed fix separately against the current
revision. Leave the code and review thread unchanged.
```

The delay needs measurements. If a failed audit write must leave the role unchanged, a separate background write would break that rule. Decide whether the delay warrants further work. If you approve a fix, ask for it separately, then check the revised behavior.

```text
Use implementation-verification on the updated diff. Show evidence
that a failed audit write leaves the old role in place. Report the
latency measurements separately and flag any missing evidence.
```

## Reflect on the session (optional)

When work took a surprising turn, use [retro](examples.md#try-retro) while the decisions and their consequences are still visible.

```text
Use retro to review how we handled the feedback. Which check helped
us avoid a regression? What, if anything, should we try next time?
```

A useful outcome might be to keep checking the reported delay and the proposed remedy separately. The review stays in chat unless you ask to save a local note. For unfinished work that another agent needs to resume, use [context-handoff](examples.md#try-context-handoff).
