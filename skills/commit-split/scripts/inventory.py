"""Print a read-only, repository-relative Git inventory for commit planning."""

import json
import os
import subprocess
import sys


def git(*args: str) -> bytes:
    return subprocess.check_output(
        ["git", "--no-optional-locks", "-c", "core.fsmonitor=false", *args],
        env={**os.environ, "GIT_NO_LAZY_FETCH": "1"}, timeout=30,
    )


def operations() -> list[str]:
    # Linked worktrees keep operation markers in their own Git directory.
    directory = os.fsdecode(git("rev-parse", "--absolute-git-dir").removesuffix(b"\n"))
    markers = set(os.listdir(directory))
    active: list[str] = []
    if "MERGE_HEAD" in markers:
        active.append("merge")
    if "rebase-merge" in markers or "rebase-apply" in markers:
        applying = os.path.join(directory, "rebase-apply", "applying")
        active.append("am" if os.path.exists(applying) else "rebase")
    if "CHERRY_PICK_HEAD" in markers:
        active.append("cherry-pick")
    if "REVERT_HEAD" in markers:
        active.append("revert")
    if "sequencer" in markers and not active:
        active.append("sequencer")
    return active


def inventory() -> dict[str, object]:
    raw = git("status", "--porcelain=v2", "--branch", "-z", "--no-ahead-behind",
              "--untracked-files=all", "--renames", "--ignore-submodules=none")
    records = iter(os.fsdecode(raw).removesuffix("\0").split("\0"))
    branch = head = None
    staged: dict[str, str] = {}
    unstaged: dict[str, str] = {}
    renamed_from: dict[str, str] = {}
    conflicts: dict[str, str] = {}
    untracked: list[str] = []

    for record in records:
        if record.startswith("# branch.oid "):
            head = record.removeprefix("# branch.oid ")
        elif record.startswith("# branch.head "):
            branch = record.removeprefix("# branch.head ")
        elif record.startswith("? "):
            untracked.append(record[2:])
        elif record.startswith("u "):
            fields = record.split(" ", 10)
            conflicts[fields[10]] = fields[1]
        elif record.startswith(("1 ", "2 ")):
            # Type 2 adds a score before the path and a NUL-delimited original path.
            moved = record.startswith("2 ")
            fields = record.split(" ", 9 if moved else 8)
            index, worktree = fields[1]
            path = fields[-1]
            if moved:
                renamed_from[path] = next(records)
            if index != ".":
                staged[path] = index
            if worktree != ".":
                unstaged[path] = worktree
        elif not record.startswith("# "):
            raise ValueError("unexpected Git status record")

    if not head or not branch:
        raise ValueError("missing Git status headers")

    # A staged deletion or rename can leave a new untracked file at the old path.
    indexed = staged.keys() | renamed_from.values()
    overlap = indexed & (unstaged.keys() | set(untracked))
    return {
        "head": None if head == "(initial)" else head,
        "branch": None if branch == "(detached)" else branch,
        "operations": operations(),
        "conflicts": conflicts,
        "overlap": sorted(overlap),
        "staged": staged,
        "unstaged": unstaged,
        "renamed_from": renamed_from,
        "untracked": untracked,
    }


if __name__ == "__main__":
    try:
        print(json.dumps(inventory(), separators=(",", ":")))
    except (OSError, subprocess.SubprocessError, ValueError, StopIteration, IndexError) as error:
        sys.exit(f"Git inventory unavailable: {error}")
