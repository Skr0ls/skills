"""Render a JSON decision round as a self-contained page or inline fragment."""

import argparse
import json
import runpy
import secrets
import subprocess
import sys
from html import escape
from pathlib import Path
from string import Template
from xml.etree import ElementTree

helpers = runpy.run_path(str(Path(__file__).with_name("browser_pages.py")))
TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "plan.html"


def required_text(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return value.strip()


def plain(value: object, field: str) -> str:
    return escape(required_text(value, field))


def diagram(item: dict[str, object], *, mermaid: bool, code: str = "") -> str:
    source = item.get("mermaid")
    if not isinstance(source, str) or not source.strip():
        raise ValueError("mermaid must be nonempty text")
    caption = plain(item.get("caption"), "caption")
    if code:
        caption = f"{code} · {caption}"
    content = f"<pre>{escape(source.strip())}</pre>"

    if mermaid:
        try:
            data = helpers["mermaid_svg"](source)
            content = f'<img src="data:image/svg+xml;base64,{data}" alt="{caption}">'
        except (OSError, ValueError, ElementTree.ParseError, subprocess.SubprocessError) as error:
            print(f"Diagram {code or item['id']} shown as text ({error}).", file=sys.stderr)

    return f"<figure>{content}<figcaption>{caption}</figcaption></figure>"


def illustration(item: dict[str, object], codes: list[str], *, mermaid: bool) -> str:
    if sum(key in item for key in ("mermaid", "diagrams", "playback")) > 1:
        raise ValueError("choose one of mermaid, diagrams or playback per question")
    if "playback" in item:
        renderer = runpy.run_path(str(Path(__file__).with_name("render_playback.py")))
        return renderer["playback"](item["playback"], codes)
    if "mermaid" in item:
        return diagram(item, mermaid=mermaid)
    if "diagrams" not in item:
        return ""

    diagrams = item["diagrams"]
    if not isinstance(diagrams, dict) or set(diagrams) != set(codes):
        raise ValueError(f"provide diagrams for exactly {', '.join(codes)}")
    figures = []
    for code in codes:
        if not isinstance(diagrams[code], dict):
            raise ValueError(f"diagram {code} must be an object")
        figures.append(diagram(diagrams[code], code=code, mermaid=mermaid))
    return '<div class="comparisons">' + "".join(figures) + "</div>"


def render_settled(decisions: object, label: object) -> str:
    if not isinstance(decisions, list):
        raise ValueError("settled must be an array")
    if not decisions:
        return ""

    heading = plain(label, "labels.settled")
    entries = []
    for number, decision in enumerate(decisions, 1):
        field = f"settled decision {number}"
        text = required_text(decision, field)
        if len(text) > 120 or len(text.splitlines()) > 1:
            raise ValueError(f"{field} must fit on one line (max 120 characters)")
        entries.append(f"<li>{escape(text)}</li>")

    return (
        f'<details class="settled"><summary>{heading} ({len(entries)})</summary>'
        f'<ul>{"".join(entries)}</ul></details>'
    )


def render_item(item: object, seen: set[int], recommended: str, custom: str, *,
                prefix: str, mermaid: bool) -> str:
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
    codes = [f"{number}{letter}" for letter in "ABCD"[:len(choices)]]
    buttons = "".join(
        f'<button type="button" aria-pressed="false" value="{code}">'
        f'<b>{code}</b><span>{choice}</span></button>'
        for code, choice in zip(codes, choices)
    )
    return (
        f'<details id="{prefix}p{number}" open><summary>{number}. {question}</summary>'
        f'{illustration(item, codes, mermaid=mermaid)}{buttons}'
        f'<button type="button" aria-expanded="false" aria-controls="{prefix}custom{number}">{custom}</button>'
        f'<textarea id="{prefix}custom{number}" name="{number}" aria-label="{number}. {custom}" '
        f'rows="3" hidden></textarea></details>'
    )


def render(data: object, *, fragment: bool, mermaid: bool = False) -> str:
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
    copy_failed = plain(labels.get("copy_failed", "Automatic copy failed. Copy the reply above manually."), "copy_failed")

    settled = render_settled(data.get("settled", []), labels.get("settled", "Already decided"))
    # Inline rounds can share a document and reuse the same question numbers.
    uid = f"plan-{secrets.token_hex(8)}" if fragment else "plan-proposal"
    prefix = f"{uid}-" if fragment else ""
    seen: set[int] = set()
    rows = "\n".join(
        render_item(item, seen, recommended, custom, prefix=prefix, mermaid=mermaid)
        for item in items
    )
    template = Template(TEMPLATE.read_text(encoding="utf-8"))
    content = template.substitute(
        uid=uid, title=title, settled=settled, rows=rows,
        total=len(items), copy=copy, copy_failed=copy_failed,
    )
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
    parser.add_argument("output", type=Path, nargs="?", help="save a permanent copy at a new path")
    parser.add_argument("--mermaid", action="store_true", help="render trusted diagrams with local mmdc")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fragment", action="store_true", help="write inline HTML to stdout or output")
    mode.add_argument("--open", action="store_true", help="open a temporary or explicitly saved page")
    mode.add_argument("--headless", action="store_true", help="save a temporary page and print its path without opening it")
    mode.add_argument("--clean", action="store_true", help="remove all managed temporary pages")
    args = parser.parse_args()

    pages = helpers["BrowserPages"]("plan-proposal", "plan")
    if args.clean:
        if args.output is not None:
            parser.error("--clean takes no output path")
        try:
            print(f"Removed {pages.clean(all_pages=True)} temporary plan(s).")
        except OSError as error:
            parser.error(str(error))
        return

    if args.headless and args.output is not None:
        parser.error("--headless takes no output path")
    if args.output is None and not (args.open or args.fragment or args.headless):
        parser.error("provide an output path, --open, --headless, or --fragment")
    if args.open and args.output is not None and args.output.suffix.lower() not in {".html", ".htm"}:
        parser.error("--open requires an .html or .htm output file")

    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        html = render(data, fragment=args.fragment, mermaid=args.mermaid).encode("utf-8")
        path = args.output
        if path is None and (args.open or args.headless):
            path = pages.save(html)
        elif path is not None:
            with path.open("xb") as target:
                target.write(html)
            path = path.resolve()
    except (OSError, ValueError) as error:
        parser.error(str(error))

    pages.expire()
    if path is None:
        sys.stdout.buffer.write(html)
        return

    print(path, flush=True)
    if args.open:
        pages.launch(path)


if __name__ == "__main__":
    main()
