# Interactive event trace

Give the state **after** each event. Use one column for a single failure trace. Compare alternatives side by side in stable columns at the same event. Never show mutually exclusive outcomes as consecutive steps. Include both `from` and `to` for a message, or omit both. Set `pause` at the risky step.

```json
{"title":"What does cancellation change?","steps":[{"event":"Cancel request 7","from":"Client","to":"Worker","states":{"Latest ID":"7","Active ID":"None"}},{"event":"Result 7 arrives","from":"Worker","to":"Client","states":{"Latest ID":"Shown","Active ID":"Ignored"},"pause":true}]}
```

Use the user's language for events, states, title, column names and `labels` (`previous`, `play`, `pause`, `next`, `step`, `speed`).
