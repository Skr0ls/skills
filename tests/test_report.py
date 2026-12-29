import json
import os
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / ".agents/skills"
RENDER = SKILLS / "report/scripts/render_report.py"
CHECK = SKILLS / "skill-test/scripts/check_judgments.py"
render = runpy.run_path(str(RENDER))["render"]


class ReportTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)

    def cli(self, script: Path, *args: str, data: str = "", code: int = 0) -> str:
        result = subprocess.run(
            [sys.executable, "-IBS", script, *args], input=data, capture_output=True,
            cwd=self.root, env={**os.environ, "TMPDIR": str(self.root)}, encoding="utf-8",
        )
        self.assertEqual(result.returncode, code, result.stderr)
        if code == 2:
            self.assertNotIn("Traceback", result.stderr)
            self.assertEqual(result.stdout, "")
        return result.stdout.strip()

    def test_documented_example_and_exclusive_output(self) -> None:
        self.assertIn("JSON", self.cli(RENDER, "--help"))
        guide = (SKILLS / "report/references/format.md").read_text(encoding="utf-8")
        document = json.loads(guide.split("```json\n")[1].split("```")[0])
        document["summary"] = '</p><script>alert("test")</script>'
        data = json.dumps(document)
        output = Path(self.cli(RENDER, data=data))
        self.assertTrue(output.resolve().is_relative_to(self.root.resolve()))
        page = output.read_text(encoding="utf-8")
        self.assertNotIn(document["summary"], page)
        for expected in ("&lt;script&gt;", "<details>", "<table>", "62.5000%", "30 fewer", "compare.py",
                         'data-status="error">Incomplete output'):
            self.assertIn(expected, page)

        self.cli(RENDER, str(output), data=data, code=2)
        self.assertEqual(output.read_text(encoding="utf-8"), page)

    def test_only_explicit_statuses_mark_labels_and_cells(self) -> None:
        blocks = [
            {"type": "metrics", "items": [
                {"label": "Latency", "value": 20, "delta": "-5"},
                {"label": "Passed", "value": 3, "status": "success"},
            ]},
            {"type": "finding", "title": "Scope", "text": "Single run", "status": "info"},
            {"type": "finding", "title": "Observation", "text": "No verdict"},
            {"type": "table", "columns": ["Result", "Count"],
             "rows": [[{"value": "Disputed <1>", "status": "warning"}, 1], ["Passed", 3]]},
        ]
        data = {"title": "Trial", "summary": "Result", "sections": [{"title": "Data", "blocks": blocks}]}
        page = Path(self.cli(RENDER, data=json.dumps(data))).read_text(encoding="utf-8")
        self.assertIn('<dt>Latency</dt><dd>20<small>-5</small>', page)
        self.assertIn('<h3>Observation</h3>', page)
        self.assertIn('<td>Passed</td><td>3</td>', page)
        self.assertIn('data-status="success">Passed', page)
        self.assertIn('data-status="info">Scope', page)
        self.assertIn('data-status="warning">Disputed &lt;1&gt;', page)

    def test_lists_and_links_between_sections(self) -> None:
        data = {"title": "Trial", "summary": "Result", "sections": [
            {"id": "overview", "title": "Index", "blocks": [
                {"type": "table", "columns": ["Finding"],
                 "rows": [[{"value": "A & B", "to": "case-1"}]]},
                {"type": "list", "items": ["<text>", {"value": "Case", "to": "case-1", "status": "info"}]},
            ]},
            {"id": "case-1", "title": "Case", "blocks": [
                {"type": "details", "title": "Steps", "blocks": [
                    {"type": "list", "ordered": True, "items": ["Read", "Check"]},
                ]},
                {"type": "text", "text": "Back", "to": "overview"},
            ]},
        ]}
        page = Path(self.cli(RENDER, data=json.dumps(data))).read_text(encoding="utf-8")
        self.assertIn('<td><a href="#case-1">A &amp; B</a></td>', page)
        self.assertIn('<ul><li>&lt;text&gt;</li><li><a href="#case-1"><span data-status="info">', page)
        self.assertIn('<h2 id="case-1" tabindex="-1">', page)
        self.assertIn('<ol><li>Read</li><li>Check</li></ol>', page)
        self.assertIn('<p><a href="#overview">Back</a></p>', page)

    def test_rejects_malformed_lists_and_navigation(self) -> None:
        for block in (
            {"type": "list", "items": []},
            {"type": "list", "ordered": "false", "items": ["Check"]},
            {"type": "text", "text": "External", "to": "https://example.org"},
        ):
            with self.subTest(block=block), self.assertRaises(ValueError):
                render({"title": "Trial", "summary": "Result", "sections": [{"title": "Data", "blocks": [block]}]})

        section = {"id": "same", "title": "Data", "blocks": [{"type": "text", "text": "OK"}]}
        for key in ("same", 'bad" id="other', ""):
            with self.subTest(key=key), self.assertRaises(ValueError):
                render({"title": "Trial", "summary": "Result", "sections": [section, {**section, "id": key}]})

    def test_invalid_inputs_create_no_report(self) -> None:
        for block in (
            {"type": "list", "items": [{"value": "Unknown", "to": "missing"}]},
            {"type": "html", "text": "<script>"},
            {"type": "finding", "title": "X", "text": "Y", "status": 'error" onclick="alert(1)'},
            {"type": "metrics", "items": [{"label": "X", "value": 1, "status": None}]},
            {"type": "table", "columns": ["X"], "rows": [[{"value": 0, "status": "unknown"}]]},
            {"type": "table", "columns": ["A"], "rows": [[1, 2]]},
            {"type": "bar-chart", "labels": ["A"], "series": [{"name": "B", "values": [2]}], "max": 1},
            *({"type": "bar-chart", "labels": ["A"], "series": [{"name": "B", "values": values}]}
              for values in ([1, 2], [-1], [float("nan")], [True])),
        ):
            data = {"title": "Trial", "summary": "Result", "sections": [{"title": "Data", "blocks": [block]}]}
            with self.subTest(block=block):
                self.cli(RENDER, "result.html", data=json.dumps(data), code=2)
        self.cli(RENDER, "result.html", data='{"title":"one","title":"two"}', code=2)
        self.assertEqual(list(self.root.iterdir()), [])

    def test_export_preserves_uncertainty_without_answer_ids_or_excerpts(self) -> None:
        key = {
            "private-id": {"group": "B", "text": "Private text", "expected": {"accept": True, "omit": False}},
            "other": {"group": "A", "text": "Other text", "expected": {"accept": True}},
        }
        first = {"private-id": {"accept": "Private text", "omit": None}, "other": {"accept": None}}
        second = {"private-id": {"accept": None, "omit": None}, "other": {"accept": None}}
        for name, value in [("key", key), ("first", first), ("second", second)]:
            (self.root / name).write_text(json.dumps(value), encoding="utf-8")

        args = ("key", "first", "second")
        standard = json.loads(self.cli(CHECK, *args, code=1))
        export = self.cli(CHECK, "--report", *args, code=1)
        self.assertEqual(standard["groups"]["B"], {"lower": 1, "upper": 2, "total": 2})
        groups, criteria = json.loads(export)["sections"][1]["blocks"]
        self.assertEqual(groups["rows"], [["A", 0, 0, 1], ["B", 1, 2, 2]])
        self.assertEqual(criteria["blocks"][0]["rows"], [
            ["accept", "A", 0, 0, 1], ["accept", "B", 0, 1, 1], ["omit", "B", 1, 1, 1],
        ])
        page = Path(self.cli(RENDER, "report.html", data=export)).read_text(encoding="utf-8")
        self.assertIn("Disputed", page)
        self.assertNotIn("private-id", page)
        self.assertNotIn("Private text", page)

        (self.root / "second").write_text(json.dumps(first), encoding="utf-8")
        self.cli(CHECK, "--report", *args)
        first["private-id"]["accept"] = "invented"
        (self.root / "first").write_text(json.dumps(first), encoding="utf-8")
        self.cli(CHECK, "--report", *args, code=2)
