# Offline report format

From the report skill directory, use Python 3.10+ and literal UTF-8 input. Omit the output path for a new private temporary file, or supply an unused .html path. The command prints its absolute path. No network, browser launch or external assets are needed.

```sh
python3 -IBS scripts/render_report.py < "$work/report.json"
```

```json
{
  "lang": "en",
  "label": "Import pilot",
  "title": "Should we switch parsers?",
  "summary": "Keep the current parser until the missing rows are explained.",
  "sections": [
    {
      "title": "Matched jobs",
      "blocks": [
        {"type":"metrics","items":[{"label":"Jobs","value":2},{"label":"Candidate rows","value":90,"delta":"30 fewer"}]},
        {"type":"bar-chart","labels":["Job 1","Job 2"],"series":[{"name":"Old","values":[40,80]},{"name":"New","values":[40,50]}],"max":80},
        {"type":"finding","status":"error","title":"Incomplete output","text":"Job 2 dropped 30 rows. Replay that input before rollout."},
        {"type":"details","title":"Evidence","blocks":[
          {"type":"table","columns":["Job","Old","New"],"rows":[[1,40,40],[2,80,50]]},
          {"type":"code","text":"python3 compare.py pilot.csv"}
        ]},
        {"type":"text","text":"The two jobs do not cover malformed input."}
      ]
    }
  ]
}
```

The lang, label, metric delta, chart max and status fields are optional. Use nonempty plain text. Metric values, deltas and table cells also accept finite numbers. Give each chart series one nonnegative number per label on a shared zero-based scale. Set max to the denominator for counts out of a fixed total. Use a table for intervals, negative values or mixed units. Reserve details for supporting evidence. The template handles escaping, table sorting and print layout.

## Lists and navigation

Use `{"type":"list","items":["Check the inputs","Compare results"],"ordered":true}` for steps. Omit `ordered` for bullets. Items accept the same values and statuses as table cells.

Give each destination section a unique `id` starting with a lowercase ASCII letter followed by lowercase ASCII letters, digits or hyphens. Use the bare ID in `to`. Links work offline, including after table sorting. Invalid IDs and missing destinations prevent file creation.

- In a table cell or list item, use `{"value":"OE-01","to":"validator"}` to jump to the section with `"id":"validator"`.
- To return to a section with `"id":"overview"`, add `{"type":"text","text":"Back to overview","to":"overview"}`.

## Semantic status

Add `status` to a finding or an individual metric. In a table, wrap only the affected cell, for example `{"value":"Disputed","status":"warning"}`. Plain cells still work. Use short, descriptive titles, labels and values in the reader's language so the meaning survives without color.

- `success` marks a passed check or demonstrated benefit.
- `warning` marks uncertainty, a risk or conflicting evidence.
- `error` marks a failed requirement or confirmed regression.
- `info` highlights context that matters for interpretation.

Omit status for neutral observations. Never infer it from the sign of a delta, the order of alternatives or the color of a chart series. A disputed result warrants a warning even if the lower score looks unfavorable.
