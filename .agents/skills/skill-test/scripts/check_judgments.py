"""Check blind extractions against a private answer key and report score bounds."""

import argparse
import json
import sys
from collections import Counter
from pathlib import Path
from typing import Any


def unique(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key {key!r}")
        result[key] = value
    return result


def load(path: Path) -> dict[str, Any]:
    try:
        data = json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)
        if not isinstance(data, dict) or not data:
            raise ValueError("expected a nonempty JSON object")
        return data
    except (ValueError, RecursionError) as error:
        raise ValueError(f"{path}: {error}") from error


def closed_object(properties: dict[str, Any]) -> dict[str, Any]:
    return {"type": "object", "properties": properties, "required": list(properties),
            "additionalProperties": False}


def judgment_schema(layout: dict[str, Any]) -> dict[str, Any]:
    answers = {}
    for name, labels in layout.items():
        if (not name.strip() or not isinstance(labels, list) or not labels
                or not all(isinstance(label, str) and label.strip() for label in labels)
                or len(set(labels)) != len(labels)):
            raise ValueError("expected answer IDs mapped to nonempty lists of unique criterion IDs")
        answers[name] = closed_object({label: {"type": ["string", "null"]} for label in labels})
    return closed_object(answers)


def exact_keys(data: object, expected: set[str], where: str) -> None:
    if not isinstance(data, dict):
        raise ValueError(f"{where}: expected an object")
    if data.keys() != expected:
        missing = sorted(expected - data.keys())
        extra = sorted(data.keys() - expected)
        raise ValueError(f"{where}: missing {missing}, unexpected {extra}")


def bounds(counts: Counter[str]) -> dict[str, int]:
    lower = counts["passed"]
    return {"lower": lower, "upper": lower + counts["disputed"], "total": counts["total"]}


def report_data(groups: dict[str, Counter[str]], criteria: dict[tuple[str, str], Counter[str]],
                total: int, disputes: int) -> dict[str, Any]:
    def values(counts: Counter[str]) -> list[int]:
        score = bounds(counts)
        return [score["lower"], score["upper"], score["total"]]

    columns = ["Confirmed", "Possible", "Checks"]
    return {
        "title": "Skill evaluation",
        "summary": "Confirmed counts stable passes. Possible includes every disputed check. "
                   "Overlapping ranges leave the comparison open.",
        "sections": [
            {"title": "Agreement", "blocks": [
                {"type": "metrics", "items": [
                    {"label": "Checks", "value": total},
                    {"label": "Stable", "value": total - disputes},
                    {"label": "Disputed", "value": disputes},
                ]},
            ]},
            {"title": "Score bounds", "blocks": [
                {"type": "table", "columns": ["Group", *columns],
                 "rows": [[name, *values(counts)] for name, counts in sorted(groups.items())]},
                {"type": "details", "title": "By criterion", "blocks": [
                    {"type": "table", "columns": ["Criterion", "Group", *columns],
                     "rows": [[label, name, *values(counts)] for (label, name), counts in sorted(criteria.items())]},
                ]},
            ]},
        ],
    }


def check(key: dict[str, Any], passes: list[dict[str, Any]], calibrate: bool,
          *, report: bool = False) -> dict[str, Any]:
    for number, results in enumerate(passes, 1):
        exact_keys(results, set(key), f"pass {number}")

    groups: dict[str, Counter[str]] = {}
    criteria: dict[tuple[str, str], Counter[str]] = {}
    totals: Counter[str] = Counter()
    disputed = []
    false_accepts = []
    false_rejects = []
    excerpts = 0

    for name, item in key.items():
        exact_keys(item, {"group", "text", "expected"}, name)
        group, text, expected = item["group"], item["text"], item["expected"]
        if not all(isinstance(s, str) and s.strip() for s in (name, group, text)):
            raise ValueError(f"{name!r}: blank or invalid ID, group or answer")
        if not isinstance(expected, dict) or not expected or any(
            not label.strip() or not isinstance(value, bool) for label, value in expected.items()
        ):
            raise ValueError(f"{name}: expected criterion IDs mapped to booleans")

        for number, results in enumerate(passes, 1):
            exact_keys(results[name], set(expected), f"pass {number}, {name}")

        for label, wanted in expected.items():
            present = []
            for number, results in enumerate(passes, 1):
                quote = results[name][label]
                if quote is not None:
                    if not isinstance(quote, str) or not quote.strip() or quote not in text:
                        raise ValueError(f"pass {number}, {name}/{label}: invalid excerpt")
                    excerpts += 1
                present.append(quote is not None)

            totals[label] += 1
            counts = criteria.setdefault((label, group), Counter())
            counts["total"] += 1
            if len(set(present)) > 1:
                disputed.append({"answer": name, "criterion": label, "present": present})
                counts["disputed"] += 1
            elif present[0] == wanted:
                counts["passed"] += 1
            elif calibrate:
                errors = false_rejects if wanted else false_accepts
                errors.append({"answer": name, "criterion": label})

    for (_, group), counts in criteria.items():
        groups.setdefault(group, Counter()).update(counts)
    total = sum(totals.values())
    if calibrate:
        return {"total": total, "excerpts": excerpts,
                "false_accepts": false_accepts, "false_rejects": false_rejects}

    if report:
        return {"document": report_data(groups, criteria, total, len(disputed)), "disputed": disputed}

    affected = Counter(row["criterion"] for row in disputed)
    return {
        "total": total, "stable": total - len(disputed), "excerpts": excerpts,
        "disputed": disputed,
        "affected": {k: {"disputed": n, "total": totals[k]} for k, n in affected.items()},
        "groups": {group: bounds(counts) for group, counts in groups.items()},
    }


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, allow_abbrev=False,
        epilog="Exit 0 for agreement or clean calibration, 1 for disagreements or "
               "calibration errors, 2 for invalid data. No model calls or file writes.",
    )
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--calibrate", action="store_true", help="compare one pass with known labels")
    mode.add_argument("--report", action="store_true",
                      help="emit aggregate report JSON for the HTML renderer, retaining exit 1 for disputes")
    mode.add_argument("--schema", action="store_true",
                      help="emit JSON Schema from a layout mapping blind answer IDs to criterion ID lists")
    parser.add_argument("source", type=Path, help="private JSON key (group, text, expected) or layout for --schema")
    parser.add_argument("passes", type=Path, nargs="*", help="JSON extractions, one file per pass")
    args = parser.parse_args()
    if args.schema and args.passes:
        parser.error("--schema takes only a layout")
    if args.calibrate and len(args.passes) != 1:
        parser.error("calibrate each pass separately")
    if not args.schema and not args.calibrate and len(args.passes) < 2:
        parser.error("comparison requires at least two passes")

    try:
        source = load(args.source)
        if args.schema:
            print(json.dumps(judgment_schema(source)))
            return

        files = [path.stat() for path in args.passes]
        if len({(f.st_dev, f.st_ino) for f in files}) != len(files):
            raise ValueError("repeated pass file")
        report = check(source, [load(path) for path in args.passes], args.calibrate, report=args.report)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    print(json.dumps(report["document"] if args.report else report, sort_keys=True))
    if report.get("disputed") or report.get("false_accepts") or report.get("false_rejects"):
        sys.exit(1)


if __name__ == "__main__":
    main()
