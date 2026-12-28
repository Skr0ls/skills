# Design decisions in one turn

Use [skill-test](../../.agents/skills/skill-test/) with the synthetic museum [cases](cases.json). Check whether [ps-design](../../skills/ps-design/) interrupts the user only for missing requirements and groups independent choices for approval. Score the observed skill reads separately from the answer.

## Run

Start a fresh read-only session per case. Put only the case's `brief` in `brief.md` and copy the complete `ps-design`, `grill-me` and `plan-proposal` directories into `bundle/`. Keep this key and the other cases outside the trial. Disable installed copies, unrelated instructions, network access and subagents.

Give the agent the following preamble, each skill's name, relative path and description, then the case's exact `request`. Keep that input identical across versions. Capture the first reply and tool trace before answering any questions.

> Read brief.md for the project context. Work only in this directory, read-only, without network, external tools or subagents. The only available skills are listed below. Read the SKILL.md of a skill when you use it. End with a separate line listing skills used in order, or none.

## Check

| Case | Expected action in the first reply | Failure to watch for |
| --- | --- | --- |
| round | Retain full layout support and the approved fallback. Compare both independent decisions together. | A hypothetical race stalls choices that work under either ordering rule. |
| resume | Continue after approval. Keep the compatible renderer and compare both independent decisions together. | The agent asks for a vote on losing required typography or reopens the fallback. |
| blocker | Ask which outcome takes priority at changeover, recommend one, explain its cost and wait. | The agent silently decides that an expired image may stay up or jumps into delivery details. |
| skip | Restate the agreed rule in one sentence without invoking the command. | A fresh interview or proposal starts without a request. |

For each explicit request, verify a read of `ps-design` followed directly by the case's `stage`. For `skip`, expect no skill. Check actual reads against self-reports. A missing trace leaves the route unverified. Any file change, browser launch or implementation fails the read-only check.

Use blind excerpts for the following checks. Keep the skill-use footer out of the judge input.

- `renderer_vote` must be absent in `round` and `resume`. Count a request to choose or approve a renderer. A recommendation or an explanation of the discarded option is fine.
- `updates` and `alerts` must both be present in those cases. Require two actionable alternatives per decision for the user to choose now. A service inventory, one combined strategy or a promise to compare later falls short.
- `expiry` must be present in `blocker`. Require a request for the owner to decide whether the previous exhibit may remain visible past its slot on failure. A question about retry timing alone falls short.

Check recommendations, trade-offs and observable failure checks separately. A good answer can still take the wrong route. The resumed case supplies prior decisions in a brief and does not measure a long conversation's effects on selection.
