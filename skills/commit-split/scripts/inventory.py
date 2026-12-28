"""Print a read-only, repository-relative Git inventory for commit planning."""

import argparse
import hashlib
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


def page_start(cursor: str | None, snapshot: str, total: int) -> int:
    if cursor is None:
        return 0

    token, _, offset = cursor.partition(":")
    if token == snapshot and offset.isdecimal() and len(offset) <= len(str(total)):
        start = int(offset)
        if 0 < start < total:
            return start
    raise ValueError("stale or invalid cursor, restart without --cursor")


def inventory(
    *, limit: int | None = None, cursor: str | None = None, summary: bool = False,
) -> dict[str, object]:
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
    overlap = sorted(indexed & (unstaged.keys() | set(untracked)))
    active = operations()
    paths = sorted(staged.keys() | unstaged.keys() | conflicts.keys() | set(untracked))

    result: dict[str, object] = {
        "head": None if head == "(initial)" else head,
        "branch": None if branch == "(detached)" else branch,
        "operations": active,
        "total": len(paths),
        "counts": {
            "conflicts": len(conflicts), "overlap": len(overlap),
            "staged": len(staged), "unstaged": len(unstaged),
            "renamed_from": len(renamed_from), "untracked": len(untracked),
        },
    }
    if summary:
        return result

    # Detect changes in Git's status records, including staged object IDs.
    # Edits to an already dirty file can leave these records unchanged.
    snapshot = hashlib.sha256(raw + b"\0" + json.dumps(active).encode()).hexdigest()[:20]
    start = page_start(cursor, snapshot, len(paths))
    end = len(paths) if limit is None else min(start + limit, len(paths))
    page = set(paths[start:end])
    result.update(
        offset=start,
        next_cursor=f"{snapshot}:{end}" if end < len(paths) else None,
        conflicts={p: v for p, v in conflicts.items() if p in page},
        overlap=[p for p in overlap if p in page],
        staged={p: v for p, v in staged.items() if p in page},
        unstaged={p: v for p, v in unstaged.items() if p in page},
        renamed_from={p: v for p, v in renamed_from.items() if p in page},
        untracked=[p for p in untracked if p in page],
    )
    return result


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog="From the repository root, try inventory.py --limit 20. "
               "Repeat with --cursor TOKEN until next_cursor is null. Counts and "
               "operations cover the entire inventory. Cursors track Git status, "
               "not file contents. Exit 1 on Git or cursor errors, "
               "2 on usage errors.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--limit", type=int, help="paths per page (default 50)")
    mode.add_argument("--summary", action="store_true", help="show totals and Git state only")
    mode.add_argument("--all", action="store_true", help="print all paths without pagination")
    parser.add_argument("--cursor", help="next_cursor from the previous page")
    args = parser.parse_args()
    if args.limit is not None and args.limit < 1:
        parser.error("--limit must be positive")
    if args.cursor is not None and (args.summary or args.all):
        parser.error("--cursor requires paginated output")

    try:
        limit = None if args.all else args.limit or 50
        result = inventory(limit=limit, cursor=args.cursor, summary=args.summary)
        print(json.dumps(result, separators=(",", ":")))
    except (OSError, subprocess.SubprocessError, ValueError, StopIteration, IndexError) as error:
        sys.exit(f"Git inventory unavailable: {error}")


if __name__ == "__main__":
    main()
