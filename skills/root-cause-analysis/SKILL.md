---
name: root-cause-analysis
description: >-
  Trace an observed failure to its cause and test competing explanations.
  Use when asked why a check fails intermittently, what caused a regression,
  or how an incident occurred. Skip requests to only run checks, verify
  requirements, review code for potential defects, or apply a known fix.
---

# Workflow

Keep the investigation read-only. Use isolated, disposable inputs for safe local checks. Leave project files, Git state, and external systems unchanged. Never replay a live operation or expose sensitive data in a reproducer.

## Locate the failure

1. Establish what happened, what should have happened, and the basis for that expectation. Identify the affected input, version, environment, and prior state where relevant. If the symptom is unclear, ask for one concrete failing example.
2. Reproduce the smallest failing case and compare it with a working case when safe. Preserve the conditions that matter, including request order and timing. If reproduction is impractical, use existing traces or artifacts. A successful rerun alone cannot rule out an intermittent fault.
3. Follow the affected operation across boundaries. Match events by request, run, or artifact identity. Find the earliest supported divergence from expected behavior and trace how it produced the visible symptom. Mark gaps where the evidence stops.

## Test the explanation

- Compare plausible causes against the observations, including evidence that contradicts the leading one. A recent change, nearby log entry, or final exception alone cannot establish cause.
- Choose the cheapest check for which the leading explanations predict different results. State those predictions before running it. Vary one condition at a time where possible, or inspect a trace that distinguishes the paths.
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
