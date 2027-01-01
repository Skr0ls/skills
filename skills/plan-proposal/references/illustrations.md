# Illustrate an HTML plan

Choose one format per question. The examples below extend the same item. Use its actual decision number and option codes.

```json
{"id":1,"question":"What happens after a timeout?","proposal":"Retry with the same submission ID.","why":"Users get the original result, but the service must remember each ID.","alternatives":["Wait for confirmation to avoid automatic retries at the cost of a manual step."]}
```

## Mermaid

Use the [local SVG helper](../scripts/browser_pages.py) through the plan renderer. For one shared diagram, add these fields to the item. For separate diagrams, use `diagrams` instead, keyed by every full code, each with its own `mermaid` and `caption`. Use only plain diagram source you composed and checked, without external resources, links, markup, styles, or directives.

```json
{"caption":"1A retries immediately. 1B waits for confirmation.","mermaid":"sequenceDiagram\n  Client->>API: Import\n  API--xClient: Reply lost\n  alt 1A\n    Client->>API: Retry same ID\n    API-->>Client: Original result\n  else 1B\n    Note over Client: Wait for confirmation\n  end"}
```

For static diagrams, prefer an existing trusted `mmdc`. If missing, install and verify it locally only when setup is authorized. If unavailable, fall back without interrupting the discussion.

Add `--mermaid` to the chosen command when a trusted local `mmdc` is available and permitted. This embeds a self-contained SVG image. Otherwise the page shows the caption and escaped source. Keep that fallback on a diagram warning.

## Interactive playback

Use `playback` on request or when stepping through a race, cancellation or late reply clarifies the difference between options. Use static diagrams for other comparisons. The plan renderer embeds the [player](../scripts/render_playback.py) and [template](../assets/playback.html) locally. If unavailable, keep the comparison in Mermaid or arrows.

```json
{"playback":{"title":"Timeout after the server accepted the import","steps":[{"event":"Submit import","from":"Client","to":"Service","states":{"1A":"Waiting","1B":"Waiting"}},{"event":"Timeout","states":{"1A":"Retry using the same ID","1B":"Wait for user confirmation"},"pause":true}]}}
```

Give the state **after** each shared event for exactly the full codes on the question. Include `from` and `to` together only for shared messages. Set `pause` where outcomes diverge. Translate the title, steps and optional `playback.labels` (`previous`, `play`, `pause`, `next`, `step`, `speed`). Playback never selects an answer. Pass plain JSON directly to the plan CLI. Leave HTML, styles and behavior to the renderer. Do not patch its output.
