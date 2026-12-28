import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / ".agents/skills/skill-test/scripts/check_judgments.py"
KEY = {
    "a": {"group": "X", "text": "The check caught a typo.", "expected": {"benefit": True}},
    "b": {"group": "Y", "text": "Nothing changed.", "expected": {"blame": False}},
}
PASS = {"a": {"benefit": "caught a typo"}, "b": {"blame": None}}


class JudgmentTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.write("key", KEY)
        self.write("first", PASS)

    def write(self, name: str, data: object) -> None:
        (self.root / name).write_text(json.dumps(data), encoding="utf-8")

    def cli(self, *args: str, code: int = 0) -> str:
        result = subprocess.run(
            [sys.executable, "-IBS", SCRIPT, *args], cwd=self.root, capture_output=True, text=True,
        )
        self.assertEqual(result.returncode, code, result.stderr)
        if code == 2:
            self.assertEqual(result.stdout, "")
            self.assertNotIn("Traceback", result.stderr)
            return result.stderr
        return result.stdout

    def test_schema_keeps_blind_order_and_single_criterion_nesting(self) -> None:
        layout = {"r2": ["benefit"], "r1": ["blame", "benefit"]}
        self.write("layout", layout)
        schema = json.loads(self.cli("--schema", "layout"))
        nodes = [(schema, list(layout))]
        nodes.extend((schema["properties"][k], v) for k, v in layout.items())
        for node, ids in nodes:
            self.assertEqual(node["type"], "object")
            self.assertEqual(node["required"], ids)
            self.assertEqual(list(node["properties"]), ids)
            self.assertIs(node["additionalProperties"], False)
        for row in schema["properties"].values():
            for value in row["properties"].values():
                self.assertEqual(value, {"type": ["string", "null"]})

    def test_schema_rejects_private_keys_invalid_ids_and_mixed_modes(self) -> None:
        self.cli("--schema", "key", code=2)
        for invalid in ({}, {" ": ["x"]}, {"a": []}, {"a": ["x", "x"]}, {"a": [""]}, {"a": [{}]}):
            self.write("layout", invalid)
            self.cli("--schema", "layout", code=2)
        (self.root / "layout").write_text('{"a":["x"],"a":["y"]}', encoding="utf-8")
        self.assertIn("duplicate", self.cli("--schema", "layout", code=2))
        self.write("layout", {"a": ["x"]})
        self.cli("--schema", "layout", "first", code=2)
        self.cli("--schema", "--calibrate", "layout", code=2)

    def test_compares_presence_by_id_in_any_order(self) -> None:
        self.write("second", {"b": {"blame": None}, "a": {"benefit": "The check caught a typo."}})
        report = json.loads(self.cli("key", "first", "second"))
        self.assertEqual(report["stable"], 2)
        self.assertEqual(report["disputed"], [])
        self.assertEqual(report["excerpts"], 2)
        self.assertEqual(report["groups"]["Y"], {"lower": 1, "upper": 1, "total": 1})

    def test_majority_does_not_resolve_a_dispute(self) -> None:
        self.write("second", {**PASS, "a": {"benefit": None}})
        self.write("third", PASS)
        report = json.loads(self.cli("key", "first", "second", "third", code=1))
        self.assertEqual(report["stable"], 1)
        self.assertEqual(report["affected"], {"benefit": {"disputed": 1, "total": 1}})
        self.assertEqual(report["disputed"], [
            {"answer": "a", "criterion": "benefit", "present": [True, False, True]},
        ])
        self.assertEqual(report["groups"]["X"], {"lower": 0, "upper": 1, "total": 1})

    def test_calibration_distinguishes_false_accepts_and_rejects(self) -> None:
        self.assertIn("--calibrate", self.cli("--help"))
        self.assertEqual(json.loads(self.cli("--calibrate", "key", "first"))["total"], 2)
        self.write("wrong", {"a": {"benefit": None}, "b": {"blame": "Nothing changed."}})
        result = json.loads(self.cli("--calibrate", "key", "wrong", code=1))
        self.assertEqual(result["false_accepts"], [{"answer": "b", "criterion": "blame"}])
        self.assertEqual(result["false_rejects"], [{"answer": "a", "criterion": "benefit"}])

    def test_invalid_or_misattributed_excerpts_block_the_whole_score(self) -> None:
        for quote in ("invented", "Nothing changed.", "Caught a typo", " ", True, 0, []):
            with self.subTest(quote=quote):
                self.write("bad", {**PASS, "a": {"benefit": quote}})
                self.assertIn("a/benefit", self.cli("key", "first", "bad", code=2))

    def test_coverage_and_duplicate_keys(self) -> None:
        for bad in ({"a": PASS["a"]}, {**PASS, "c": {}}, {**PASS, "b": {}},
                    {**PASS, "a": {"benefit": None, "extra": None}}, {**PASS, "a": 1}):
            with self.subTest(bad=bad):
                self.write("bad", bad)
                self.cli("key", "first", "bad", code=2)

        for raw in ('{"a": {}, "a": {}}', '{"a": {"x": null, "x": null}}'):
            (self.root / "bad").write_text(raw, encoding="utf-8")
            self.assertIn("duplicate", self.cli("key", "first", "bad", code=2))

    def test_incomplete_inputs_cannot_produce_a_comparison(self) -> None:
        self.cli("key", "first", code=2)
        self.cli("key", "first", "./first", code=2)
        self.cli("--calibrate", "key", "first", "first", code=2)
        for row in ({"expected": {}}, {"expected": {"benefit": 1}}, {"text": " "}):
            self.write("bad", {**KEY, "a": {**KEY["a"], **row}})
            self.cli("--calibrate", "bad", "first", code=2)
