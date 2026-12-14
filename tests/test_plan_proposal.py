import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/plan-proposal/scripts/render_plan.py"
render = runpy.run_path(str(SCRIPT))["render"]


class PlanProposalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.item = {
            "id": 3,
            "proposal": "Keep <local> edits.",
            "why": "Avoid replacing A & B.",
            "alternatives": ["Abort.", "Ask before replacing."],
        }

    def test_fragment_preserves_codes_and_escapes_all_user_text(self) -> None:
        attack = "</title><script>alert(1)</script>"
        page = render({"title": attack, "items": [self.item]}, fragment=True)

        self.assertNotIn("<html>", page)
        self.assertNotIn(attack, page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn('<details id="p3">', page)
        self.assertIn("Keep &lt;local&gt; edits.", page)
        self.assertIn("A &amp; B", page)
        self.assertLess(page.index('value="3"'), page.index('value="3A"'))
        self.assertLess(page.index('value="3A"'), page.index('value="3B"'))
        self.assertLess(page.index('value="3B"'), page.index("Ask before replacing."))
        self.assertEqual(page.count('aria-pressed="false"'), 3)

    def test_rejects_ambiguous_codes_and_missing_choices(self) -> None:
        for items in ([], [self.item, self.item], [dict(self.item, id=True)],
                      [dict(self.item, alternatives=[])], [dict(self.item, why=" ")]):
            with self.subTest(items=items), self.assertRaises(ValueError):
                render({"title": "Plan", "items": items}, fragment=True)

    def test_cli_writes_one_new_page_only_after_validation(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory) / "round.html"
            command = [sys.executable, SCRIPT, target]
            invalid = subprocess.run(command, input=b"{}", capture_output=True)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(target.exists())

            data = json.dumps({"title": "Retry policy", "items": [self.item]}).encode()
            result = subprocess.run(command, input=data, capture_output=True, check=True)
            self.assertEqual(Path(result.stdout.decode().strip()), target.resolve())
            self.assertIn("<title>Retry policy</title>", target.read_text(encoding="utf-8"))

            target.write_bytes(b"local edits")
            repeat = subprocess.run(command, input=data, capture_output=True)
            self.assertNotEqual(repeat.returncode, 0)
            self.assertEqual(target.read_bytes(), b"local edits")
