"""Inspect common Markdown file links offline. Bundled with both standalone audits."""

import argparse
import json
import os
import re
from collections.abc import Iterator
from functools import lru_cache
from pathlib import Path
from urllib.parse import unquote, urlsplit

# Deliberately limited to single-line destinations and one level of balanced parentheses.
DEST = r"(?:<([^>]+)>|((?:\\.|[^\s()\\]|\([^()\n]*\))+))"
INLINE = re.compile(r"(?<!\\)\[[^\[\]]*\]\(\s*" + DEST + r"""(?:\s+(?:"[^"]*"|'[^']*'|\([^)]*\)))?\s*\)""")
DEFINITION = re.compile(r"^ {0,3}\[([^\]]+)\]:\s*" + DEST)
LABEL = re.compile(r"(?<!\\)\[([^\[\]]+)\](?:\[([^\]]*)\]|(?!\())")


def links(text: str) -> Iterator[tuple[int, str]]:
    definitions: dict[str, tuple[int, str]] = {}
    used: set[str] = set()
    fence = ""
    for number, line in enumerate(text.splitlines(), 1):
        if fence:
            if re.fullmatch(r" {0,3}" + fence + fence[0] + r"*\s*", line):
                fence = ""
            continue
        opening = re.match(r"^ {0,3}(`{3,}|~{3,})", line)
        if opening:
            fence = opening[1]
            continue
        if line.startswith(("    ", "\t")):
            continue

        line = re.sub(r"(`+).*?\1", "code", line)
        definition = DEFINITION.match(line)
        if definition:
            label = " ".join(definition[1].casefold().split())
            definitions.setdefault(label, (number, definition[2] or definition[3]))
            continue

        for match in INLINE.finditer(line):
            yield number, match[1] or match[2]
        # A linked badge has two destinations, the image and the surrounding link.
        if "[![" in line:
            line = INLINE.sub("image", line)
            for match in INLINE.finditer(line):
                yield number, match[1] or match[2]
        for match in LABEL.finditer(line):
            used.add(" ".join((match[2] or match[1]).casefold().split()))

    for label, destination in definitions.items():
        if label in used:
            yield destination


@lru_cache(maxsize=64)
def entries(folder: Path) -> set[str]:
    return set(os.listdir(folder))


def check_path(base: Path, path: str) -> str:
    """Resolve relative to the source file without following links outside the audit."""
    if path.startswith("/") or "\\" in path or "\0" in path:
        return "unsupported path"
    for part in path.split("/"):
        if not base.is_dir():
            return "not a directory"
        if part in ("", "."):
            continue
        if part == "..":
            if base == Path("."):
                return "outside root"
            base = base.parent
            continue

        names = entries(base)
        if part not in names:
            if any(name.casefold() == part.casefold() for name in names):
                return "case mismatch"
            return "missing"
        base /= part
        if base.is_symlink():
            return "symlink"
    return "found"


def audit(source: Path, pages: set[Path]) -> dict[str, object]:
    if source.anchor or ".." in source.parts:
        raise ValueError(f"expected a project-relative path: {source}")
    if any(p.is_symlink() for p in (*reversed(source.parents), source)) or not source.is_file():
        raise ValueError(f"expected a regular file under the current directory: {source}")

    transitions: list[dict[str, object]] = []
    found = external = 0
    fragments: set[int] = set()
    review: list[dict[str, object]] = []
    for line, target in links(source.read_text(encoding="utf-8-sig")):
        try:
            url = urlsplit(re.sub(r"\\([()])", r"\1", target))
            if url.scheme or url.netloc:
                external += 1
                continue
            path = unquote(url.path, errors="strict")
            reason = check_path(source.parent, path) if path else "found"
        except (ValueError, OSError):
            review.append({"line": line, "reason": "unreadable path"})
            continue

        if reason == "found":
            found += 1
            if path and len(pages) > 1:
                destination = Path(os.path.normpath(source.parent / path))
                if destination in pages and destination != source:
                    transitions.append({"line": line, "to": str(destination)})
            if url.fragment:
                fragments.add(line)
            continue
        review.append({"line": line, "path": url.path, "reason": reason})

    return {
        "source": str(source), "found": found, "external_skipped": external,
        "fragment_lines": sorted(fragments), "review": review, "transitions": transitions,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path, help="project-relative Markdown files")
    args = parser.parse_args()
    try:
        pages = set(args.files)
        print(json.dumps([audit(path, pages) for path in args.files], separators=(",", ":")))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
