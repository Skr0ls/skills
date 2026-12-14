"""Render a JSON decision round as a self-contained page or inline fragment."""

import argparse
import json
import sys
from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "plan.html"


def plain(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return escape(value.strip())


def render_item(item: object, seen: set[int]) -> str:
    if not isinstance(item, dict):
        raise ValueError("each item must be an object")

    number = item.get("id")
    if type(number) is not int or number < 1 or number in seen:
        raise ValueError("each id must be a unique positive integer")
    seen.add(number)

    proposal = plain(item.get("proposal"), "proposal")
    why = plain(item.get("why"), "why")
    alternatives = item.get("alternatives")
    if not isinstance(alternatives, list) or not 1 <= len(alternatives) <= 3:
        raise ValueError(f"item {number} needs one to three alternatives")

    buttons = "".join(
        f'<button type="button" aria-pressed="false" value="{number}{letter}">'
        f'<b>{number}{letter}</b><span>{plain(option, "alternative")}</span></button>'
        for letter, option in zip("ABC", alternatives)
    )
    return (
        f'<section><button type="button" value="{number}" aria-pressed="false" '
        f'aria-describedby="s{number}">{number}</button>'
        f'<details id="p{number}"><summary id="s{number}">{proposal}</summary>'
        f'<p>{why}</p>{buttons}</details></section>'
    )


def render(data: object, *, fragment: bool) -> str:
    if not isinstance(data, dict):
        raise ValueError("expected an object with title and items")
    title = plain(data.get("title"), "title")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a nonempty array")

    seen: set[int] = set()
    rows = "\n".join(render_item(item, seen) for item in items)
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    content = template.substitute(title=title, rows=rows)
    if fragment:
        return content

    return (
        '<!doctype html><html><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title><style>body{{color-scheme:light dark;background:Canvas;'
        'color:CanvasText;font:16px/1.5 system-ui;max-width:48rem;margin:auto;padding:1rem}'
        f'</style></head><body>{content}</body></html>'
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--fragment", action="store_true")
    args = parser.parse_args()

    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        html = render(data, fragment=args.fragment).encode("utf-8")
        with args.output.open("xb") as target:
            target.write(html)
        print(args.output.resolve())
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
