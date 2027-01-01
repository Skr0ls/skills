# Interactive event trace

Give the state **after** each event. Choose the `states` keys before writing the first step. Repeat exactly those keys on every step, even for inactive states (e.g. `"Retry": "Idle"`). Use one column for a single failure trace. Compare alternatives side by side at the same event. Never show mutually exclusive outcomes as consecutive steps. Include both `from` and `to` for a message, or omit both. Set `pause` at the risky step.

```json
{"title":"What does cancellation change?","steps":[{"event":"Cancel request 7","from":"Client","to":"Worker","states":{"Latest ID":"7","Active ID":"None"}},{"event":"Result 7 arrives","from":"Worker","to":"Client","states":{"Latest ID":"Shown","Active ID":"Ignored"},"pause":true}]}
```

Use the user's language for events, states, title, column names and `labels` (`previous`, `play`, `pause`, `next`, `step`, `speed`).

## Choose a destination

Run from the skill directory with Python 3.10+. Pipe UTF-8 JSON to the [playback renderer](../scripts/render_playback.py) or [interview viewer](../scripts/show_interview.py). Use one command per visual. Keep sensitive content out of the input.

- For inline playback, pipe the trace to `python3 -B scripts/render_playback.py --fragment`. Embed stdout once if chat runs JavaScript. Never use a fragment in a terminal. For an explicit standalone copy, replace `--fragment` with a new private HTML path outside the project. Both use the [player template](../assets/playback.html).
- For a local interview page, pipe the trace to `python3 -B scripts/show_interview.py --open`. Save the printed absolute path in the conversation. Show how to reopen it once. Check stderr even on success. If opening fails, provide the path and text without another launch.
- For later visuals in that local tab, pipe the new input to `python3 -B scripts/show_interview.py --update "<printed path>"`. Use only the exact path returned for this interview. Let the viewer validate the file without reading its HTML into context. If missing or changed, stay in text unless the user requests a fresh page. The [page helper](../scripts/browser_pages.py) replaces the previous visual. The [refresh script](../assets/refresh.html) checks on focus. Tell the user to switch back or reload if needed.
- If the user closed the tab and wants it back, run `python3 -B scripts/show_interview.py --reopen "<printed path>"` without stdin. Never guess whether a tab is open. If the file expired or was edited, leave it alone. Use text or start a fresh page on request.
- For headless delivery, pipe the input to `python3 -B scripts/show_interview.py --headless`. Return the printed absolute path without link schemes or transfer instructions. Each snapshot is independent. Never use `--update` or `--reopen` for it.

For static diagrams, prefer an existing trusted `mmdc`. If missing, install and verify it locally only when setup is authorized. If unavailable, fall back without interrupting the discussion.

For a static diagram, add `--mermaid` to `--open`, `--update` or `--headless` only with a trusted, permitted local `mmdc`. Use plain Mermaid you composed without links, directives, styles or markup. Supply this shape instead of steps.

```json
{"title":"Which path owns the result?","mermaid":"flowchart TD\n  Reply --> Current{Current request?}\n  Current -->|Yes| Display\n  Current -->|No| Discard","caption":"Only a reply for the current request changes the screen."}
```

Without a working local renderer, use the built-in player for event sequences or describe the branches in text. Successful interview renders expire unchanged managed interview pages older than seven days.
