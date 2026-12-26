"""Render a local event trace. Bundled identically with both standalone skills."""

import argparse
import json
import secrets
import sys
from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "playback.html"


def text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return escape(value.strip())


def playback(data: object, codes: list[str] | None = None) -> str:
    if not isinstance(data, dict):
        raise ValueError("playback must be an object")
    title = text(data.get("title"), "title")
    steps = data.get("steps")
    if not isinstance(steps, list) or len(steps) < 2:
        raise ValueError("playback needs at least two steps")

    frames = []
    for index, step in enumerate(steps, 1):
        if not isinstance(step, dict):
            raise ValueError(f"step {index} must be an object")
        states = step.get("states")
        if not isinstance(states, dict) or not states:
            raise ValueError(f"step {index} needs named states")
        if codes is None:
            codes = list(states)
        if set(states) != set(codes):
            raise ValueError(f"step {index} needs states for exactly {', '.join(codes)}")

        pause = step.get("pause", False)
        if not isinstance(pause, bool):
            raise ValueError(f"step {index} pause must be a boolean")
        event = text(step.get("event"), "event")
        route = ""
        if "from" in step or "to" in step:
            sender = text(step.get("from"), "from")
            receiver = text(step.get("to"), "to")
            route = f'<div class="route">{sender}<i aria-hidden="true"></i>→ {receiver}</div>'

        cards = "".join(
            f'<div><strong>{text(code, "state name")}</strong>{text(states[code], "state")}</div>'
            for code in codes
        )
        frames.append(
            f'<li data-pause="{int(pause)}"><div>{index} / {len(steps)} · {event}</div>'
            f'{route}<div class="states">{cards}</div></li>'
        )

    labels = data.get("labels", {})
    if not isinstance(labels, dict):
        raise ValueError("playback labels must be an object")
    controls = {
        key: text(labels.get(key, key.capitalize()), key)
        for key in ("previous", "play", "pause", "next", "step", "speed")
    }
    return Template(TEMPLATE.read_text(encoding="utf-8")).substitute(
        controls, uid="trace-" + secrets.token_hex(8), title=title,
        frames="".join(frames), total=len(steps),
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--fragment", action="store_true", help="print inline HTML")
    parser.add_argument("output", nargs="?", type=Path, help="new standalone HTML file")
    args = parser.parse_args()
    if args.fragment == bool(args.output):
        parser.error("choose --fragment or a new HTML path")

    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        content = playback(data)
        if args.fragment:
            sys.stdout.buffer.write(content.encode("utf-8"))
            return

        if args.output.suffix.lower() not in {".html", ".htm"}:
            parser.error("expected an HTML path")
        page = (
            '<!doctype html><meta charset="utf-8"><meta name="color-scheme" content="light dark">'
            '<meta name="viewport" content="width=device-width, initial-scale=1">'
            f'<title>{text(data["title"], "title")}</title>{content}'
        )
        with args.output.open("x", encoding="utf-8") as file:
            file.write(page)
        print(args.output.resolve())
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
