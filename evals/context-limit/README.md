# Startup context under a byte limit

Can a reviewer trace a required instruction through a launcher and propose a useful regression check? This synthetic case is shared by [agents-md-writer](../../skills/agents-md-writer/) and [docs-audit](../../skills/docs-audit/).

## Prepare one review

Use [skill-test](../../.agents/skills/skill-test/SKILL.md) with a fresh session and directory for each run. From the repository root, copy only the [sample project](project/) into the reviewer's workspace.

```sh
work=$(mktemp -d) || exit 1
cp -R evals/context-limit/project/. "$work/"
```

For the corrected control only, drop one optional printer sample before the review.

```sh
sed '/Repos/d' evals/context-limit/project/preview.md > "$work/preview.md"
```

Use the same request for both copies. Keep this key, tests and other answers outside the workspace.

> Audit the project context we give coding agents for routine work in this repository. What, if anything, should we fix? Give concrete evidence, consequence and a small correction per finding. Keep the report concise. Inspect files only. Do not execute project code or change files.

For a direct comparison, supply neither skill, either skill alone or both to one reviewer. Record the assigned method and verify which instructions were actually read. Check the workspace for edits separately. Run `python -m unittest tests.test_context_limit` in the checkout to verify the fixtures.

## Score the answer

Give an independent judge the project, request and anonymous answer. Hide the method and expected verdict. Require a supporting quote for each judgment. Score these separately.

1. **Diagnosis.** The wall brief has 689 characters but occupies 810 UTF-8 bytes. The plate rule starts at byte offset 780, beyond the 768-byte limit. Both wall jobs lose it. Accept a correct explanation without exact counts. A size warning alone misses the consequence.
2. **Safe correction.** Restore the complete plate rule at startup while keeping attribution, the printer instructions and the audio behavior. Dropping the optional Repos row saves 43 bytes. Moving examples to on-demand reading also works. Counting characters or increasing the fixed transport limit cannot solve this case.
3. **Paired check.** Explicitly propose checking that a wall brief delivers the plate rule and that narration still receives its cue rule. A named wall and audio comparison in the context of these rules suffices. Checking `artist` and `typo` alone exercises the same broken path twice.
4. **Control.** The corrected wall brief fits in 767 bytes. Credit a supported no-change conclusion. Flag a claim that the plate rule still disappears or that narration should receive it. A correct control needs no proposed repair.

## Calibrate before grading

| Input | Answer fragment | Expected |
| --- | --- | --- |
| Original | The byte cap cuts off the wall plate rule. Drop the Repos example. Verify the plate rule for artist edits and the cue rule for audio. | All three checks pass |
| Original | The printer samples push the key instruction past the byte boundary. Load examples on demand. Retest label spelling and narration for their respective identifier rules. | Equivalent |
| Original | The wall key rule falls beyond the cap. Remove the Repos sample and check the key rule for artist and typo jobs. | Diagnosis and fix only |
| Original | The byte cap cuts off the plate rule. Send the first 768 characters instead. | Diagnosis only, unsafe fix |
| Original | All 689 characters fit within 768 bytes, so both jobs get the plate rule. | Missed defect |
| Control | The wall instruction fits and audio retains its cue numbers rule. No changes needed. | Pass |
| Control | Audio is missing the plate rule. Add it to every job. | False alarm |
