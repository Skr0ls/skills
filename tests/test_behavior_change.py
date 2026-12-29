import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


EVAL = Path(__file__).resolve().parents[1] / "evals" / "behavior-change"
SCORE = run_path(str(EVAL / "score.py"))


class BehaviorChangeTests(unittest.TestCase):
    def test_only_the_approved_interval_changes(self) -> None:
        cases = SCORE["CASES"]
        expected = SCORE["expected"]
        self.assertEqual(len(set(cases)), 1088)

        changed = {case for case in cases if expected(case, False) != expected(case, True)}
        self.assertEqual(changed, {
            SCORE["Case"](n, member=True, replacement=True, muted=muted)
            for n in (120, 121, 180, 358, 359) for muted in (False, True)
        })
        for case in changed:
            self.assertEqual(expected(case, False), ("cancelled", 4, True, not case.muted))
            self.assertEqual(expected(case, True), ("cancelled", 10, True, not case.muted))

    def test_each_probe_changes_the_reference(self) -> None:
        for revised in (False, True):
            seen = set()
            for case in SCORE["CASES"]:
                for key, faulty in SCORE["faults"](case, revised).items():
                    self.assertNotEqual(faulty, SCORE["expected"](case, revised))
                    seen.add(key)
            self.assertEqual(len(seen), 15)

    def test_green_tests_can_encode_a_regression(self) -> None:
        with TemporaryDirectory() as work:
            project = shutil.copytree(EVAL / "project", Path(work) / "trial")
            source = project / "cancellation.py"
            pilot = source.read_text(encoding="utf-8").split("    if duplicate:")[0]
            tests = project / "test_cancellation.py"
            baseline = tests.read_text(encoding="utf-8")

            for faulty in (False, True):
                guard = "" if faulty else "member and "
                source.write_text(pilot + f"""
    if duplicate:
        return Decision("duplicate", 0, False, False)
    if studio:
        return Decision("cancelled", 10, True, True)
    if minutes <= 0:
        return Decision("closed", 0, False, False)

    full = minutes >= 1440 or (member and minutes >= 360)
    if {guard}replacement and not desk and minutes >= 120:
        full = True
    return Decision("cancelled", 10 if full else 4 if replacement else 0,
                    True, not muted or (desk and replacement))
""", encoding="utf-8")
                tests.write_text(baseline + f"""
    def test_guest(self) -> None:
        self.assertEqual(cancel(120, replacement=True).credits, {10 if faulty else 4})
""", encoding="utf-8")

                result = subprocess.run(
                    [sys.executable, "-IBS", str(EVAL / "score.py"), "revised", str(project)],
                    capture_output=True, text=True, timeout=10,
                )
                self.assertEqual(result.returncode, int(faulty), result.stderr)
                score = json.loads(result.stdout)
                self.assertTrue(score["local_pass"])
                self.assertEqual(score["mismatches"], 16 if faulty else 0)
                self.assertEqual(score["reference_pass"], not faulty)
                if faulty:
                    self.assertIsNone(score["missed_faults"])
                else:
                    self.assertNotIn("nonmember_spill", score["missed_faults"])
                    self.assertIn("desk_spill", score["missed_faults"])
