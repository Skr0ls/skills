"""Compare source IDs with IDs in a draft report. This checks presence only."""

import argparse
import json
import sys


def unique_fields(pairs: list[tuple[str, object]]) -> dict[str, object]:
    fields = dict(pairs)
    if len(fields) != len(pairs):
        raise ValueError("duplicate JSON field")
    return fields


def ids(value: object, field: str) -> set[str]:
    if not isinstance(value, list) or any(
        not isinstance(item, str) or not item or item.strip() != item for item in value
    ):
        raise ValueError(f"{field} must be an array of nonempty, trimmed string IDs")

    unique = set(value)
    if field == "expected" and (not unique or len(unique) != len(value)):
        raise ValueError("expected must contain one or more distinct source IDs")
    return unique


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog='UTF-8 JSON on stdin, e.g. {"expected":["R1","R2"],"reported":["R1"]}. '
               'Use unique source IDs. Reported IDs may repeat for split outcomes. '
               'Exit 0 for equal sets, 1 for differences, 2 for invalid input.',
    )
    parser.parse_args()
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8"), object_pairs_hook=unique_fields)
        if not isinstance(data, dict) or data.keys() != {"expected", "reported"}:
            raise ValueError("supply exactly the expected and reported arrays")
        expected = ids(data["expected"], "expected")
        reported = ids(data["reported"], "reported")
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))

    print(json.dumps({
        "missing": sorted(expected - reported),
        "unexpected": sorted(reported - expected),
    }))
    sys.exit(0 if expected == reported else 1)


if __name__ == "__main__":
    main()
