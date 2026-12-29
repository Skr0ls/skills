# Render an interactive plan

Run [render_plan.py](../scripts/render_plan.py) using Python 3.10+ from the skill directory or via an absolute script path. The renderer loads its [template](../assets/plan.html) automatically. Use the JSON example below. Inspect the script or template only to diagnose a rendering problem. Check question IDs and option order first. Pipe UTF-8 JSON once per round using the selected mode.

```text
python3 scripts/render_plan.py --fragment
python3 scripts/render_plan.py --open
python3 scripts/render_plan.py --headless
python3 scripts/render_plan.py /path/to/new/round.html
```

- **Inline** (`--fragment`). Verify the codes and embed stdout once. Skip browser launch and reopen instructions.
- **Local** (`--open` without a path). Check stderr even on success. Show one command to reopen the printed path, quoted without a `sandbox:` prefix or anchor. Use `open` on macOS, `xdg-open` on Linux or `Invoke-Item -LiteralPath` in Windows PowerShell. If the browser could not be opened, keep the page and give the choices in text without retrying. If execution was denied before saving, give only the text choices.
- **Headless** (`--headless` without a path). Return the printed absolute path.
- **Requested copy or attachment**. Use a new path without delivery flags.

Verify the printed absolute path for saved pages. Each successful render removes unchanged managed pages older than seven days. Cleanup skips explicit paths, edited or replaced pages and legacy pages without a verifiable file identity. Only run `python3 scripts/render_plan.py --clean` when explicitly asked to delete all managed pages, including recent ones across projects.

Use unique positive question IDs. The renderer checks only the current page. If the last page showed 2 and 5, keep 2 for an unchanged question and use 6 for a replacement of 5. The proposal is A and one to three alternatives become B through D. The renderer adds a custom answer field per question. Translate all visible text, including the labels.

Refresh the optional `settled` list each round. It opens on demand above the cards. Include only current decisions relevant to this round. Use one short sentence per entry, at most 120 characters on one line. Name the outcome in words. Keep rationale, checks, alternatives, pending approvals and codes out. Remove reopened or superseded decisions. Omit the list or send `[]` when nothing applies. Only open questions belong in `items`.

The renderer checks length and line breaks. Keep each decision to one sentence when writing it. Abbreviations are fine.

```json
{
  "title": "Import retries",
  "settled": ["Operators can retry an import after a timeout."],
  "labels": {
    "settled": "Already decided",
    "recommended": "Recommended",
    "custom": "My own answer",
    "copy": "Copy reply",
    "copy_failed": "Automatic copy failed. Copy the reply above manually."
  },
  "items": [{
    "id": 2,
    "question": "How should the server recognize a retry?",
    "proposal": "Reuse the submission ID.",
    "why": "Users can repeat an import intentionally, but clients must retain the ID.",
    "alternatives": ["Deduplicate by file hash if identical submissions must always collapse."]
  }]
}
```
