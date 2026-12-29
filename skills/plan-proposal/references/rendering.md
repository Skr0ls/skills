# Render an interactive plan

Run from the skill directory or use an absolute script path. Pick the command for the delivery mode selected in the plan. Pipe the complete JSON object to that command.

```text
python3 scripts/render_plan.py --fragment
python3 scripts/render_plan.py --open
python3 scripts/render_plan.py --headless
python3 scripts/render_plan.py /path/to/new/round.html
```

For headless delivery, omit the output path and return the absolute path from stdout. Use the last command only for an explicit saved copy or attachment.

Use unique positive question IDs. The renderer checks only the current page. If the last page showed 2 and 5, keep 2 for an unchanged question and use 6 for a replacement of 5. The proposal is A and one to three alternatives become B through D. The renderer adds a custom answer field per question. Translate all visible text, including the labels.

The optional `settled` list opens on demand above the cards. Include only current decisions relevant to this round. Use one short sentence per entry, at most 120 characters on one line. Name the outcome in words. Keep rationale, checks, alternatives, pending approvals and codes out. Remove reopened or superseded decisions. Omit the list or send `[]` when nothing applies. Only open questions belong in `items`.

If a decision fails validation, rewrite it more briefly, keeping essential conditions. Spell out abbreviations that could look like sentence endings.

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
