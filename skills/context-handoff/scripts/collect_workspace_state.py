"""Print a bounded Git snapshot for the current working tree as JSON."""

import argparse
import json
import os
import subprocess
from datetime import datetime, timezone

PATH_LIMIT = 30


def parse_status(raw: bytes) -> dict[str, object]:
    branch = commit = None
    paths: dict[str, list[str]] = {
        "staged": [], "unstaged": [], "untracked": [], "conflicts": [],
    }
    omitted: dict[str, int] = {}

    def add(group: str, path: str) -> None:
        if len(paths[group]) < PATH_LIMIT:
            paths[group].append(path)
        else:
            omitted[group] = omitted.get(group, 0) + 1

    # NUL delimiters keep filenames containing spaces or newlines intact.
    # --no-renames represents a move as a deletion and an addition.
    for record in os.fsdecode(raw).split("\0"):
        if record.startswith("# branch.head "):
            branch = record.removeprefix("# branch.head ")
        elif record.startswith("# branch.oid "):
            commit = record.removeprefix("# branch.oid ")
        elif record.startswith("? "):
            add("untracked", record[2:])
        elif record.startswith("u "):
            add("conflicts", record.split(" ", 10)[10])
        elif record.startswith("1 "):
            fields = record.split(" ", 8)
            index, worktree = fields[1]
            if index != ".":
                add("staged", fields[8])
            if worktree != ".":
                add("unstaged", fields[8])

    return {
        "state": "dirty" if any(paths.values()) else "clean",
        "branch": branch,
        "commit": None if commit == "(initial)" else commit,
        **paths,
        "omitted": omitted,
    }


def collect() -> dict[str, object]:
    try:
        result = subprocess.run(
            ["git", "--no-optional-locks", "status", "--porcelain=v2", "--branch",
             "--no-renames", "--untracked-files=all", "-z"],
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=15,
        )
    except (OSError, subprocess.SubprocessError):
        return {"state": "unavailable"}
    return parse_status(result.stdout)


if __name__ == "__main__":
    argparse.ArgumentParser(
        description=__doc__,
        epilog=f"Run from the project root. Lists up to {PATH_LIMIT} paths per group "
               "and counts omitted entries. Missing Git or repository access yields "
               "state 'unavailable' in the JSON output.",
    ).parse_args()
    print(json.dumps({"captured_at": datetime.now(timezone.utc).isoformat(), **collect()}))
