"""Render a JSON decision round as a self-contained page or inline fragment."""

import argparse
import base64
import hashlib
import json
import os
import re
import runpy
import secrets
import stat
import subprocess
import sys
import tempfile
import time
import webbrowser
from html import escape
from pathlib import Path
from string import Template
from xml.etree import ElementTree

TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "plan.html"
RETENTION_SECONDS = 7 * 24 * 60 * 60


def plain(value: object, field: str) -> str:
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} must be nonempty text")
    return escape(value.strip())


def mermaid_svg(source: str) -> str:
    if re.search(
        r"%%|^\s*---|<[/!?a-z]|://|@\{|\burl\(|(?:^|;)\s*(?:click|links?|style|classDef)\b",
        source, re.I | re.M,
    ):
        raise ValueError("use plain diagram syntax without links, markup, or directives")

    result = subprocess.run(
        ["mmdc", "-q", "-i", "-", "-o", "-", "-e", "svg", "--no-font-embed"],
        input=source.encode("utf-8"), capture_output=True, check=True, timeout=20,
    )
    root = ElementTree.fromstring(result.stdout)
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise ValueError("expected SVG output")
    return base64.b64encode(result.stdout).decode("ascii")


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
            data = mermaid_svg(source)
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


def render_item(item: object, seen: set[int], recommended: str, custom: str, *, mermaid: bool) -> str:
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
        f'<details id="p{number}" open><summary>{number}. {question}</summary>'
        f'{illustration(item, codes, mermaid=mermaid)}{buttons}'
        f'<button type="button" aria-expanded="false" aria-controls="custom{number}">{custom}</button>'
        f'<textarea id="custom{number}" name="{number}" aria-label="{number}. {custom}" '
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

    seen: set[int] = set()
    rows = "\n".join(render_item(item, seen, recommended, custom, mermaid=mermaid) for item in items)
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


def plan_directory(*, create: bool) -> Path | None:
    name = f"plan-proposal-{os.getuid()}" if os.name == "posix" else "plan-proposal"
    folder = Path(tempfile.gettempdir()) / name
    if create:
        folder.mkdir(mode=0o700, exist_ok=True)

    try:
        info = folder.lstat()
    except FileNotFoundError:
        return None

    if not stat.S_ISDIR(info.st_mode) or is_reparse_point(info):
        raise OSError(f"Unsafe plan directory: {folder}")
    if os.name == "posix" and (info.st_uid != os.getuid() or info.st_mode & 0o077):
        raise OSError(f"Plan directory must be private: {folder}")
    return folder


def is_reparse_point(info: os.stat_result) -> bool:
    return os.name == "nt" and bool(info.st_file_attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT)


def marker(path: Path, info: os.stat_result, checksum: str) -> bytes:
    # Bind the marker to the original file and content without exposing filesystem IDs.
    identity = f"{path.name}:{info.st_dev}:{info.st_ino}:{checksum}"
    fingerprint = hashlib.sha256(identity.encode("ascii")).hexdigest()
    return f"<!-- plan-proposal-v2: {fingerprint} -->\n".encode("ascii")


def clean_pages(*, all_pages: bool) -> int:
    folder = plan_directory(create=False)
    if folder is None:
        return 0

    cutoff = time.time() - RETENTION_SECONDS
    removed = 0
    for path in folder.iterdir():
        if not re.fullmatch(r"plan-[0-9a-f]{32}\.html", path.name):
            continue
        try:
            info = path.lstat()
            if not stat.S_ISREG(info.st_mode) or is_reparse_point(info):
                continue
            if not all_pages and info.st_mtime >= cutoff:
                continue

            with path.open("rb") as page:
                header = page.readline(128)
                if not info.st_ino or not header.startswith(b"<!-- plan-proposal-v2: "):
                    continue
                digest = hashlib.sha256()
                for block in iter(lambda: page.read(65536), b""):
                    digest.update(block)
                if header != marker(path, info, digest.hexdigest()):
                    continue

            current = path.lstat()
            if not os.path.samestat(info, current) or current.st_mtime_ns != info.st_mtime_ns:
                continue
            path.unlink()
            removed += 1
        except FileNotFoundError:
            continue  # Another renderer may have removed the same page.
    return removed


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("output", type=Path, nargs="?", help="save a permanent copy at a new path")
    parser.add_argument("--mermaid", action="store_true", help="render trusted diagrams with local mmdc")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--fragment", action="store_true", help="write inline HTML to stdout or output")
    mode.add_argument("--open", action="store_true", help="open a temporary or explicitly saved page")
    mode.add_argument("--clean", action="store_true", help="remove all managed temporary pages")
    args = parser.parse_args()

    if args.clean:
        if args.output is not None:
            parser.error("--clean takes no output path")
        try:
            print(f"Removed {clean_pages(all_pages=True)} temporary plan(s).")
        except OSError as error:
            parser.error(str(error))
        return

    if args.output is None and not (args.open or args.fragment):
        parser.error("provide an output path, --open, or --fragment")
    if args.open and args.output is not None and args.output.suffix.lower() not in {".html", ".htm"}:
        parser.error("--open requires an .html or .htm output file")

    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        html = render(data, fragment=args.fragment, mermaid=args.mermaid).encode("utf-8")
        path = args.output
        if args.open and path is None:
            folder = plan_directory(create=True)
            if folder is None:
                raise OSError("Temporary plan directory disappeared")
            path = folder / f"plan-{secrets.token_hex(16)}.html"

        if path is not None:
            with path.open("xb") as target:
                if args.open and args.output is None:
                    target.write(marker(path, path.lstat(), hashlib.sha256(html).hexdigest()))
                target.write(html)
            path = path.resolve()
    except (OSError, ValueError) as error:
        parser.error(str(error))

    try:
        clean_pages(all_pages=False)
    except OSError as error:
        print(f"Temporary plan cleanup skipped: {error}", file=sys.stderr)

    if path is None:
        sys.stdout.buffer.write(html)
        return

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
