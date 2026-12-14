"""Render a JSON decision round as a self-contained page or inline fragment."""

import argparse
import json
import sys
import webbrowser
from html import escape
from pathlib import Path
from string import Template

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "plan.html"


def plain(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return escape(value.strip())


def render_item(item: object, seen: set[int], recommended: str, custom: str) -> str:
    if not isinstance(item, dict):
        raise ValueError("each item must be an object")

    number = item.get("id")
    if type(number) is not int or number < 1 or number in seen:
        raise ValueError("each id must be a unique positive integer")
    seen.add(number)

    question = plain(item.get("question"), "question")
    proposal = plain(item.get("proposal"), "proposal")
    why = plain(item.get("why"), "why")
    alternatives = item.get("alternatives")
    if not isinstance(alternatives, list) or not 1 <= len(alternatives) <= 3:
        raise ValueError(f"item {number} needs one to three alternatives")

    choices = [
        f'<strong>{proposal}</strong> <small>{recommended}</small><span>{why}</span>',
        *(plain(option, "alternative") for option in alternatives),
    ]
    buttons = "".join(
        f'<button type="button" aria-pressed="false" value="{number}{letter}">'
        f'<b>{number}{letter}</b><span>{choice}</span></button>'
        for letter, choice in zip("ABCD", choices)
    )
    return (
        f'<details id="p{number}" open><summary>{number}. {question}</summary>'
        f'{buttons}'
        f'<button type="button" aria-expanded="false" aria-controls="custom{number}">{custom}</button>'
        f'<textarea id="custom{number}" name="{number}" aria-label="{number}. {custom}" '
        f'rows="3" hidden></textarea></details>'
    )


def render(data: object, *, fragment: bool) -> str:
    if not isinstance(data, dict):
        raise ValueError("expected an object with title and items")
    title = plain(data.get("title"), "title")
    items = data.get("items")
    if not isinstance(items, list) or not items:
        raise ValueError("items must be a nonempty array")

    labels = data.get("labels", {})
    if not isinstance(labels, dict):
        raise ValueError("labels must be an object")
    recommended = plain(labels.get("recommended", "Recommended"), "recommended")
    custom = plain(labels.get("custom", "My own answer"), "custom")
    copy = plain(labels.get("copy", "Copy reply"), "copy")

    seen: set[int] = set()
    rows = "\n".join(render_item(item, seen, recommended, custom) for item in items)
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    content = template.substitute(title=title, rows=rows, total=len(items), copy=copy)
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
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("output", type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fragment", action="store_true", help="write an embeddable fragment")
    mode.add_argument("--open", action="store_true", help="open the saved page in the default browser")
    args = parser.parse_args()

    if args.open and args.output.suffix.lower() not in {".html", ".htm"}:
        parser.error("--open requires an .html or .htm output file")

    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        html = render(data, fragment=args.fragment).encode("utf-8")
        with args.output.open("xb") as target:
            target.write(html)
        path = args.output.resolve()
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(path, flush=True)
    if args.open:
        try:
            opened = webbrowser.get().open(path.as_uri())
        except (webbrowser.Error, OSError, ValueError):
            opened = False
        if not opened:
            print("Plan saved, but the browser could not be opened.", file=sys.stderr)


if __name__ == "__main__":
    main()
