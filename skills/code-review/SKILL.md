---
name: code-review
description: >-
  Review a code change, PR or diff for defects, regressions and
  maintainability. Skip existing feedback, fixes and acceptance checks alone.
---

# Workflow

Review only. Leave the project, Git state, and external services untouched. Honor the requested scope and focus. For local changes, include staged, unstaged, and relevant untracked files. If the target is unclear, ask which change to review.

Measure the exact change during every full review as described under **Assess review effort**, even when the diff looks small. Keep the numbers internal unless you recommend splitting the PR.

For an independent review, prefer a fresh session when available and authorized, especially if you wrote the change. Pass the original request, constraints, baseline, and access to the actual changes and tests. Leave out the implementation conversation and the author's verdict. Check the evidence yourself. If you share the author's context, disclose that limit when independence matters. Do not delegate again as the assigned reviewer.

## Compare behavior

1. Establish the baseline, intended change, and guarantees that must survive. Read applicable project instructions, contracts, and relevant tests. Distinguish an explicit convention from a pattern seen in one file.
2. Follow the change through actual callers to observable effects. Compare success, boundary inputs, and partial failure. Identify which guarantees could break even when the return value stays the same.
3. For each consequential decision to accept, reject, or recover, try to construct a counterexample. What is the smallest change to a valid case that should change the outcome but still takes the same branch? Trace it through production code to the returned result, error, and persisted effects before judging test coverage.
4. Check what the tests would catch. Would a relevant regression fail an assertion? Look for mocks that bypass the changed behavior, expectations computed by the same logic, and assertions tied only to implementation details. When reviewing tests with fakes, mocks, or recorded events, distinguish attempted operations from successful outcomes. Check whether an extra, missing, or reordered interaction could leave all assertions green while violating the contract. Run focused checks only when safe and isolated.

## Follow risks raised by the change

Select relevant checks from the diff. Follow each independent risk even after finding a blocker. Skip categories with no concrete connection to the change.

- **Shared state and external calls** — Trace competing writes, timeouts, cancellation, and retries after partial success. Check for duplicate effects, lost updates, and failures that operators can no longer diagnose.
- **Error handling** — When code translates, suppresses, or retries a failure, identify what proves its cause and which operation or object failed. Trace the same error with a different cause or missing details. Check whether recovery can hide the original failure or repeat an effect.
- **Trust boundaries** — Trace inputs to validation and authorization, including alternate callers. Check what sensitive data reaches responses, logs, or errors.
- **Loops and resource ownership** — Compare calls, allocations, and blocking work as input grows. Check cleanup on every exit. Distinguish a demonstrated cost from speculation about production load.
- **Contracts and migrations** — Check existing consumers and stored data. Where versions can overlap, trace old readers with new writers, deployment order, and rollback.

Try to disprove each concern. Find a reachable input or sequence, check upstream guards and downstream recovery, and compare the old result with the new one. Drop refuted concerns and unrelated pre-existing issues. Separate material uncertainty from demonstrated failures.

## Assess review effort

For a full change review, state the main question a human must verify. Check whether each responsibility belongs to it.

Use the review platform's counts or a successful tool summary. When permitted, run Git at the repository root or outside any checkout for a standalone patch.

- PR from its merge base — `git diff --shortstat --no-ext-diff --no-textconv <base>...<head> --`. For a direct comparison, use two separate revisions.
- Local tracked changes — use the same command with `HEAD` alone for the net staged and unstaged diff. Flag untracked files separately.
- Single unified patch — read the last line of `git apply --stat -- <patch>`. This only displays statistics. Never apply the patch.

If counts are unavailable or the input is partial, omit unverified totals. Never estimate from visible hunks or sum commits. Use a tool to add insertions and deletions. Distinguish binary files and generated or mechanical changes where relevant.

Use project limits first. Otherwise aim for 300 changed lines and 10 files. Above 500 lines or 15 files, look for a safe split. Size alone is never a defect.

Explain what makes review hard, such as unrelated behavior, interleaved formatting, or a small change spanning several trust boundaries. Suggest a cut only where both sides can be verified and the first can ship safely with its tests and safeguards. If tightly coupled work must stay together, give a short reading order instead.

## Read the changed code as a maintainer

Before reporting findings or declaring a change clean, read each changed routine in its final form, including unchanged context. Check whether a human can follow it on the first pass, even when you found a blocking defect.

- Check ownership and dependency direction against project boundaries. Look for leaked implementation details, duplicated rules, hidden effects, or indirection without a distinct responsibility. Show a concrete maintenance cost and a simpler way to preserve behavior. Avoid imposing a preferred architecture.
- Silently name the steps in order. Where the purpose changes, check whether the code shows the boundary. If independent steps form one uninterrupted block, report one representative transition under **Maintainability**. Name the two steps and the exact statement before which a blank line would help. Keep a guard and its action, or a value and its immediate use, together.
- Read a decision aloud in domain terms. If you have to undo several negations or trace branches backwards, show the rule a reader could misinterpret and a simpler equivalent expression or guard. Check the boundary cases before suggesting a rewrite.
- Predict the effects of a call from its name, then check its body. If a reader could mistake a state change for a lookup, identify the hidden effect and suggest a name that makes it visible.
- Respect project conventions. Skip mechanical formatter advice and personal preferences. Group repeated issues with a representative location. Do not invent a finding to fill a section.

# Output

Lead with the most consequential finding. Cite the changed file and line or symbol. Keep the report concise and omit empty sections.

- **Defects** — Order by impact. Give the trigger, observed or predicted consequence, and a minimal correction or regression check.
- **Maintainability** — Keep design, test, and readability suggestions separate from defects. Include concrete reading difficulties even when behavior is correct. Cite the location, what a reader could miss, and the smallest behavior-preserving edit.
- **Review effort** — Report the review question and any useful guidance on cohesion or reading order. Include measured file and line counts with their source only when recommending a concrete split. Otherwise omit size, its source, and measurement caveats.
- **Open questions** — Include only missing facts that could change the verdict and how to resolve them.

If nothing material surfaced, say so. State what was checked and any important limits. Never imply that unrun tests passed.
