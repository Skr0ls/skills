"""Save a UTF-8 brief from stdin in the current project's handoff directory."""

import argparse
import os
import re
import sys
from itertools import count
from pathlib import Path


def save(topic: str, text: str) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", topic) or len(topic) > 64:
        raise ValueError("use a kebab-case topic of up to 64 characters")
    if not text.strip():
        raise ValueError("empty handoff")

    folder = Path.cwd()
    for part in (".ai", "handoffs"):
        folder /= part
        if folder.is_symlink():
            raise ValueError(f"refusing symlinked directory {folder}")
        folder.mkdir(exist_ok=True)

    for number in count(1):
        suffix = "" if number == 1 else f"-{number}"
        path = folder / f"{topic}{suffix}.md"
        try:
            fd = os.open(path, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError:
            continue
        with os.fdopen(fd, "w", encoding="utf-8") as output:
            output.write(text)
        return path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("topic")
    args = parser.parse_args()
    try:
        path = save(args.topic, sys.stdin.buffer.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(path)


if __name__ == "__main__":
    main()
