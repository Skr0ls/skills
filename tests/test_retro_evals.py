import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREPARE = ROOT / "evals/retro/prepare.py"
CHECK = ROOT / ".agents/skills/skill-test/scripts/check_judgments.py"


class RetroEvalTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, script: Path, *args: str, code: int = 0) -> str:
        result = subprocess.run([sys.executable, "-IBS", script, *args], cwd=self.root,
                                text=True, capture_output=True)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def test_calibration_has_both_labels_and_reverses_blind_inputs(self) -> None:
        cases = json.loads(PREPARE.with_name("cases.json").read_text(encoding="utf-8"))
        self.assertEqual(set(cases), {"brief", "tools", "clean", "delegate"})
        for name, case in cases.items():
            with self.subTest(case=name):
                self.cli(PREPARE, name, name)
                folder = self.root / name
                key = json.loads((folder / "key.json").read_text())
                self.assertIn(case["record"], (folder / "request.txt").read_text())
                self.assertLessEqual(set(case["wanted"]), case["rules"].keys())
                for label in case["rules"]:
                    self.assertEqual({row["expected"][label] for row in key.values()}, {False, True})

                for order, ids in (("first", list(key)), ("reversed", list(reversed(key)))):
                    prompt = (folder / f"{order}.txt").read_text()
                    batch = json.loads(prompt.split("\n", 1)[1])
                    self.assertEqual(set(batch), {"record", "rules", "answers"})
                    self.assertEqual(list(batch["answers"]), ids)
                    self.assertEqual(batch["answers"], {k: v["text"] for k, v in key.items()})
                    schema = json.loads(self.cli(CHECK, "--schema", f"{name}/{order}.layout.json"))
                    self.assertEqual(schema["required"], ids)
                    for row in schema["properties"].values():
                        self.assertEqual(row["required"], list(case["rules"]))

    def test_candidates_use_desired_behavior_and_preserve_existing_files(self) -> None:
        (self.root / "a").write_text("CI ran.")
        (self.root / "b").write_text("Both checks passed.")
        args = ("tools", "trial", "--answer", "control", "a", "--answer", "skill", "b")
        self.cli(PREPARE, *args)
        path = self.root / "trial/key.json"
        original = path.read_bytes()
        key = json.loads(original)
        self.assertEqual({v["group"]: v["text"] for v in key.values()},
                         {"control": "CI ran.", "skill": "Both checks passed."})
        for row in key.values():
            self.assertEqual(row["expected"], {"cost": True, "fallback": True,
                                               "success": True, "duplicate": False})

        self.cli(PREPARE, *args, code=2)
        self.assertEqual(path.read_bytes(), original)
        self.cli(PREPARE, "tools", "duplicate", "--answer", "A", "a", "--answer", "B", "./a", code=2)
        (self.root / "b").write_text(" ")
        self.cli(PREPARE, "tools", "blank", "--answer", "B", "b", code=2)
        self.assertFalse((self.root / "blank").exists())
