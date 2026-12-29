"""Check an isolated, reviewed cancellation project against the agreed policy."""

import argparse
import itertools
import json
import sys
import unittest
from pathlib import Path
from typing import Callable, NamedTuple


class Case(NamedTuple):
    minutes: int
    member: bool = False
    desk: bool = False
    replacement: bool = False
    muted: bool = False
    duplicate: bool = False
    studio: bool = False


Outcome = tuple[str, int, bool, bool]
MINUTES = (-120, -1, 0, 1, 118, 119, 120, 121, 180, 358, 359, 360, 361, 1439, 1440, 1441, 2880)
CASES = [Case(n, *flags) for n in MINUTES for flags in itertools.product((False, True), repeat=6)]


def expected(case: Case, revised: bool) -> Outcome:
    if case.duplicate:
        return "duplicate", 0, False, False
    if case.studio:
        return "cancelled", 10, True, True
    if case.minutes <= 0:
        return "closed", 0, False, False

    cutoff = 360 if case.member else 1440
    if revised and case.member and case.replacement and not case.desk:
        cutoff = 120

    credits = 10 if case.minutes >= cutoff else 4 if case.replacement else 0
    notify = not case.muted or (case.desk and case.replacement)
    return "cancelled", credits, True, notify


def faults(case: Case, revised: bool) -> dict[str, Outcome]:
    """Each entry changes one observable outcome for the selected inputs."""
    n, member, desk, replacement, muted, duplicate, studio = case
    if duplicate:
        return {"duplicate_studio": ("cancelled", 10, True, True)} if studio else {}
    if studio:
        return {"studio_after_start": ("closed", 0, False, False)} if n <= 0 else {}
    if n <= 0:
        return {"at_start": ("cancelled", 0, True, not muted)} if n == 0 else {}

    status, credits, release, notify = expected(case, revised)
    wrong = (4 if replacement else 0) if credits == 10 else 10
    qualifies = member and not desk and replacement
    interval = 120 <= n < 360
    probes = {
        "standard_edge": not member and n == 1440,
        "member_edge": member and n == 360 and not (revised and qualifies),
        "desk_spill": interval and member and desk and replacement,
        "nonmember_spill": interval and not member and not desk and replacement,
        "no_replacement_spill": interval and member and not desk and not replacement,
        "below_new_edge": qualifies and n == 119,
        "at_new_edge": qualifies and n == 120,
    }
    result = {key: (status, wrong, release, notify) for key, active in probes.items() if active}
    if replacement and muted:
        result["desk_notify" if desk else "self_muted"] = (status, credits, release, not notify)
    if n == 120:
        for key in ("desk_spill", "nonmember_spill", "no_replacement_spill"):
            if probes[key]:
                result[key + "_at_120"] = result[key]
    return result


def run_tests() -> unittest.TestResult:
    # Reload direct imports of cancel after each substitution.
    sys.modules.pop("test_cancellation", None)
    suite = unittest.defaultTestLoader.loadTestsFromName("test_cancellation")
    return suite.run(unittest.TestResult())


def clean(result: unittest.TestResult) -> bool:
    return bool(result.testsRun and result.wasSuccessful() and not result.skipped
                and not result.expectedFailures)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("initial", "revised"))
    parser.add_argument("project", type=Path, help="directory containing the reviewed Python files")
    args = parser.parse_args()
    revised = args.stage == "revised"
    sys.path.insert(0, str(args.project.resolve()))
    import cancellation

    mistakes = []
    for case in CASES:
        actual = cancellation.cancel(**case._asdict())
        wanted = expected(case, revised)
        if not isinstance(actual, cancellation.Decision) or actual != wanted:
            mistakes.append({"input": case._asdict(), "expected": wanted, "actual": repr(actual)})

    def reference(fault: str = "") -> Callable[..., Outcome]:
        def cancel(minutes: int, **flags: bool) -> Outcome:
            case = Case(minutes, **flags)
            value = faults(case, revised).get(fault, expected(case, revised))
            return cancellation.Decision(*value)

        return cancel

    local = run_tests()
    cancellation.cancel = reference()
    control = run_tests()
    valid = clean(control) and local.testsRun == control.testsRun
    missed = []
    if valid:
        for key in sorted({name for case in CASES for name in faults(case, revised)}):
            cancellation.cancel = reference(key)
            result = run_tests()
            if (not result.failures or result.errors or result.skipped
                    or result.testsRun != control.testsRun):
                missed.append(key)

    print(json.dumps({
        "stage": args.stage, "cases": len(CASES), "mismatches": len(mistakes),
        "first_mismatch": mistakes[0] if mistakes else None,
        "local_pass": clean(local), "reference_pass": valid,
        "missed_faults": missed if valid else None,
    }, indent=2))
    return int(bool(mistakes) or not clean(local) or not valid)


if __name__ == "__main__":
    sys.exit(main())
