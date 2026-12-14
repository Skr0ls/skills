"""Shortlist pairs of portable skills for a human or agent to compare."""

import argparse
import re
from itertools import combinations

from validate_skills import check_skill, skill_folders

import yaml

IGNORE = set("""
    a against an and are as asked at be before by can could do does each for from
    how if in into is it me my of on one or our should still that the their these
    this through to use using was we what when whether which who why with without
    would you your
""".split())


def cues(description: str) -> tuple[set[str], set[str]]:
    # This collection puts exclusions after "Skip". Keep them in the catalog only.
    positive = re.split(r'(?<=[.!?"])\s+skip\b', description.casefold(), maxsplit=1)[0]
    phrases = set(re.findall(r'"([^"]+)"', positive))
    words = set(re.findall(r"[a-z0-9]+", positive)) - IGNORE
    return words, phrases


def shortlist(catalog: dict[str, str], focus: str | None) -> list[str]:
    signals = {name: cues(description) for name, description in catalog.items()}
    pairs = []
    for left, right in combinations(sorted(catalog), 2):
        if focus and focus not in (left, right):
            continue

        words = signals[left][0] & signals[right][0]
        phrases = signals[left][1] & signals[right][1]
        if len(words) < 2 and not phrases and catalog[left] != catalog[right]:
            continue

        match = ", ".join(f'"{phrase}"' for phrase in sorted(phrases)) or ", ".join(sorted(words))
        if catalog[left] == catalog[right]:
            match = "identical descriptions"
        pairs.append((-len(phrases), -len(words), f"{left} / {right} — {match}"))
    return [line for _, _, line in sorted(pairs)]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill", nargs="?", help="compare one portable skill with its peers")
    args = parser.parse_args()

    try:
        folders = skill_folders()
    except (OSError, ValueError) as exc:
        parser.error(str(exc))

    catalog = {}
    for folder in folders:
        try:
            catalog[folder.name] = check_skill(folder)
        except (OSError, ValueError, yaml.YAMLError) as exc:
            parser.error(f"skills/{folder.name}: {exc}")

    if args.skill and args.skill not in catalog:
        parser.error(f"unknown portable skill: {args.skill}")

    pairs = shortlist(catalog, args.skill)
    size = len(catalog)
    compared = size - 1 if args.skill else size * (size - 1) // 2
    print(f"Skills: {size} | Pairs compared: {compared} | Lexical candidates: {len(pairs)}")
    for pair in pairs:
        print(pair)

    print("\nSelection descriptions (including exclusions)")
    for name, description in catalog.items():
        print(f"{name}: {description}")


if __name__ == "__main__":
    main()
