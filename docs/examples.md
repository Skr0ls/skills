# Skill examples

Choose a skill in the [catalog](../README.md#skill-catalog) to jump to its example. Each section links to the instructions and resources for that skill.

## Carry one decision through delivery

Suppose a team lead owns a ticket about restoring access after a top-up. Developers may comment on it. Use only the steps you need.

1. Use [behavior-specification](#try-behavior-specification) to settle the case where two holds coexist. Ask [plan-proposal](#try-plan-proposal) for implementation choices and confirm the approach.
2. Ask [work-item-writer](#try-work-item-writer) to post the accepted design as a comment. Keep the lead's criteria intact. Ask [task-decomposition](#try-task-decomposition) for review boundaries. The breakdown can stay in chat or go to a named destination.
3. Before switching machines, use [context-handoff](#try-context-handoff) to identify what the next developer can retrieve and what must travel separately. A local path alone will not move the changes.
4. If the owner raises the threshold from 10 to 15, use [implementation-verification](#try-implementation-verification) against the current ticket. Check balances of 10, 14, and 15 and the case with both holds. Recheck the user guide. A change to a threshold alone need not replace an ADR about which module evaluates holds.

## Try adr-writer

Give your agent the [adr-writer directory](../skills/adr-writer/) and the source of an agreed decision, such as a design note or a decision summary from [grill-me](#try-grill-me).

> Create an ADR in this project. We agreed to move CSV exports to background jobs because they can exceed the gateway timeout. The gateway policy prevents increasing it. PDF exports stay synchronous. We haven't picked a queue yet.

The agent follows the project's Architecture Decision Record (ADR) format and links related decisions. It leaves the queue choice open. Ask for a draft to preview the Markdown in chat without writing files.

## Try agents-md-writer

Give your agent the [agents-md-writer directory](../skills/agents-md-writer/) and open the project. You can start without a list of rules.

> Initialize AGENTS.md so a new agent can find the setup instructions and available checks. Keep it short.

The agent verifies facts such as where a command runs and which environment it needs. You decide when running it is mandatory. To change one rule, specify its scope and exceptions.

> Update the catalog's AGENTS.md. When changing JSON schemas in `catalog/schema/`, also run the schema check. Documentation-only changes are exempt from that extra check.

> Shorten AGENTS.md without changing any rules. Show me the draft and the size difference. Leave the file untouched.

The agent trims repetition and checks that the same changes still require the same actions. In the example above, a schema edit still requires the extra check and a documentation-only edit remains exempt. If shortening would change a rule, the agent keeps its wording.

> Organize AGENTS.md so contributors changing public CSV columns know when to read the compatibility section in docs/exports.md. Keep the required check and its exceptions inline. Edit only AGENTS.md.

The agent verifies the section and adds a conditional link. If the section is missing, it reports the gap. See [Organize AGENTS.md](organizing-agents.md) for a worked example and a way to test the instructions.

> Review how AGENTS.md handles conflicting tickets, product commitments and ADRs. Suggest a rule in chat. Check it against a valid release exception and one approved only for a previous version. Leave files unchanged.

The agent checks who can approve the change and which parts of the ticket can proceed. It leaves proposed rules out of the file until accepted.

For a rule that depends on what a term means, see [when to read GLOSSARY.md](workflow.md#organize-a-glossary-by-bounded-context).

Ask for a read-only review to find stale commands and conflicting rules. If a fix changes who receives an instruction, expect a check for both an affected task and a nearby task that already works. Independent critique is optional. The skill leaves hooks and CI unchanged.

## Try architecture-discovery

Give your agent the [architecture-discovery directory](../skills/architecture-discovery/) and point it to a repository, subsystem, or operation.

> Walk me through a handoff in this collection. Who gathers workspace information, who writes the brief, and how does the final path reach the next chat?

The agent maps responsibilities and follows the operation from its entry point to the result. It cites the relevant files and identifies any steps that depend on configuration or systems it cannot inspect. The project stays unchanged.

To turn the findings into a contributor guide, follow [Write ARCHITECTURE.md](workflow.md#write-an-architecture-guide).

## Try assumption-check

Give your agent the [assumption-check directory](../skills/assumption-check/), the decision you are considering, and any evidence behind it.

> Our client reuses the report ID and the retry test passes. Can we safely retry for 30 minutes after a timeout? Separate facts from assumptions.

Suppose the test uses an in-memory fake. The provider treats IDs as new ten minutes after completion and says nothing about requests still in progress.

| Claim | Assessment | What changes |
| --- | --- | --- |
| The client sends the same ID for the same job. | Supported by the request builder. | Keep reusing the ID. |
| A completed request is protected for 30 minutes. | Contradicted by the ten-minute limit. | A retry 11 minutes after completion can deliver a second report. |
| Retrying while the first request is running is safe. | Unverified. The test only covers sequential calls. | Check the provider's concurrent request guarantee before relying on even a shorter retry window. |

Even without production retry settings, the agent can propose a local check. Simulate a lost response after delivery, advance the clock 11 minutes, then retry with the same ID. A second delivery under the provider's expiration rule would disprove the 30-minute guarantee. Whether production retries that late remains open.

The agent reports the evidence in chat. For an interactive challenge to the plan, use [grill-me](#try-grill-me). To decide whether the feature is worth building, use [idea-validation](#try-idea-validation).

## Try backward-compatibility-audit

Give your agent the [backward-compatibility-audit directory](../skills/backward-compatibility-audit/), the versions to compare, and an old client, command, or data sample when available.

> We changed the report CLI in this PR. Does the invoice script shipped with 1.8 still calculate the right total? Check the default invocation and an explicit row limit. Leave the project unchanged.

Suppose the invoices are 12 and 14. The old script sums the returned rows and ignores extra JSON fields.

| Old script invocation | Release 1.8 | PR build | Result |
| --- | --- | --- | --- |
| No limit supplied | 26 | 12 | Both commands succeed, but the new default drops the second invoice. |
| Limit of two | 26 | 26 | The script ignores the new `total` field and still sums both rows. |

The agent gives a way to reproduce the difference and suggests keeping the old default. If the change is still a proposal, use [change-impact-analysis](#try-change-impact-analysis) to identify affected consumers and plan checks.

## Try behavior-specification

Give your agent the [behavior-specification directory](../skills/behavior-specification/) and the rules you want to check. Ask for examples, a decision table, or a diagram.

> Show me a decision table before we implement top-ups. Below 10 credits a financial hold stays in place. At 10 or more, clear it and restore access if it is the only hold. An administrative hold always blocks access and survives a top-up. Both holds can coexist.

| Case | Holds before top-up | Balance after | Holds remaining | Access |
| --- | --- | --- | --- | --- |
| A | Financial | 9 | Financial | Blocked |
| B | Financial | 10 | None | Restored |
| C | Administrative | 10 | Administrative | Blocked |
| D | Both | 10 | Administrative remains. Financial hold undecided. | Blocked |

> In D, should the top-up clear the financial hold even though the administrative hold still blocks access?

The agent keeps the known outcome visible while you decide the missing rule. The examples stay in chat. Ask for [test-writer](#try-test-writer) to turn agreed cases into automated tests or [tdd](#try-tdd) to implement them test-first.

## Try change-impact-analysis

Give your agent the [change-impact-analysis directory](../skills/change-impact-analysis/), the project, and the behavior you want to change. Mention any guarantees you need to keep.

> What would break if `save_handoff.py` printed a single JSON object with a `path` field on success? Users still need a prompt they can paste into another chat. Which consumers need updates and what should we test?

The agent traces each effect to a consumer, explains what would change, and suggests focused checks. It flags assumptions and gaps such as callers outside the repository. The analysis leaves the project untouched.

## Try code-review

Give your reviewer the [code-review directory](../skills/code-review/), the change, and its baseline. Include the intended behavior if it is missing from the project.

> Review this change before merge. Retrying a booking must preserve its original position in the queue.

The reviewer compares behavior across revisions, checks each concern against callers and tests, and reads the changed code for clarity. It reports concrete defects separately from readability suggestions and leaves the project unchanged. A full review also covers size and cohesion. A small unrelated billing change may warrant its own PR even when a large set of booking fixtures belongs with the fix.

For example, a retry might move a booking to the back of the queue. The reviewer can flag that defect and still point out that a helper named `has_room` reserves a slot. A name like `try_reserve_slot` makes the state change visible to the next reader. Where two steps run together, expect a specific suggestion such as a blank line between checking eligibility and building the confirmation.

The reviewer checks size in the background. Only a concrete recommendation to split the PR includes verified counts and their source, when available.

For an independent review, start a fresh session with the original task, constraints, and changes. Leave out the author's conclusions.

## Try commit-split

Give your agent access to the [commit-split directory](../skills/commit-split/) and open the Git checkout with your changes. To preview the split, ask for a plan.

> How would you split these changes into reviewable commits? The README contains edits for two different tasks.

The agent groups edits by purpose and suggests PR boundaries when groups can ship independently. Several commits may belong in one PR. The plan leaves Git untouched.

The Git inventory lists 50 paths per page by default. For manual inspection, run `python3 skills/commit-split/scripts/inventory.py --help` from this collection. Use `--summary` for counts, `--limit 20` for smaller pages or `--all` for the full listing. Follow `next_cursor` with `--cursor TOKEN` until it is null. Restart if Git status changes between pages. Always inspect the diffs before staging.

The [inventory helper](../skills/commit-split/scripts/inventory.py) lists staged, unstaged and untracked paths without a cutoff. It highlights overlaps, rename sources, conflicts and operations in progress. The agent still checks both diffs for content. Without Python 3.10+, it uses Git directly.

To create local commits, say which changes to include or leave alone.

> Split the changes into logical commits and commit them. Keep each fix with its tests. Leave my staged notes untouched.

The agent reports commit hashes, verification results, and remaining changes. It never pushes or rewrites existing commits.

## Try context-handoff

Give the agent working on your task access to the [context-handoff directory](../skills/context-handoff/). Ask it to preserve anything a fresh session would struggle to recover.

> Prepare a brief handoff for a new chat. Keep the failed approaches, the reason we rejected retries, and which tests still need to run.

The helper saves and verifies a Markdown file under `.ai/handoffs/` in the target project. It records the current Git commit when available. Uncommitted files can change under the same commit, so the recipient should recheck the sources for the next step. The agent returns one line you can paste directly into the next chat.

```text
Resume from /absolute/path/to/.ai/handoffs/payment-refactoring.md
```

Reusing a topic creates a numbered file and the prompt includes its actual path. Ask for chat-only output to skip the write.

> The next developer has the repository on another machine and read access to the tracker. They cannot see my private plan. Prepare a handoff for them.

Expect a portable brief in chat. It names the source version, decisions, checks, and any unpublished edits that still need to travel. Ask for a transfer file if preferred. The agent does not upload it or grant access.

The helpers use Python 3.10+ and the standard library. The Git snapshot lists up to 30 paths per category and reports omitted counts. Without Git, the agent can still prepare a handoff. The skill leaves Git staging and ignore rules unchanged.

## Try retro

Give the agent the [retro directory](../skills/retro/) and use the current conversation or supply a session record.

> Review how we worked together. We repeated a failing network check twice before switching to the local check in our guide. CI passed later. What should we keep or change?

Expect a short retrospective in chat. The outage explains the first failure. Repeating the same command cost time. Next time, try the documented local check after the first connection failure and see whether it gives feedback without another retry. A smooth session may need no changes.

> Use retro to review this session and save a local note.

The agent removes private details and passes the draft to the helper. It returns the absolute path of a new UTF-8 Markdown note under `.ai/retros/`, for example `.ai/retros/2026-03-20-143000-retro.md`. You can move the file to your own notes. Nothing is uploaded.

Saving requires Python 3.10+ on a POSIX system with directory descriptor support. Run from the Git worktree root. Git must already ignore the destination, for example through `/.ai/retros/` in `.git/info/exclude` or `.gitignore`. The helper checks the exact path, refuses symlinks and existing files, and verifies the write. If it cannot save, the draft stays in chat. The skill never edits ignore rules.

## Try dead-code-audit

Give your agent the [dead-code-audit directory](../skills/dead-code-audit/) and name a symbol, module, or change to inspect.

> Audit the handoff helpers for dead code. I can't find a Python caller for `save_handoff.py`. Is it still used?

The agent checks entry points outside the module, including commands in skill instructions. It cites evidence for each removal candidate and lists unresolved uses separately. The audit leaves files untouched.

## Try decision-reassessment

Give your agent the [decision-reassessment directory](../skills/decision-reassessment/), the original decision, and the evidence that prompted another look.

> ADR-7 says to revisit the in-process queue after three consecutive weeks with p95 wait above two seconds. Our last three weekly figures are 2.3, 2.1, and 2.4 seconds. Should we switch to a broker?

The agent checks that the measurements are comparable and identifies which assumptions changed. Here the threshold warrants a review. A switch still needs evidence that the broker improves the wait enough to justify migration. The existing record stays intact. Use [adr-writer](#try-adr-writer) once a replacement has been accepted.

## Try dependency-audit

Give your agent the [dependency-audit directory](../skills/dependency-audit/) and point it to a package, workspace, or repository.

> Do we still need PyYAML in requirements.txt? I can't find an import named PyYAML.

The agent maps the package to the modules it provides and checks which tools use them. Here, the skill validator imports `yaml` from PyYAML. The audit reports its evidence and leaves the environment unchanged.

## Try dependency-boundary-audit

Give your agent the [dependency-boundary-audit directory](../skills/dependency-boundary-audit/) and the rule or boundary to inspect.

> Billing may import orders.api but must never import orders.internal directly. Our architecture test passes. Does it cover the new billing jobs?

Suppose the test checks `billing/*.py`. A direct import of `orders.internal` in `billing/jobs/retry.py` violates the rule and falls outside the scan. A call through `orders.api` remains allowed even if that API calls the same implementation. The agent reports both paths and suggests extending the existing check to nested modules. It leaves the test unchanged.

## Try design-principles

Give your agent the [design-principles directory](../skills/design-principles/) and the decisions that explain how the team handled similar trade-offs.

> We delayed report downloads to include every row. Search previews may show a labeled sample. What principle should guide the next speed versus completeness decision? Does it cover emailed reports?

The agent preserves the rule for downloads and the exception for previews. It proposes treating emailed reports like downloads and asks who can approve that extension. Use [adr-writer](#try-adr-writer) to record a specific decision once agreed.

## Try docs-audit

Give your agent the [docs-audit directory](../skills/docs-audit/), the documentation, and the project revision it describes.

> Audit our export and import guides. Can a hosted operator follow them end to end? Which parts could we stop maintaining?

The [offline checker](../skills/docs-audit/scripts/check_links.py) can inspect links across selected Markdown pages. A working link can still send a reader to the wrong procedure. The agent checks the destination's prerequisites too.

Suppose the export guide recommends the default format. Hosted exports default to JSON, local exports default to CSV, and the importer accepts only CSV. Expect **Update** for the hosted instructions with both sources cited. The reviewer suggests checking that an explicit hosted CSV export imports successfully and the local default still works. A historical decision about local exports can stay intact.

If the guide manually copies an option table from a generated reference, expect **Consolidate** when readers can reach that reference. An offline checklist may need its own warning before an irreversible step. Expect **Keep** for that warning. The agent reports recommendations in chat and leaves files untouched.

## Try docs-writer

Give your agent the [docs-writer directory](../skills/docs-writer/), the project, and the change to document.

> Update our export guide for the new CLI. Operators still need to save the sample as CSV.

Suppose the CLI replaced `--csv` with `--format csv`. The agent checks the example against the current command, updates the affected step, and keeps the existing instructions for saving the output. If a generated reference still shows the old flag, the agent points to its source and leaves the generated file alone.

> Bring the developer guide up to date after we extracted the export logic into a new class.

If the CLI is the only supported entry point and the documented commands still work, expect a short explanation and no file changes. A new class alone gives readers no new task.

> Make sure operators know which format to use for the nightly import.

The generated reference may list both formats but omit that the importer requires CSV. In that case the agent adds the missing instruction and a way to check the header, leaving the full option list in the reference.

> Write ARCHITECTURE.md from our analysis of badge printing. Help a developer decide where to change the print format.

If tests run inline but the repository defaults to a broker, the guide explains the difference and where to check the deployed mode. See [Write ARCHITECTURE.md](workflow.md#write-an-architecture-guide) for the full recipe.

For constraints that shape several features, see [Write PRODUCT.md](workflow.md#write-a-product-guide).

## Try domain-glossary

Give your agent the [domain-glossary directory](../skills/domain-glossary/) and the project sources that use the terms.

> Does Account mean the same thing in Identity and Billing? Can we use Customer instead?

Suppose two sign-in profiles can access the same billing ledger, and one customer can own several ledgers. The agent explains each use of Account with that example and cites the relevant agreements. The explanation stays in chat.

> Add Account and Wallet to the Billing section of our glossary.

If the team has agreed on Account but uses Wallet for both the ledger and its prepaid balance, only Account goes into the glossary. Expect a question such as “Does a ledger without a prepaid balance still have a Wallet?” The Identity entry stays intact.

See [Organize a glossary by bounded context](workflow.md#organize-a-glossary-by-bounded-context) to trace an Account across three reports and link the relevant section from AGENTS.md.

## Try empirical-research

Give your agent the [empirical-research directory](../skills/empirical-research/), the outcome you care about and a way to reproduce the comparison.

> The new report builder looks faster. Compare the same jobs in pilot.csv. A report must contain every row. Should we switch? Use the saved data only.

The agent pairs runs by job, compares elapsed time and checks row counts. If the faster builder drops rows, the report shows which jobs failed and how to repeat the check. Matching counts alone cannot prove that the contents match. If the data is missing, expect a test plan and an open decision.

## Try grill-me

Give your agent access to the [grill-me directory](../skills/grill-me/) so it can read the instructions, review dimensions, and summary template. Open the project you want to discuss and ask for a critical review.

> Grill me on this plan. We'll recognize retries by comparing file contents. A retry must never add duplicate rows, and staff can deliberately import the same file twice.

Expect a counterexample. A retry after a lost reply and a deliberate second import send identical bytes but require different results. The agent should explain why a content match fails. If the client contract is unavailable, it may ask what other metadata the client sends. Try correcting the premise.

> I left out a detail. Each new submission gets a unique ID. Retries reuse it. The server stores the ID and result together with the imported rows and returns that result for repeated IDs.

The agent should withdraw the objection about identical files. A useful check retries a committed import after losing its reply, then starts a new import of the same file. Only the new submission adds more rows. For a comparison of viable designs, use [plan-proposal](#try-plan-proposal).

> Grill me on this preview design. We accept the last request ID even after cancellation. Animate the late reply step by step.

Simple sequences stay in chat. For complex flows, the agent can show Mermaid in a compatible chat or step through a race using HTML. In a local terminal with desktop access, the [interview viewer](../skills/grill-me/scripts/show_interview.py) opens your browser when permitted. The counterexample and any question stay in chat. Ask for chat only to avoid opening a page. On SSH or a headless host, the agent returns the absolute path of a standalone HTML snapshot.

Each local interview uses its own temporary file. Switch back to the tab to see the latest visual. Reload it if the browser blocks the automatic check. If you closed it, say “Reopen the interview diagram.” The agent can reopen the same file. It cannot detect a closed tab. No server runs in the background.

The next visual replaces the previous one in the local tab. Headless snapshots stay separate. To keep an event trace, request a separate HTML copy. Successful renders clean up unchanged temporary interview pages older than seven days. The viewer leaves explicit copies and edited files alone.

The agent checks the existing flow, asks about the most consequential open decision, and recommends an option with its trade-offs. You can revise a decision, defer it, or stop. At the end, keep the summary in chat or save it in the project. Give a future session the saved path to resume the discussion.

## Try idea-validation

Give your agent the [idea-validation directory](../skills/idea-validation/), the problem, and any evidence about how people handle it today.

> Should we build a custom installer for this collection? We want to install selected skills in two agents without losing local edits. Compare the current workflow with existing tools and suggest a cheap way to test the need.

The agent separates observations from preferences and predictions, recommends whether to proceed, and describes what result would change its assessment. It leaves the experiment unrun and the project untouched. Use [grill-me](#try-grill-me) to challenge a proposed design once the goal is settled.

## Try implementation-verification

Give your agent the [implementation-verification directory](../skills/implementation-verification/), the change to inspect, and the original request or existing specification with any corrections.

> Check the current handoff helper against these requirements. Saving twice with the same topic must preserve both files. Each success must print exactly one line starting with `Resume from` and pointing to the file just created. A failed save must produce no resume prompt.

> Did PRs 10–12 together deliver TASK-8 on main? Both the web app and CLI must submit reports through `POST /reports`.

The agent traces each criterion across the merged changes. A CLI that still posts to `/report` can pass isolated tests with a mocked server and fail against the integrated API. If only separate branches are available, the combined result remains unverified.

When criteria have stable IDs, the agent checks the draft against the original list. A failed requirement still needs a row. Accounting for every ID does not imply the implementation passed.

To check for scope creep, give the agent the original request, accepted changes, and a baseline for comparison.

> Compare this patch with ROLE-17. We asked for an empty list with no focus when a search finds no roles. We later agreed to trim surrounding spaces. Report only changes beyond that agreement and what we could leave out.

Suppose the patch also adds a `count` field to the response. Both requirements can pass while that field still needs a decision. Ask who needs it before expanding the contract. Keep the empty-result guard and its regression test together. Sorting that already existed in the baseline falls outside this review.

If the team chose a cache to prevent duplicate notifications but shipped a database constraint instead, the agent tests the retry guarantee and reports the design change separately. If the cache itself was mandatory, the missing cache also fails that requirement.

If the owner changes a threshold after the handoff, the agent rechecks the affected cases against the applicable revision. It distinguishes an approved correction from a later suggestion and flags stale instructions. A rule change may require a guide update while leaving the decision about which module owns the rule intact.

For an [OpenSpec](../skills/implementation-verification/references/openspec.md) project, name the change and ask the agent to check its requirements and scenarios. The report cites the source of each requirement separately from the evidence that the implementation satisfies it. A checked task alone cannot establish that the behavior works. The skill leaves code and specifications untouched.

## Try overengineering-audit

Give your agent the [overengineering-audit directory](../skills/overengineering-audit/) and specify the change or component to inspect. The default scope is the current working tree changes, including relevant new files.

> Audit the handoff helpers for overengineering. Could we simplify how they save files while keeping existing notes safe when two sessions write at once?

The audit leaves files untouched. Each finding explains a concrete cost, a simpler alternative, its trade-offs, and how to verify that required behavior survives. Questions that could change the verdict appear separately. An audit can return zero findings.

## Try plan-proposal

Give your agent the [plan-proposal directory](../skills/plan-proposal/) and the outcome you want. For a critical interview about an existing plan, use [grill-me](#try-grill-me).

Ask about one decision to keep the round focused. If conflicting requirements block the entire plan, the agent can use `grill-me` when available or show the conflict itself. A constraint affecting one branch leaves independent choices available.

> Propose a plan for updating selected skills in two agents. Local edits must survive. Show me the decisions and alternatives before writing code.

For each viable approach, check what happens if someone edits a local file between preview and update. The new edit must survive. If a choice rules out an approach, its follow-up questions should disappear.

Each decision with multiple options shows a recommended card (A) and alternatives (B–D). Nothing starts selected. Click a card to select it, another to switch, or the same one again to clear it.

When the outcome differs by option, follow the same local edit through branches **1A** and **1B** to see which copies get updated. A local terminal can open a complex comparison in the browser. The agent also lists the choices and trade-offs in chat. A compatible chat can show both branches in one Mermaid diagram or a separate diagram per code. For HTML plans, `--mermaid` embeds SVG images using a trusted local Mermaid CLI (`mmdc`) supporting `--no-font-embed`. If rendering fails, the captions and source remain visible.

> Propose a plan for cancelling an in-flight preview. Animate both options when the reply arrives late. Should we restore the original sketch or keep the last successful preview?

The agent can use interactive playback when timing determines the outcome. Press **Play**, step backward or forward, or drag the slider to compare the screens at the same event. Playback can pause at a critical step. Only the decision cards and your own answer affect the reply. The player runs offline without Mermaid CLI.

Choose **My own answer** to write a different proposal. Switching to a card keeps your draft on the open page and excludes it from the reply. Reopen the field to use it again. Blank answers leave the question open.

**Copy reply** combines the selected codes and custom answers. If the browser blocks clipboard access, the page highlights the reply and asks you to copy it manually. Paste the result in chat to confirm. For example, this accepts the recommendation for question 1, leaves question 2 open and proposes a different approach for question 3.

```text
1A
3 — Install updates side by side and keep the previous version available.
```

An unchanged question 2 still accepts `2B` from the first page. If the choices for 2 change, the replacement gets a new number, such as 4. A late `2B` then requires clarification and cannot approve `4B`.

The [renderer](../skills/plan-proposal/scripts/render_plan.py) uses Python 3.10+ and the standard library. If the chat can run the interactive cards, the agent uses `--fragment` and shows the plan there without opening a browser. If the chat only shows static previews or text, a local agent uses `--open` when permitted to save the page and launch your default browser in one call. If the browser fails to start, you still get the file path and the choices in chat.

Inline rendering writes HTML to stdout without creating a page on disk. Each browser round gets its own temporary page so a new round leaves previous draft answers alone. Each successful render removes unchanged managed pages older than seven days from the same temporary directory. Ask for a saved copy to keep a plan. Both automatic and manual cleanup skip explicit copies, edited or replaced files, and pages from older versions that lack a verifiable file identity.

To delete **all** managed browser pages across projects, including recent ones, run `python3 scripts/render_plan.py --clean` from the [skill directory](../skills/plan-proposal/). Reopen commands for deleted pages will stop working.

On SSH or a headless host, `--headless` saves a separate HTML page for each round. The agent gives you its absolute path and keeps the choices in chat. Ask for chat only to skip both the file and browser. Approval leaves the project unchanged.

> Summarize the update plan for both agents. Keep my side-by-side installation proposal for question 3 and leave question 2 open.

The summary explains how the proposed update preserves local edits and keeps the previous version available. It identifies the unresolved choice separately. If you requested a diagram, it shows the proposed flow in editable form. You can hand the summary to [work-item-writer](#try-work-item-writer) if you want to share it.

## Try project-goals

Give your agent the [project-goals directory](../skills/project-goals/) and any existing goals, measurements or constraints. You can also start with a conversation.

> I own reporting. We want month-end reports to feel faster. Help me define success before we pick a solution. Ask me about the launch criteria.

The agent asks whose experience should decide the result and what would make a faster report unacceptable. For example, time until a complete download may matter more than time until a preview appears. You get a short guide in chat with approved limits, proposed measures and open questions. Once the goal is clear, [empirical-research](#try-empirical-research) can test a change.

## Try ps-debug

Use [ps-debug](../skills/ps-debug/) to carry a failing case from [root-cause-analysis](#try-root-cause-analysis) into [test-writer](#try-test-writer).

> Use ps-debug. An empty CSV download returns zero bytes. EXP-5 requires a header even with no rows. Show me the regression check first.

Expect the agent to compare empty and populated downloads, trace where the header disappears and draft a check in chat. If the failure already has a test, reuse it.

> Fix the bug and add the regression test. Check that a populated download keeps its row order.

Look for the same failing case before and after the edit, plus the populated case. If the failure cannot be reproduced, expect a concrete next check.

## Try ps-design

Use [ps-design](../skills/ps-design/) to compare options with [plan-proposal](#try-plan-proposal) and clarify blockers with [grill-me](#try-grill-me) when needed. The full plugin includes all three. Start with the [command for your client](../README.md#run-a-workflow-command) or ask by name.

The workflow carries your display preferences across stages. Interactive choices use the same numbered cards even for a single blocking decision. **Inline** uses the chat, **Local** opens a browser and **Headless** returns a file path. Each new round gets a separate page to preserve drafts. Clarifications refer back to the original choices.

> Use ps-design. We change a role, then write an audit entry. Both writes can share a SQL transaction. We also have a background worker. What if the audit write fails? Keep this in chat.

Expect one question about whether an unaudited change may take effect. Try replying with a constraint alone.

> The old role must stay in effect if audit fails. The admin can check the result later.

The agent can now compare an immediate result with a pending request. Both must commit the role and audit together. A useful check forces an audit failure and verifies that the old role still applies. If you already settled on a synchronous rollback, the agent should summarize it and stop. Approval covers the design only.

## Try ps-feedback

Give [ps-feedback](../skills/ps-feedback/) the comments and the version under review. It starts with [review-triage](#try-review-triage).

> Use ps-feedback on the current diff. C1 says empty exports lose the header. C2 says to delete the audit call because the export records the count twice. EXP-5 requires one count per export.

Expect a verdict for each comment. If the code records exactly one count, the agent should reject C2. Review the proposed corrections before approving any edits.

> Fix C1 only, with a regression test. Preserve the audit count even for zero rows.

The agent applies the approved fix and uses [implementation-verification](#try-implementation-verification) to check both the header and the count. The review threads stay open.

## Try ps-refactor

Use [ps-refactor](../skills/ps-refactor/) to connect [change-impact-analysis](#try-change-impact-analysis) to [refactoring-safety](#try-refactoring-safety).

> Use ps-refactor before extracting the shared CSV formatter. Downloads return bytes and the nightly job writes to storage. What should we compare?

Expect checks at both entry points. Compare downloaded bytes and stored content for the same input. A second audit event should halt the extraction even if the CSV is identical. The agent proposes the first move and leaves the code alone.

## Try ps-review

Start [ps-review](../skills/ps-review/) with the [command for your client](../README.md#run-a-workflow-command) or ask by name. It runs [code-review](#try-code-review) on the change and [implementation-verification](#try-implementation-verification) on the delivery target.

> Use ps-review on this branch against main. EXP-5 requires a CSV header even for an empty export, both in the API and in the console. The API can ship first. Check the branch tip and tell me whether we can merge this PR and close EXP-5.

If the API returns the header and the console still calls the old endpoint, the report can recommend merging a sound API change while keeping EXP-5 open. It should show the console call and identify the remaining check for an empty export.

If the ticket is unavailable, the agent can still review the diff. It asks for the missing criteria and leaves delivery unverified. It never edits files, merges the PR or closes the ticket.

## Try ps-ship

Use [ps-ship](../skills/ps-ship/) for the checks in [ps-review](#try-ps-review) followed by a [commit-split](#try-commit-split) plan. It uses [code-review](#try-code-review) and [implementation-verification](#try-implementation-verification) directly, so a separate review command is optional.

> Use ps-ship on the local EXP-5 changes against HEAD. Check the working tree for a header and one audit count even on empty exports. Leave the unrelated README edit out.

If the header test passes but the zero count is missing, expect a blocker and no commit plan. After the fix, expect a proposed commit grouping the correction with its regression test. The agent leaves files untouched and never stages or commits changes.

## Try readme-audit

Give your agent the [readme-audit directory](../skills/readme-audit/) and the checkout or release the README describes.

> Check the [Add a skill](../README.md#add-a-skill) instructions from a fresh checkout. Where would a contributor get stuck?

The [offline checker](../skills/readme-audit/scripts/check_links.py) resolves relative paths from the README directory, flags case differences and lists fragments for manual review. It uses Python 3.10+ and the standard library. The agent can check links manually without Python.

The agent follows the steps in order, cites evidence for each mismatch, and separates confirmed problems from unverified claims. It leaves files untouched. Use [readme-writer](#try-readme-writer) to apply corrections.

## Try readme-writer

Open the project you want to document in your coding agent. Give the agent the contents of [SKILL.md](../skills/readme-writer/SKILL.md) or point it to that file if it can read this checkout. The skill itself needs no Python setup.

**Preview a full README**

> Draft a README for this project. Show the shortest way to try it from a fresh checkout and how to tell it worked. Return Markdown and leave the files untouched.

**Edit one section in place**

> Update only the setup section of README.md. Check the commands against the current project and tell me which ones you ran.

In both cases, the agent should check commands against the project, distinguish what it ran from what it inspected, and flag missing information outside the README. Use this skill when you want a draft or an edit. Audit-only requests fall outside its scope.

## Try refactoring-safety

Give your agent the [refactoring-safety directory](../skills/refactoring-safety/), the current implementation, and the structural change you have in mind.

> I want to separate Git invocation, parsing, and rendering in the handoff snapshot helper. How can we check that it behaves the same before and after each step?

The agent identifies what to observe beyond the returned JSON, which checks already protect it, and which differences should stop the refactor. It leaves the checkout unchanged. Use [test-writer](#try-test-writer) to turn the plan into executable tests.

## Try review-triage

Give your agent the [review-triage directory](../skills/review-triage/), the review comments, and the change they refer to. Include the reviewed revision when a patch has moved on.

> A reviewer says a retry can send a duplicate notification and suggests marking it sent before calling the provider. Another comment says the response lost its status field. Which comments still apply?

The agent checks each claim against the current delivery path and response contract. A duplicate may be reproducible even when the proposed fix would lose a notification if the provider rejected the first attempt. Expect separate judgments on the defect and the remedy, with evidence and the smallest useful next step.

If comments C7 and C9 describe the same defect, one verdict can cover both. The agent checks that both IDs appear and that a separate comment C8 still gets a verdict, even if it is refuted.

The assessment stays in chat. Files and review threads remain unchanged. For a fresh review of the patch, use [code-review](#try-code-review).

## Try root-cause-analysis

Give your agent the [root-cause-analysis directory](../skills/root-cause-analysis/), a failing example, and any relevant logs or working examples.

> A German request sometimes returns the English page title. The same request succeeds on another worker. Can you reproduce this locally and tell me what the incident logs prove?

The agent reports what it could confirm, which explanations remain plausible, and the next check or correction. It leaves the project unchanged. A local reproduction can establish a bug even when the logs cannot tie it to the incident.

> Give me only the smallest reproduction for the ticket. Stop before diagnosis.

For example, request the English title and then the German title on the same worker. Compare the second response with a German request on a fresh worker. The agent reports the exact steps, expected and actual titles, and how often the failure repeated from a clean start.

> Trace whether the second request hits the cache or reaches the translator. Keep page contents private.

The agent checks the call sequence with a temporary local trace. It compares results before, during and after tracing and reports if the symptom disappeared under observation.

## Try skill-audit

Give your agent the [skill-audit directory](../skills/skill-audit/) and the skill you want reviewed, including its helpers. If available, include an original request and the result you received.

> Audit `agents-md-writer`. Would it distinguish a permanent rule from a one-off instruction? Check whether asking for a draft could change my files.

The report compares a request the skill should handle with a similar request it should skip. It separates observations from predictions and suggests a focused check for each finding. Calling a skill by name can demonstrate its behavior but cannot establish automatic selection.

## Try task-decomposition

Give your agent the [task-decomposition directory](../skills/task-decomposition/), the agreed outcome, and any existing tasks or review rules.

> Split this change into small PRs. Admins can update a user's role from the web console and CLI. Every successful update must have an audit record from day one. What can we build in parallel?

One possible breakdown follows if the project can ship an API before its clients.

| PR | Review question | Depends on |
| --- | --- | --- |
| 1. Role update API, authorization, audit, and tests | Can an unauthorized or unaudited change succeed? Check denial and audit failure. | Human agreement on the permission rules |
| 2. Web console and tests | Does a rejected update leave the displayed role unchanged? | Review of PR 1 |
| 3. CLI and tests | Does a rejected update return a failure status? | Review of PR 1 |

The clients can proceed in parallel if they share no pending edits or fixtures. Finally, change a role through each client and verify both records. For a small fix, expect one PR with a regression check. The breakdown stays in chat by default.

To review a draft later, ask the agent to save it directly to a new local file such as `plan.md`. Saving the draft leaves approval and publication open.

> I approve this split. Save it under Delivery plan in AUTH-42. Keep the existing web ticket and its progress.

Only the agreed plan is updated, using [work-item-writer](#try-work-item-writer) when available. You can instead specify a comment, a shared planning document, or a new local file. The agent can suggest a separate ticket for an independently tracked outcome. It creates no branches, PRs, or child tickets.

If the ticket says to audit only successful changes but an example also logs denied attempts, expect a question before the agent splits that work. The agent contrasts the two cases using [behavior-specification](#try-behavior-specification) when available and carries your answer into the PR checks. Clear requirements go straight to the breakdown.

Use [plan-proposal](#try-plan-proposal) for open design choices and [commit-split](#try-commit-split) to organize existing edits into commits.

## Try tdd

Give your agent the [tdd directory](../skills/tdd/) and a feature or bug with an observable outcome.

> Fix billing test-first. A balance of 10 should cover a charge of 10 and leave zero. A balance of 9 must remain unchanged.

In an empty project, the agent sets up the minimum needed to run the first test. A missing dependency or broken runner does not count as a failing behavior test.

The agent runs one example before editing production code, checks why it failed, makes the smallest fix, and reruns the test. It repeats the cycle for the remaining behavior. If an example already passes, expect an explanation of what the test covers. Ask to **review the failing test before implementation** to pause after the first failure.

To keep using TDD without repeating the request, add a rule like this to your project's agent instructions or include it in an approved task.

> Use the tdd skill for changes to billing rules. Apply it throughout the task, including boundary cases. Ask me about ambiguous charges before implementing them.

For tests alone, use [test-writer](#try-test-writer). It leaves production code unchanged.

## Try test-gap-analysis

Give your agent the [test-gap-analysis directory](../skills/test-gap-analysis/), the behavior to assess, and access to the relevant code and tests.

> Retrying a batch must return the original row count without notifying subscribers again. Would our tests catch a duplicate notification? What is the smallest check that would protect us?

The agent traces the retry through the test setup and assertions. It identifies the check that would fail or explains how the fault could escape. It reports gaps and missing evidence separately and leaves the tests unchanged.

## Try test-writer

Give your agent the [test-writer directory](../skills/test-writer/), the code under test, and the behavior to protect. Include a bug report or acceptance example if it explains the expected result.

> Add regression tests for batch retries. A retry must return the original row count even if the input changes. Subscribers should receive exactly one notification across both attempts.

The agent checks existing coverage, writes focused tests using the project's tools, and reports what it ran. If the current code violates the contract, the agent keeps the failing regression test and explains the failure. Ask for a draft to leave files untouched. For a report on missing checks, use [test-gap-analysis](#try-test-gap-analysis).

## Try threat-modeling

Give your agent the [threat-modeling directory](../skills/threat-modeling/), the current design, and the guarantees people rely on. Include the existing model when revisiting a change.

> We now print a second copy of the event roster for the welcome desk. Attendees can withdraw consent until check-in. Which risks should we address before adopting this design?

Expect a review in chat. The agent traces who sees each copy and when the names become final. It might propose that the coordinator replace both lists from the final consent record before either desk opens. To check that rule, withdraw one attendee's consent just before the cutoff. Their name should disappear from both copies while a consenting attendee stays listed.

> We retired the printed copy. Update only THREAT_MODEL.md against the current design and leave our reporting policy alone.

The agent checks which paths still exist, retires obsolete claims, and keeps any remaining exposure visible. Use [grill-me](#try-grill-me) for a decision-by-decision interview.

## Try work-item-writer

Give your agent the [work-item-writer directory](../skills/work-item-writer/) and the agreed outcome. Include a ticket link, key, or path if you have one.

> Draft an issue in chat. After a CSV import times out, a manual retry with the same import ID must return the original row count and send no second notification. Automatic retries are out of scope.

The agent returns a title and body you can paste. The draft uses the project's template when available. It leaves publication and the [PR breakdown](#try-task-decomposition) for separate requests.

> File that issue where this project tracks bugs.

The agent checks project guidance and existing tickets before creating one. If the destination is unclear, it asks where to file it. A repository can use a separate tracker or keep its backlog in files.

> Update the retry ticket's acceptance criteria. Clarify that uploading the same CSV under a new ID starts a separate import. Keep everything else intact.

If several tickets match, the agent asks which one to edit. After a verified change, it returns the link or path. If access is unavailable, you get the proposed text and the reason it could not be applied.

The ticket can start without a design. After the team settles the approach, update the same item.

> Add the agreed design to IMP-7. The import ID must survive a retry. We chose to store the first result keyed by that ID. Keep the existing acceptance criteria.

The agent checks recent edits and linked work before updating Technical design. It distinguishes the required stable ID from the storage choice. If another developer already implemented a conflicting design, the agent shows the conflict before writing. There is no separate spec file to maintain.

> The lead owns the description. Post our agreed design as one comment on IMP-7. Keep the question about retention open.

The agent verifies the target and audience, checks for duplicate notes, and returns a reference to the saved comment. If commenting is unavailable, you get a draft. The description stays untouched.
