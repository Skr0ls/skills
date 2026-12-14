import io
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
import webbrowser
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

SCRIPT = Path(__file__).resolve().parents[1] / "skills/plan-proposal/scripts/render_plan.py"
renderer = runpy.run_path(str(SCRIPT))
render = renderer["render"]


class PlanProposalTests(unittest.TestCase):
    def setUp(self) -> None:
        self.item = {
            "id": 3,
            "question": "How should <local> edits be handled?",
            "proposal": "Keep <local> edits.",
            "why": "Avoid replacing A & B.",
            "alternatives": ["Abort.", "Ask before replacing."],
        }

    def test_fragment_preserves_codes_and_escapes_all_user_text(self) -> None:
        attack = "</title><script>alert(1)</script>"
        labels = {"recommended": "Best <option>", "copy": "Copy & paste"}
        page = render({"title": attack, "labels": labels, "items": [self.item]}, fragment=True)

        self.assertNotIn("<html>", page)
        self.assertNotIn(attack, page)
        self.assertIn("&lt;script&gt;", page)
        self.assertIn('<details id="p3" open>', page)
        self.assertIn("<summary>3. How should &lt;local&gt; edits be handled?</summary>", page)
        self.assertIn("Keep &lt;local&gt; edits.", page)
        self.assertIn("A &amp; B", page)
        self.assertIn("Best &lt;option&gt;", page)
        self.assertIn("Copy &amp; paste", page)

    def test_all_choices_are_visible_unselected_cards_including_the_recommendation(self) -> None:
        for count in (1, 2, 3):
            with self.subTest(alternatives=count):
                choices = ["Abort.", "Ask.", "Merge."][:count]
                item = dict(self.item, alternatives=choices)
                page = render({"title": "Plan", "items": [item]}, fragment=True)
                buttons = page.split("</details>")[0].split("<button ")[1:]
                cards = [button for button in buttons if "aria-pressed=" in button]

                self.assertEqual(len(cards), count + 1)
                for card, letter, text in zip(cards, "ABCD", ["Keep", *choices]):
                    self.assertIn(f'value="3{letter}"', card)
                    self.assertIn('aria-pressed="false"', card)
                    self.assertIn(text, card)
                    self.assertEqual("Recommended" in card, letter == "A")

    def test_custom_answer_is_localized_and_bound_to_each_question(self) -> None:
        labels = {"custom": 'My "own" <answer>'}
        items = [self.item, dict(self.item, id=8)]
        page = render({"title": "Plan", "items": items, "labels": labels}, fragment=True)

        self.assertEqual(page.count("<textarea "), 2)
        for number in (3, 8):
            self.assertIn(f'aria-expanded="false" aria-controls="custom{number}"', page)
            self.assertIn(f'<textarea id="custom{number}" name="{number}"', page)
            self.assertIn(f'aria-label="{number}. My &quot;own&quot; &lt;answer&gt;"', page)
        self.assertEqual(page.count("hidden></textarea>"), 2)

    def test_rejects_ambiguous_codes_and_missing_choices(self) -> None:
        for items in ([], [self.item, self.item], [dict(self.item, id=True)],
                      [dict(self.item, alternatives=[])], [dict(self.item, alternatives=["A"] * 4)],
                      [dict(self.item, question=" ")], [dict(self.item, why=" ")]):
            with self.subTest(items=items), self.assertRaises(ValueError):
                render({"title": "Plan", "items": items}, fragment=True)

    def run_cli(self, target: Path, *flags: str) -> tuple[str, str]:
        data = json.dumps({"title": "Retry policy", "items": [self.item]}).encode()
        stdout, stderr = io.StringIO(), io.StringIO()
        with (
            patch.object(sys, "argv", [str(SCRIPT), *flags, str(target)]),
            patch.object(sys, "stdin") as stdin,
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            stdin.buffer = io.BytesIO(data)
            renderer["main"]()
        return stdout.getvalue().strip(), stderr.getvalue()

    def test_open_launches_the_saved_page_once_with_an_encoded_file_uri(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch("webbrowser.get") as browser:
            target = Path(directory) / "plan #1.html"

            def open_page(uri: str) -> bool:
                self.assertEqual(uri, target.resolve().as_uri())
                self.assertIn("</html>", target.read_text(encoding="utf-8"))
                return True

            browser.return_value.open.side_effect = open_page
            self.assertEqual(self.run_cli(target, "--open"), (str(target.resolve()), ""))
            browser.return_value.open.assert_called_once()

            with self.assertRaises(SystemExit):
                self.run_cli(target, "--open")
            browser.return_value.open.assert_called_once()

    def test_browser_failure_keeps_the_file_and_reports_the_path(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch("webbrowser.get") as browser:
            browser.return_value.open.return_value = False
            for index, error in enumerate((None, webbrowser.Error(), PermissionError())):
                with self.subTest(error=error):
                    target = Path(directory) / f"plan{index}.html"
                    browser.side_effect = error
                    path, warning = self.run_cli(target, "--open")
                    self.assertTrue(target.is_file())
                    self.assertEqual(path, str(target.resolve()))
                    self.assertIn("browser could not be opened", warning)

    def test_browser_requires_explicit_open_and_a_standalone_html_target(self) -> None:
        with tempfile.TemporaryDirectory() as directory, patch("webbrowser.get") as browser:
            target = Path(directory) / "plan.html"
            for flags in [("--fragment", "--open"), ("--op",)]:
                with self.assertRaises(SystemExit):
                    self.run_cli(target, *flags)
            self.assertFalse(target.exists())
            with self.assertRaises(SystemExit):
                self.run_cli(target.with_suffix(".txt"), "--open")

            self.run_cli(target)
            self.run_cli(target.with_name("fragment.html"), "--fragment")
            browser.assert_not_called()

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
