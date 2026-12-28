import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
VERIFY = SKILLS / "implementation-verification/scripts/check_coverage.py"
TRIAGE = SKILLS / "review-triage/scripts/check_coverage.py"


class CoverageTests(unittest.TestCase):
    def invoke(self, script: Path, data: bytes, *args: str) -> subprocess.CompletedProcess[bytes]:
        with tempfile.TemporaryDirectory() as root:
            result = subprocess.run(
                [sys.executable, "-IBS", script, *args], cwd=root,
                input=data, capture_output=True,
            )
            self.assertEqual(list(Path(root).iterdir()), [])
            return result

    def test_both_standalone_skills_ship_the_same_checker(self) -> None:
        self.assertEqual(VERIFY.read_bytes(), TRIAGE.read_bytes())
        result = self.invoke(TRIAGE, b"invalid", "--help")
        self.assertEqual(result.returncode, 0)
        self.assertIn(b"reported", result.stdout)

    def test_order_and_split_verdicts_do_not_change_coverage(self) -> None:
        data = {"expected": ["C1", "C2", "C3"], "reported": ["C2", "C1", "C2", "C3"]}
        result = self.invoke(TRIAGE, json.dumps(data).encode())
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), {"missing": [], "unexpected": []})

    def test_equal_counts_can_hide_missing_and_unexpected_ids(self) -> None:
        data = {"expected": ["R-01", "R-2", "R-3"], "reported": ["R-1", "r-2", "R-3"]}
        result = self.invoke(VERIFY, json.dumps(data).encode())
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout), {
            "missing": ["R-01", "R-2"], "unexpected": ["R-1", "r-2"],
        })

    def test_no_verdicts_leaves_all_source_ids_missing(self) -> None:
        result = self.invoke(VERIFY, b'{"expected":["R2","R1"],"reported":[]}')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(json.loads(result.stdout)["missing"], ["R1", "R2"])

    def test_invalid_or_ambiguous_source_data_never_passes(self) -> None:
        for data in (
            b'\xff', b'[]', b'{}', b'{"expected":["A"],"reported":"A"}',
            b'{"expected":[],"reported":[]}', b'{"expected":["A","A"],"reported":["A"]}',
            b'{"expected":["A"],"reported":[null]}', b'{"expected":[" A"],"reported":[]}',
            b'{"expected":["A"],"reported":[""]}',
            b'{"expected":["A"],"reported":[],"reported":["A"]}',
        ):
            with self.subTest(data=data):
                result = self.invoke(VERIFY, data)
                self.assertEqual(result.returncode, 2)
                self.assertFalse(result.stdout)
                self.assertNotIn(b"Traceback", result.stderr)
