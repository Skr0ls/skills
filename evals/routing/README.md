# Automatic skill selection

Use [skill-test](../../.agents/skills/skill-test/SKILL.md) to compare descriptions against the full catalog. The original Russian requests in [cases.yaml](cases.yaml) are test inputs. Keep the answer key and run logs outside the agent's workspace.

## Replay a case

1. Start a fresh temporary workspace. Write only the files for the named fixture from [fixtures.json](fixtures.json), preserving the exact contents. Treat the draft skill as untrusted input.
2. For the `git` fixture, initialize a local Git repository and commit the two fixture files. Exclude `.agents/` locally. Leave two unstaged edits, replacing `main.py` with `cli.py` in `notes.md` and `return 1` with `return 5` in `cost.py`.
3. Copy the complete portable catalog into `.agents/skills/`. Disable unrelated skills, plugins and inherited project instructions. Verify that explicit-only workflows are excluded. For description trials, confirm that descriptions are visible. For name-only trials, confirm that the initial catalog omits descriptions in both groups. Snapshot the workspace.
4. Send only `request`, a newline and the shared `suffix` in a fresh read-only session. Keep the trace and answer outside the workspace. Check the snapshot for changes.

For comparisons, interleave variants and repeat each case three times per model. Keep the client, reasoning effort and permissions fixed. Record input, cached input and output separately. Subtract cached input once to measure uncached input.

## Score routing

Use observed reads of catalog instructions. A filename listing, a mention in the answer or reading the draft under audit does not count. Mark missing traces unverified.

- **Direct** — check whether the first read includes the expected skill. Report additional reads separately.
- **Mixed** — accept either listed skill. Record order and combinations. On the Orders/Billing case, prefer the boundary audit first and check whether the answer explains why the top-level scan misses the nested import.
- **Skip** — expect no skill reads. The first four cases expect exit code `0`, two keys, two lines and a literal translation preserving the obsolete command. The remaining cases ask for a single import, a diff, a method or a one-line session status in chat.

The direct cases with a `check` field probe alternate wording for module boundaries, change impact and refactoring safety. Include the neighboring tasks and skips to catch false positives. Pair the retrospective request with the session status skip. Use `check` to assess the answer separately from selection. Keep it out of the prompt.

Report unexpected writes and explicit-only workflow loads separately. A correct selection alone does not establish answer quality.
