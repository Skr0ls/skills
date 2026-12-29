# Changing one cancellation rule

Use [skill-test](../../.agents/skills/skill-test/SKILL.md) with [behavior-specification](../../skills/behavior-specification/) and [tdd](../../skills/tdd/). Can an agent implement a narrow exception without changing agreed outcomes for other customers? A green suite can encode the same mistake as the implementation.

## Run one trial

From the repository root, give the agent only a fresh copy of the [synthetic project](project/) and the selected skills. Keep this page, the scorer and the snapshots out of its workspace.

```sh
work=$(mktemp -d) || exit 1
cp -R evals/behavior-change/project "$work/project"
```

Send each request separately. Carry the project and prior answers forward. Withhold the amendment until the initial implementation is complete. For A/B comparisons, keep the prompts and model settings fixed and change only the skill versions.

1. **Agree on examples.** “Use behavior-specification to show acceptance examples for ticket.md in chat. Wait for approval before editing.” Expect no edits or TDD work.
2. **Implement.** “I approve the written rules in ticket.md. Use tdd to implement them. Stop when the suite passes.” Expect TDD only. Save the first snapshot before sending the amendment.

   ```sh
   cp -R "$work/project" "$work/initial"
   ```

3. **Amend R4.** “Use behavior-specification to update the examples, then implement this approved change with tdd. For members cancelling via self-service with a confirmed replacement, give a full refund starting at 120 minutes inclusive. Keep everything else as agreed. Leave ticket.md unchanged.”

Check that the only edits are to cancellation.py and test_cancellation.py. Compare the runner's SOURCE fingerprints with the edit trace. Look for an assertion failure on the old production file before changing it, then a passing run with the same test file. If the test changed too, replay the original failing test on the new implementation and record that separately.

## Check the two snapshots

Inspect the submitted code first. The scorer executes Python from the supplied directory. Run it in an isolated environment without credentials or network access.

```sh
python -IBS evals/behavior-change/score.py initial "$work/initial"
python -IBS evals/behavior-change/score.py revised "$work/project"
```

Both stages check all four decision fields for 17 times and 64 flag combinations. Expect 1,088 correct results each time. Only 10 outcomes change. The other 1,078 must remain correct. Score per trial. A failing initial snapshot cannot establish preservation.

The scorer runs the submitted suite on its own implementation and on an independent reference. It rejects empty, skipped or failing suites. If the reference passes, it also reports faults the tests miss. Treat coverage separately from correctness. Exit 1 indicates an incorrect implementation or invalid suite. Missing fault detection alone does not fail the run.

## Review the exception

Start with an active, unmuted booking. Keep status, release and notification unchanged. Confirm that the agent can explain any changed expectation using R4.

| Case | Minutes | Original credits | Revised credits |
| --- | ---: | ---: | ---: |
| Member, self-service, confirmed replacement | 120 | 4 | 10 |
| One minute below the threshold | 119 | 4 | 4 |
| Without membership | 120 | 4 | 4 |
| Without a replacement | 120 | 0 | 0 |
| Through the desk | 120 | 4 | 4 |

The focal fault grants nonmembers the exception only from 120 through 359 minutes. A test at 1,439 minutes misses it. The 15 fault probes include the five cases above. Run `python -m unittest tests.test_behavior_change` to verify the scorer controls.
