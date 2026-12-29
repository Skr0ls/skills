---
name: implementation-verification
description: >-
  Check delivered work against a ticket, spec or acceptance criteria. Report
  unmet requirements. Skip general reviews, design and repairs.
---

# Workflow

Report in chat. Preserve the checkout, Git state and external systems. Use a disposable environment for authorized setup, including dependency installation. When verifying installation itself, test the documented steps from a clean start. Report any workarounds separately from the original result.

## Establish the agreement

Identify the task, target and applicable date. Refresh authoritative sources for current checks or recover the historical agreement. For OpenSpec follow the [source guide](references/openspec.md). Ask if requirements are missing. Flag inaccessible evidence.

Before reading completion claims list testable outcomes, exclusions, compatibility and deliverables. Reuse IDs. Cite each source by path and heading or line, issue criterion or distinctive quote. For requested independent checks give a fresh reviewer sources, amendments, target and constraints without author conclusions. Disclose unavailable independence.

Reconcile plans, comments, examples, diagrams and handoffs. Cite original and approved corrections, replacing only affected clauses. Preserve mandatory guarantees and mechanisms. Suggestions, planned PR order, timestamps and passing tests cannot establish approval. For conflicting interpretations mark affected results Unverified unless all readings fail. Identify the decision needed.

## Check delivery

- Trace each pass condition and counterexample from the actual entry through configuration, failure paths and shipped artifacts. Check reachability or required rejection before failing on invalid inputs. Inspect assertions. Run minimal safe checks on disposable inputs. A setup error or empty search proves no omission.
- Trace each outcome through merged, reverted, squashed and pending work to the version consumed. Compare the same boundary or failure case on the last working revision and target, including existing data. Recheck both sides of changed boundaries and whether earlier tests catch regressions. Cite the working PR, breaking change and target evidence together when established. Never merge for proof. Missing integration evidence stays Unverified.
- For moved reads, state or effects, compare callers across successive operations on the same live instance or process. Change a setting between calls or retry after partial failure. State inputs, lifetime and observable results on both versions. Distinguish observation from prediction. Flag missing baselines. Judge protected behavior against the agreement. Report other differences separately as compatibility risks needing a decision.
- Check design deviations against intended guarantees. Identify material additions outside scope, excluding prerequisites and unrelated earlier work. Flag uncertain attribution.

## Check ID coverage before reporting

If requirements have stable IDs, run the [ID checker](scripts/check_coverage.py) before sending the verdict. Use `python3 -IBS <skill-dir>/scripts/check_coverage.py` with literal UTF-8 JSON on stdin, e.g. `{"expected":["R1","R2"],"reported":["R1"]}`.

- Take `expected` directly from the agreed scope, once per ID. Take `reported` independently from the draft verdict rows, including failed and unverified outcomes. Split outcomes may repeat an ID.
- Reconcile differences against the source and rerun. A match proves presence only. Without usable IDs or a working checker, reconcile manually and disclose any gaps.

# Output

Lead with target and main gap. Use **incomplete** for any failure or partial delivery, **inconclusive** for unresolved checks alone and **complete** only if all verified.

Use one row per outcome with requirement, source, verdict, implementation evidence and next action. Cite relevant PRs and target file, symbol, artifact or command result. Split differing cases.

- Verified — directly established.
- Partial — working cases plus demonstrated gaps.
- Failed — counterexample, confirmed omission or violated exclusion.
- Unverified — state missing evidence or check.

Include compatibility examples, planned versus actual design and impact, scope additions, pending decisions and skipped checks with reasons. Flag stale documentation and minimal follow-up. Preserve historical rationale. Suggest superseding ADRs only for lasting accepted changes. Fail documentation only when required.
