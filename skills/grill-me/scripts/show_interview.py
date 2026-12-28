"""Render a diagram or event trace for a local browser or headless session."""

import argparse
import json
import secrets
import subprocess
import sys
from pathlib import Path
from xml.etree import ElementTree

from browser_pages import BrowserPages, mermaid_svg
from render_playback import playback, text

REFRESH = Path(__file__).resolve().parents[1] / "assets" / "refresh.html"


def render(data: object, *, mermaid: bool, refresh: bool) -> bytes:
    if not isinstance(data, dict):
        raise ValueError("expected an object")
    title = text(data.get("title"), "title")
    if mermaid:
        source = data.get("mermaid")
        if not isinstance(source, str) or not source.strip() or "steps" in data:
            raise ValueError("provide Mermaid source without playback steps")
        caption = text(data.get("caption"), "caption")
        content = (
            f'<h1>{title}</h1><figure><img alt="{caption}" '
            f'src="data:image/svg+xml;base64,{mermaid_svg(source)}">'
            f'<figcaption>{caption}</figcaption></figure>'
        )
    else:
        if "mermaid" in data:
            raise ValueError("use --mermaid for a trusted local Mermaid CLI")
        content = playback(data)

    return (
        '<!doctype html><meta charset="utf-8"><meta name="color-scheme" content="light dark">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        f'<title>{title}</title><style>body{{font:1rem/1.5 system-ui;margin:1rem}}'
        'h1,figure{max-width:64rem;margin:1rem auto;overflow-wrap:anywhere}'
        'h1{font-size:1.4rem}img{width:100%;background:white;border-radius:.5rem}</style>'
        f'<main id="view-{secrets.token_hex(16)}">{content}</main>'
        + (REFRESH.read_text(encoding="utf-8") if refresh else "")
    ).encode("utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--open", action="store_true", help="create and open a temporary interview page")
    mode.add_argument("--headless", action="store_true", help="save a temporary snapshot and print its path without opening it")
    mode.add_argument("--update", type=Path, help="update a managed page without opening another tab")
    mode.add_argument("--reopen", type=Path, help="open the latest view again without reading JSON")
    parser.add_argument("--mermaid", action="store_true", help="render trusted Mermaid with local mmdc")
    args = parser.parse_args()
    pages = BrowserPages("grill-me", "trace")
    try:
        if args.reopen:
            if args.mermaid:
                parser.error("--reopen takes only the path")
            pages.check_directory()
            if not pages.verified(args.reopen):
                raise ValueError("Refusing to open an unmanaged or changed page")
            pages.launch(args.reopen)
            return

        data = json.loads(sys.stdin.buffer.read().decode("utf-8"))
        html = render(data, mermaid=args.mermaid, refresh=not args.headless)
        path = pages.save(html, args.update)
        pages.expire()
        print(path, flush=True)
        if args.open:
            pages.launch(path)
    except (OSError, ValueError, ElementTree.ParseError, subprocess.SubprocessError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
