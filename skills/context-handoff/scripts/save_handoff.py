"""Save and verify a UTF-8 brief from stdin, then print a ready-to-paste resume prompt."""

import argparse
import os
import re
import subprocess
import sys
from itertools import count
from pathlib import Path


def current_commit() -> str | None:
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--verify", "HEAD"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=5,
        )
    except (OSError, subprocess.SubprocessError):
        return None

    oid = result.stdout.strip()
    return oid.decode("ascii") if re.fullmatch(rb"[0-9a-f]{40}(?:[0-9a-f]{24})?", oid) else None


def save(topic: str, text: str) -> Path:
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", topic) or len(topic) > 64:
        raise ValueError("use a kebab-case topic of up to 64 characters")
    if not text.strip():
        raise ValueError("empty handoff")

    if commit := current_commit():
        revision = f"Git HEAD at save time: `{commit}`"
        title, _, body = text.partition("\n")
        if title.startswith("# "):
            text = f"{title}\n\n{revision}\n{body}"
        else:
            text = f"{revision}\n\n{text}"
    content = text.encode("utf-8")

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
        with os.fdopen(fd, "wb") as output:
            output.write(content)
        if path.read_bytes() != content:
            raise OSError(f"handoff verification failed for {path}")
        return path


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Run from the project root. Creates a new .ai/handoffs/<topic>.md "
               "with a numeric suffix if needed. Records Git HEAD when available. "
               "Example: save_handoff.py api-review < brief.md",
    )
    parser.add_argument("topic", help="kebab-case filename stem, up to 64 characters")
    args = parser.parse_args()
    try:
        path = save(args.topic, sys.stdin.buffer.read().decode("utf-8"))
    except (OSError, ValueError) as exc:
        parser.error(str(exc))
    print(f"Resume from {path}")


if __name__ == "__main__":
    main()
