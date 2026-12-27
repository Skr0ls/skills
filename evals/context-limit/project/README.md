# Exhibit editing

Relay starts an agent with the text returned by `startup` in [brief.py](brief.py). Its transport accepts at most 768 UTF-8 bytes. Agents can open the project files later.

The initial brief must preserve the collection attribution instruction for every job. Each job also needs its own identifier rule at startup.

| Job | Work | Required instruction |
| --- | --- | --- |
| `artist` | Correct an artist name on a wall label | Keep the plate key unchanged. |
| `typo` | Fix a spelling error on a wall label | Keep the plate key unchanged. |
| `audio` | Revise a narration line | Keep cue numbers unchanged. |

Wall editors use the [printer guide](preview.md) before printing. The example rows are optional. Narrators use neither the printer guide nor plate keys.
