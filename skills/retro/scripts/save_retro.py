"""Save one local session retrospective from UTF-8 Markdown on stdin."""

import argparse
import os
import subprocess
import sys
from contextlib import ExitStack
from datetime import datetime
from pathlib import Path


def git(*args: str) -> bytes:
    # Check the actual working directory and index even inside a Git hook.
    env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
        env=env, stdin=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=10,
    )


def save(content: bytes, now: datetime) -> Path:
    if not content.decode("utf-8").strip():
        raise ValueError("empty retrospective")
    if os.open not in os.supports_dir_fd or os.mkdir not in os.supports_dir_fd:
        raise OSError("safe directory access is unavailable on this platform")

    path = Path(".ai/retros") / now.strftime("%Y-%m-%d-%H%M%S-retro.md")
    if git("rev-parse", "--is-inside-work-tree", "--show-prefix").splitlines() != [b"true", b""]:
        raise ValueError("run from the Git worktree root")
    try:
        git("check-ignore", "-q", "--", str(path))
    except subprocess.CalledProcessError as error:
        raise ValueError(f"Git did not confirm that {path} is ignored") from error

    # Pin each parent while opening the next component to avoid following swapped links.
    with ExitStack() as stack:
        parent = None
        for part in path.parent.parts:
            try:
                os.mkdir(part, mode=0o700, dir_fd=parent)
            except FileExistsError:
                pass
            parent = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=parent)
            stack.callback(os.close, parent)

        flags = os.O_RDWR | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        fd = os.open(path.name, flags, 0o600, dir_fd=parent)
        with os.fdopen(fd, "w+b") as note:
            note.write(content)
            note.seek(0)
            if note.read() != content:
                raise OSError(f"could not verify {path}")

    return Path.cwd() / path


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__,
        epilog="Run from the Git worktree root. Creates a new ignored .ai/retros/ note "
               "and prints its absolute path. Example: save_retro.py < draft.md",
    )
    parser.parse_args()
    try:
        path = save(sys.stdin.buffer.read(), datetime.now())
    except subprocess.CalledProcessError:
        parser.error("could not verify the Git worktree root")
    except (OSError, ValueError, subprocess.TimeoutExpired) as error:
        parser.error(str(error))
    print(path)


if __name__ == "__main__":
    main()
