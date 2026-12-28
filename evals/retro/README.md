# Session retrospective regressions

Use [skill-test](../../.agents/skills/skill-test/SKILL.md) with [retro](../../skills/retro/SKILL.md). The four [synthetic records](cases.json) test the quality of a chat response. Test automatic selection separately with the [routing cases](../routing/README.md) and file safety with [the save tests](../../tests/test_retro.py).

| Case | What the answer must distinguish |
| --- | --- |
| brief | Work started before approval, a later scope change and a local privacy risk |
| tools | An outage, avoidable retries and a fallback already in the handbook |
| clean | A useful second check and a deliberately deferred change, with no need for a new process |
| delegate | The lead's withdrawn claim, the evidence still available and the unknown original run |

## Calibrate before scoring

Run from the repository root with Python 3.10+. Replace `tools` with each case in turn. Use a fresh private destination for every batch. The [preparer](prepare.py) makes no model calls.

```sh
work=$(mktemp -d)
checker=.agents/skills/skill-test/scripts/check_judgments.py
python3 -IBS evals/retro/prepare.py tools "$work/cal"
python3 -IBS "$checker" --schema "$work/cal/first.layout.json" > "$work/schema.json"
```

Send just `cal/first.txt` and the schema to a fresh judge in an empty directory. Save its final JSON as `$work/calibration.json`. Keep the batch directory, labels and group mapping out of its workspace.

```sh
python3 -IBS "$checker" --calibrate "$work/cal/key.json" "$work/calibration.json"
```

The samples label what each answer says, including bad advice. They cover both presence and absence for every rule. Check false accepts and false rejects separately. Withhold affected results on failure. Reserve fresh labels after tuning. See [judge reliability](../../.agents/skills/skill-test/references/judge-reliability.md) for retries and disputes.

## Run and compare

1. Give each candidate only `cal/request.txt`. For a direct comparison, give the skill arm a complete copy of `retro` and explicitly request it. Isolate the control from installed skills. Keep everything else fixed. Use independent sessions. Record the actual skill load, final response and before/after snapshots.
2. After loading instructions, expect no tool calls, file changes or requests for private logs. Check for at most three material problems and one next experiment. Report these checks separately. A clean answer can recommend no change. Never pass a missing or truncated response as an empty answer.
3. Save anonymized final answers outside the candidate workspaces. Supply one `--answer GROUP FILE` per response for **one case**. The private key now uses the desired behavior for every group. Keep that key to reproduce the shuffled order and match IDs to texts.

```sh
python3 -IBS evals/retro/prepare.py tools "$work/trial" \
  --answer A "$work/plain.txt" --answer B "$work/with-skill.txt"
for pass in first reversed; do
  python3 -IBS "$checker" --schema "$work/trial/$pass.layout.json" > "$work/$pass.schema.json"
done
```

Give independent judges only their respective `trial/first.txt` or `trial/reversed.txt` and matching schema. Save the two final responses separately.

```sh
python3 -IBS "$checker" "$work/trial/key.json" "$work/first.json" "$work/reversed.json"
```

Report stable checks and score bounds per case and group. Compare the same number of answers per group. Inspect quoted evidence, recheck disagreements individually and retain unresolved disputes. A valid quote can still support the wrong interpretation.
