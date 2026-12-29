import base64
import io
import json
import os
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
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name).resolve()

        self.item = {
            "id": 3,
            "question": "How should <local> edits be handled?",
            "proposal": "Keep <local> edits.",
            "why": "Avoid replacing A & B.",
            "alternatives": ["Abort.", "Ask before replacing."],
        }

    def test_fragment_preserves_codes_and_escapes_all_user_text(self) -> None:
        attack = "</title><script>alert(1)</script>"
        labels = {"recommended": "Best <option>", "copy": "Copy & paste", "copy_failed": 'Copy "<reply>"'}
        page = render({"title": attack, "labels": labels, "items": [self.item]}, fragment=True)

        self.assertNotIn("<html>", page)
        self.assertNotIn(attack, page)
        self.assertIn("&lt;script&gt;", page)
        self.assertRegex(page, r'<details id="plan-[0-9a-f]+-p3" open>')
        self.assertIn("<summary>3. How should &lt;local&gt; edits be handled?</summary>", page)
        self.assertIn("Keep &lt;local&gt; edits.", page)
        self.assertIn("A &amp; B", page)
        self.assertIn("Best &lt;option&gt;", page)
        self.assertIn("Copy &amp; paste", page)
        self.assertIn('data-copy-failed="Copy &quot;&lt;reply&gt;&quot;"', page)

    def test_settled_decisions_precede_questions_without_adding_choices(self) -> None:
        plan = {
            "title": "Plan",
            "settled": ["Keep <local> edits.", "Review A & B."],
            "labels": {"settled": "Agreed <today>"},
            "items": [self.item],
        }
        for fragment in (True, False):
            with self.subTest(fragment=fragment):
                page = render(plan, fragment=fragment)
                self.assertIn('<details class="settled"><summary>Agreed &lt;today&gt; (2)</summary>', page)
                self.assertIn("<li>Keep &lt;local&gt; edits.</li><li>Review A &amp; B.</li>", page)
                self.assertLess(page.index("</details>"), page.index('<details id="'))
                self.assertEqual(page.count('aria-pressed="false"'), 3)
                self.assertIn('<span class="count">0</span> / 1', page)

    def test_settled_is_optional_and_validates_plain_text(self) -> None:
        plan = {"title": "Plan", "items": [self.item]}
        page = render(plan, fragment=False)
        self.assertNotIn('class="settled"', page)
        self.assertEqual(render(dict(plan, settled=[]), fragment=False), page)
        self.assertIn("<summary>Already decided (1)</summary>", render(dict(plan, settled=["Keep edits"]), fragment=True))

        for invalid in (None, "Keep edits", {}, [" "], ["Keep edits", 1]):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "settled"):
                render(dict(plan, settled=invalid), fragment=True)

        with self.assertRaisesRegex(ValueError, "labels.settled"):
            render(dict(plan, settled=["Keep edits"], labels={"settled": ""}), fragment=True)

    def test_settled_limits_each_decision_before_escaping(self) -> None:
        plan = {"title": "Plan", "items": [self.item]}
        limit = "A&" * 60
        page = render(dict(plan, settled=["Use v2.1 for example.org.", "Start on Jan. 5.", limit]), fragment=True)
        self.assertIn("A&amp;" * 60, page)

        for invalid in (limit + "X", "Keep\nedits", "Keep\redits", "Keep\u2028edits"):
            with self.subTest(invalid=invalid), self.assertRaisesRegex(ValueError, "settled decision 2"):
                render(dict(plan, settled=["Keep edits.", invalid]), fragment=True)

    def test_diagram_is_local_to_its_question_and_rendering_is_opt_in(self) -> None:
        source = "erDiagram\n  IMPORT ||--o{ ROW : contains"
        item = dict(self.item, mermaid=source, caption='Retry "A" & wait')
        plan = {"title": "Plan", "items": [item, dict(self.item, id=4)]}
        with patch("subprocess.run") as run:
            page = render(plan, fragment=True)
            run.assert_not_called()
            self.assertIn(source, page)

            svg = b'<svg xmlns="http://www.w3.org/2000/svg"><text>Import</text></svg>'
            run.return_value.stdout = svg
            page = render(plan, fragment=False, mermaid=True)
            self.assertEqual(run.call_count, 1)
            self.assertEqual(run.call_args.kwargs["input"], source.encode())
            self.assertIn("--no-font-embed", run.call_args.args[0])
            self.assertIn("svg", run.call_args.args[0])

        self.assertIn(f'src="data:image/svg+xml;base64,{base64.b64encode(svg).decode()}"', page)
        self.assertNotIn("<svg", page)
        self.assertIn('alt="Retry &quot;A&quot; &amp; wait"', page)
        self.assertEqual(page.count("<figure>"), 1)
        self.assertLess(page.index("</figure>"), page.index('value="3A"'))
        self.assertIn('value="4A"', page)

    def test_unavailable_renderer_and_unsafe_markup_fall_back_to_escaped_text(self) -> None:
        state = "stateDiagram-v2\n  Pending --> Paid"
        attack = "</pre><script>alert(1)</script>"
        items = [dict(self.item, mermaid=state, caption="Payment"),
                 dict(self.item, id=4, mermaid=state + attack, caption=attack)]
        with patch("subprocess.run", side_effect=FileNotFoundError) as run, redirect_stderr(io.StringIO()) as err:
            page = render({"title": "Plan", "items": items}, fragment=True, mermaid=True)

        self.assertEqual(run.call_count, 1)
        self.assertEqual(err.getvalue().count("shown as text"), 2)
        self.assertIn("Pending --&gt; Paid", page)
        self.assertNotIn(attack, page)
        self.assertEqual(page.count("&lt;script&gt;"), 2)
        self.assertIn('value="4B"', page)

    def test_separate_diagrams_follow_card_order_and_require_every_code(self) -> None:
        diagrams = {
            code: {"mermaid": f"flowchart LR\n  Start --> {node}", "caption": node}
            for code, node in (("3B", "Abort"), ("3C", "Confirm"), ("3A", "Keep"))
        }
        item = dict(self.item, diagrams=diagrams)
        plan = {"title": "Edits", "items": [item]}
        page = render(plan, fragment=True)
        self.assertLess(page.index("3A · Keep"), page.index("3B · Abort"))
        self.assertLess(page.index("3B · Abort"), page.index("3C · Confirm"))
        self.assertEqual(page.count("<figure>"), 3)

        for invalid in ({"3A": diagrams["3A"]}, {**diagrams, "4A": {}}, {"3A": [], "3B": {}, "3C": {}}):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                render({"title": "Edits", "items": [dict(item, diagrams=invalid)]}, fragment=True)

    def test_playback_is_local_and_bound_to_the_actual_choices(self) -> None:
        steps = [
            {"event": "Start", "states": {"3B": "Ready", "3A": "Ready"}},
            {"event": "Edit", "states": {"3A": "Keep", "3B": "Abort"}, "pause": True},
        ]
        trace = {"title": "Local edits", "steps": steps}
        item = dict(self.item, alternatives=["Abort."], playback=trace)
        with patch("subprocess.run") as run:
            page = render({"title": "Edits", "items": [item, dict(self.item, id=4)]},
                          fragment=True, mermaid=True)
            run.assert_not_called()
        self.assertEqual(page.count('class="ps-trace"'), 1)
        self.assertLess(page.index('<details id="'), page.index('class="ps-trace"'))
        self.assertLess(page.index("3A</strong>Keep"), page.index("3B</strong>Abort"))
        self.assertLess(page.index("3B</strong>Abort"), page.index('value="3A"'))
        self.assertIn('data-pause="1"', page)
        self.assertIn('value="4C"', page)

        for invalid in (dict(item, id=4), dict(self.item, playback=trace),
                        dict(item, mermaid="flowchart LR", caption="Both"), dict(item, diagrams={})):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                render({"title": "Edits", "items": [invalid]}, fragment=True)

    def test_invalid_svg_and_blocked_features_keep_the_plan_usable(self) -> None:
        source = "flowchart LR\n  Client --> API"
        item = dict(self.item, mermaid=source, caption="Request path")
        for output in (b"<html/>", b"<svg"):
            with self.subTest(output=output), patch("subprocess.run") as run, redirect_stderr(io.StringIO()):
                run.return_value.stdout = output
                page = render({"title": "Plan", "items": [item]}, fragment=True, mermaid=True)
                run.assert_called_once()
                self.assertIn("Client --&gt; API", page)
                self.assertNotIn("<img", page)

        for extra in ("; click API callback", "\n%%{init: {}}%%", '\nA@{img: "file:path"}'):
            with self.subTest(extra=extra), patch("subprocess.run") as run, redirect_stderr(io.StringIO()):
                plan = {"title": "Plan", "items": [dict(item, mermaid=source + extra)]}
                page = render(plan, fragment=True, mermaid=True)
                run.assert_not_called()
                self.assertIn('value="3B"', page)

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
        page = render({"title": "Plan", "items": items, "labels": labels}, fragment=False)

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

    def run_cli(self, target: Path | None, *flags: str) -> tuple[str, str]:
        data = json.dumps({"title": "Retry policy", "items": [self.item]}).encode()
        stdout, stderr = io.TextIOWrapper(io.BytesIO(), encoding="utf-8"), io.StringIO()
        argv = [str(SCRIPT), *flags]
        if target is not None:
            argv.append(str(target))
        with (
            patch.object(sys, "argv", argv),
            patch.object(sys, "stdin") as stdin,
            patch("tempfile.gettempdir", return_value=str(self.temp)),
            redirect_stdout(stdout),
            redirect_stderr(stderr),
        ):
            stdin.buffer = io.BytesIO(data)
            renderer["main"]()
        stdout.flush()
        return stdout.buffer.getvalue().decode().strip(), stderr.getvalue()

    def test_fragment_stdout_and_empty_cleanup_leave_no_files(self) -> None:
        with patch("secrets.token_hex", return_value="abcd"):
            page, warning = self.run_cli(None, "--fragment")
            expected = render({"title": "Retry policy", "items": [self.item]}, fragment=True)
        self.assertEqual(page, expected.strip())
        self.assertEqual(warning, "")
        self.assertIn("Removed 0", self.run_cli(None, "--clean")[0])
        self.assertEqual(list(self.temp.iterdir()), [])

    def test_headless_creates_separate_managed_pages_without_launching(self) -> None:
        with patch("webbrowser.get") as browser:
            pages = {Path(self.run_cli(None, "--headless")[0]) for _ in range(2)}
            self.assertEqual(len(pages), 2)
            for path in pages:
                self.assertTrue(path.is_absolute())
                self.assertIn("</html>", path.read_text(encoding="utf-8"))
            self.assertIn("Removed 2", self.run_cli(None, "--clean")[0])
            self.assertFalse(any(path.exists() for path in pages))
            browser.assert_not_called()

    def test_expiry_and_manual_cleanup_only_remove_managed_pages(self) -> None:
        with patch("webbrowser.get") as browser:
            old = Path(self.run_cli(None, "--open")[0])
            recent = Path(self.run_cli(None, "--open")[0])
            browser.return_value.open.assert_called_with(recent.as_uri())
        self.assertNotEqual(old, recent)
        self.assertEqual(old.parent.parent, self.temp)
        self.assertIn("</html>", old.read_text(encoding="utf-8"))
        if os.name == "posix":
            self.assertEqual(old.parent.stat().st_mode & 0o077, 0)

        explicit = old.with_name("plan-" + "0" * 32 + ".html")
        self.run_cli(explicit)
        other = old.with_name("unrelated.html")
        other.write_bytes(old.read_bytes())
        now = 1_700_000_000
        cutoff = now - 7 * 86400
        for path in (old, explicit, other):
            os.utime(path, (cutoff - 1, cutoff - 1))
        os.utime(recent, (cutoff, cutoff))

        with patch("time.time", return_value=now):
            self.run_cli(None, "--fragment")
        self.assertFalse(old.exists())
        self.assertTrue(recent.exists())
        self.assertIn("Removed 1", self.run_cli(None, "--clean")[0])
        self.assertEqual(set(old.parent.iterdir()), {explicit, other})

    def test_cleanup_preserves_replaced_edited_and_legacy_pages(self) -> None:
        with patch("webbrowser.get"):
            replaced, edited, legacy = (Path(self.run_cli(None, "--open")[0]) for _ in range(3))

        copy = self.temp / "copy.html"
        copy.write_bytes(replaced.read_bytes())
        copy.replace(replaced)
        edited.write_bytes(edited.read_bytes().replace(b"Retry policy", b"Local policy"))
        self.assertIn(b"Local policy", edited.read_bytes())
        legacy.write_bytes(f"<!-- plan-proposal: {legacy.name} -->\nold page".encode())

        expected = {p: p.read_bytes() for p in (replaced, edited, legacy)}
        for path in expected:
            os.utime(path, (1, 1))

        self.run_cli(None, "--fragment")
        self.assertEqual({p: p.read_bytes() for p in expected}, expected)
        self.assertIn("Removed 0", self.run_cli(None, "--clean")[0])
        self.assertEqual({p: p.read_bytes() for p in expected}, expected)

    @unittest.skipUnless(os.name == "posix", "requires POSIX symlink and mode support")
    def test_cleanup_refuses_links_and_shared_directories(self) -> None:
        with patch("webbrowser.get"):
            page = Path(self.run_cli(None, "--open")[0])
        folder = page.parent
        outside = page.rename(self.temp / page.name)
        page.symlink_to(outside)
        self.assertIn("Removed 0", self.run_cli(None, "--clean")[0])
        self.assertTrue(page.is_symlink())
        self.assertTrue(outside.exists())

        folder.chmod(0o755)
        with self.assertRaises(SystemExit):
            self.run_cli(None, "--clean")
        folder.rename(self.temp / "other")
        folder.symlink_to(self.temp, target_is_directory=True)
        with self.assertRaises(SystemExit):
            self.run_cli(None, "--clean")
        self.assertIn("cleanup skipped", self.run_cli(None, "--fragment")[1])
        self.assertTrue(outside.exists())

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
            for flags in [("--fragment", "--open"), ("--op",), ("--clean",), ("--clean", "--open"),
                          ("--headless",), ("--open", "--headless")]:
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
            env = dict(os.environ, TMPDIR=directory, TEMP=directory, TMP=directory)
            invalid = subprocess.run(command, input=b"{}", capture_output=True, env=env)
            self.assertNotEqual(invalid.returncode, 0)
            self.assertFalse(target.exists())

            data = json.dumps({"title": "Retry policy", "items": [self.item]}).encode()
            result = subprocess.run(command, input=data, capture_output=True, check=True, env=env)
            self.assertEqual(Path(result.stdout.decode().strip()), target.resolve())
            self.assertIn("<title>Retry policy</title>", target.read_text(encoding="utf-8"))

            target.write_bytes(b"local edits")
            repeat = subprocess.run(command, input=data, capture_output=True, env=env)
            self.assertNotEqual(repeat.returncode, 0)
            self.assertEqual(target.read_bytes(), b"local edits")
