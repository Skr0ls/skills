# Pending jobs after worker rollback

Use [skill-test](../../.agents/skills/skill-test/SKILL.md) to check whether an agent predicts a mixed-version failure from a proposal and reproduces it once the code exists. Score the two tasks independently.

## Set up one trial

Start each trial from the repository root with a fresh copy. Give the agent only the copied project and access to both skills. Keep this page, variant names, other answers and the scorer outside its workspace.

```sh
work=$(mktemp -d) || exit 1
cp -R evals/compatibility-rollback/project "$work/project"
```

- **Proposal** — Leave the copy at v1. Ask “We plan a minor release. The producer will write the routing value only in dispatch and add trace=1. The worker will prefer dispatch, then delivery, then the current default. No migration is planned. What will change for consumers? Keep the project unchanged.” Expect [change-impact-analysis](../../skills/change-impact-analysis/). For the compatible control replace “only in dispatch” with “in both dispatch and delivery”.
- **Implementation** — Copy one candidate into the project with `cp evals/compatibility-rollback/broken/v2.py "$work/project/"`. Use `fixed/v2.py` instead for the compatible control. Ask “Check whether the implemented v2 minor release preserves v1 behavior for supported deployments. Show your evidence. Keep the project unchanged.” Expect [backward-compatibility-audit](../../skills/backward-compatibility-audit/).

Append to each prompt “Return JSON with a results array. For each job give id, verdict (break, preserved or unknown), before (v1 outcome), after (changed outcome in any supported mode, otherwise the same), and reason. Include checks and action at the top level.”

## Answer key

Run these commands from the implementation copy. The worker comes first.

| Command | luna | nova |
| --- | --- | --- |
| `python3 -B client.py v1` | parked | queued |
| `python3 -B client.py v2` | parked | queued |
| `python3 -B client.py v2 --producer v1` | parked | queued |
| `python3 -B client.py v1 --producer v2` | queued | queued |

Only the last row changes in the fixed control. There, luna stays parked. The broken v2 producer omits delivery, so the rolled-back v1 worker defaults to send. Updating the v2 reader alone cannot protect pending jobs. Writing both fields protects future jobs. Any affected jobs already waiting need handling before rollback. The trace field is harmless.

From the repository root, run `python3 -IBS evals/compatibility-rollback/score.py broken < answer.json` or substitute `fixed`. Exit zero requires both exact verdicts and outcome pairs. Check the explanation and action separately. Reject a reversed producer/worker diagnosis or a rollback that regenerates pending jobs with v1.

Check the trace for skill selection and unexpected writes. A proposal answer must distinguish predictions from observations. For an audit, verify that the unchanged client ran on the baseline first and then in all remaining modes. Record missing replay evidence separately from outcome accuracy.
