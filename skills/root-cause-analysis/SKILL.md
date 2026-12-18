---
name: root-cause-analysis
description: >-
  Investigate an observed failure with a minimal reproducer or a local trace.
  Use for "why does this fail intermittently?", "give me a repro for the
  ticket", or "trace which step rejected this job". Skip requests to only
  run checks, write a permanent regression test, add monitoring, verify
  requirements, review code for potential defects, or apply a known fix.
---

# Workflow

Keep the investigation read-only. Use isolated, disposable inputs for safe local checks. Leave project files, Git state, and external systems unchanged. Never replay a live operation or expose sensitive data in a reproducer.

## Locate the failure

1. Establish what happened, what should have happened, and the basis for that expectation. Identify the affected input, version, environment, and prior state where relevant. If the symptom is unclear, ask for one concrete failing example.
2. Reproduce the smallest failing case and compare it with a working case when safe. Preserve the conditions that matter, including request order and timing. If reproduction is impractical, use existing traces or artifacts. A successful rerun alone cannot rule out an intermittent fault.
3. If the user only needs a reproducer, repeat the reduced case from a clean start and stop. Return copyable setup and steps, expected and actual results, a passing control and repeat counts. If blocked, report the missing condition. Leave incident attribution open.
4. Follow the affected operation across boundaries. Match events by request, run, or artifact identity. Find the earliest supported divergence from expected behavior and trace how it produced the visible symptom. Mark gaps where the evidence stops.

## Test the explanation

- Compare plausible causes against the observations, including evidence that contradicts the leading one. A recent change, nearby log entry, or final exception alone cannot establish cause.
- Choose the cheapest check for which the leading explanations predict different results. State those predictions before running it. Vary one condition at a time where possible, or inspect a trace that distinguishes the paths.
- If runtime evidence is missing, use a debugger or one-shot wrapper on disposable inputs. Capture only safe identifiers, call order and outcomes at the relevant boundary. Compare the same case before, during and after tracing. If the symptom changes, flag the difference and limit the conclusion. Verify that no probes remain, even on failure.
- Compare the actual result with each prediction. Revise or discard contradicted hypotheses. Continue while another safe, available check could settle the question. If blocked, identify the smallest missing observation and how it would change the verdict.

## Calibrate the verdict

| Verdict | Evidence |
| --- | --- |
| Confirmed | A controlled comparison or direct trace establishes the mechanism and explains the observed failure. |
| Likely | Evidence favors one explanation, but a causal link or credible alternative remains open. |
| Unresolved | The available observations cannot distinguish the causes or support a specific explanation. |

Limit the verdict to the case the evidence covers. A local reproduction can confirm a defect while its role in a reported incident remains uncertain.

# Output

Return a concise diagnosis in chat.

- **Verdict** — Lead with the confidence level and the cause or the narrowest established fact.
- **Evidence** — Show the trigger, mechanism, and symptom. Cite the relevant code, trace events, or command results. Separate observed facts from inferences. Include the decisive comparison and which alternatives it rules out, if any.
- **Next step** — For a confirmed cause, suggest the smallest correction and a regression check that fails today and should pass afterward. Otherwise give the next discriminating check and its predicted outcomes. Label any workaround separately.
