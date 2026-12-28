import io
import json
import os
import runpy
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SCRIPTS = SKILLS / "grill-me/scripts"
SCRIPT = SCRIPTS / "show_interview.py"


class InterviewTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.temp = Path(temp.name).resolve()
        self.trace = {"title": "Timing", "steps": [
            {"event": "Start", "states": {"Queue": "Waiting"}},
            {"event": "Finish", "states": {"Queue": "Empty"}},
        ]}

    def invoke(self, *args: str, data: object = None) -> str:
        stdin = io.TextIOWrapper(io.BytesIO(json.dumps(data).encode()))
        stdout = io.StringIO()
        with (
            patch.object(sys, "path", [str(SCRIPTS), *sys.path]),
            patch.object(sys, "argv", [str(SCRIPT), *args]),
            patch.object(sys, "stdin", stdin),
            patch("tempfile.gettempdir", return_value=str(self.temp)),
            redirect_stdout(stdout),
            redirect_stderr(io.StringIO()),
        ):
            runpy.run_path(str(SCRIPT), run_name="__main__")
        return stdout.getvalue().strip()

    def test_independent_installs_share_the_same_page_checks(self) -> None:
        self.assertEqual((SCRIPTS / "browser_pages.py").read_bytes(),
                         (SKILLS / "plan-proposal/scripts/browser_pages.py").read_bytes())

    def test_only_open_and_reopen_launch_the_browser(self) -> None:
        with patch("webbrowser.get") as browser:
            page = Path(self.invoke("--open", data=self.trace))
            browser.return_value.open.assert_called_once_with(page.as_uri())
            self.assertIn("postMessage", page.read_text(encoding="utf-8"))

            data = dict(self.trace, title="Another question")
            self.assertEqual(self.invoke("--update", str(page), data=data), str(page))
            self.assertIn("Another question", page.read_text(encoding="utf-8"))
            browser.return_value.open.assert_called_once()

            self.invoke("--reopen", str(page))
            self.assertEqual(browser.return_value.open.call_count, 2)
            browser.return_value.open.assert_called_with(page.as_uri())
            other = Path(self.invoke("--open", data=self.trace))
            self.assertNotEqual(other, page)

            os.utime(page, (1, 1))
            self.invoke("--update", str(other), data=data)
            self.assertFalse(page.exists())
            self.assertTrue(other.is_file())

    def test_headless_snapshots_are_independent_and_do_not_launch_or_refresh(self) -> None:
        with patch("webbrowser.get") as browser:
            first = Path(self.invoke("--headless", data=self.trace))
            second = Path(self.invoke("--headless", data=dict(self.trace, title="Next")))
            self.assertTrue(first.is_absolute())
            self.assertNotEqual(first, second)
            html = first.read_text(encoding="utf-8")
            self.assertIn("<title>Timing</title>", html)
            self.assertNotIn("postMessage", html)
            self.assertIn("<title>Next</title>", second.read_text(encoding="utf-8"))
            with self.assertRaises(SystemExit):
                self.invoke("--headless", "--open", data=self.trace)
            browser.assert_not_called()

    def test_failed_or_untrusted_updates_leave_previous_page_intact(self) -> None:
        with patch("webbrowser.get") as browser:
            page = Path(self.invoke("--open", data=self.trace))
            original = page.read_bytes()
            with self.assertRaises(SystemExit):
                self.invoke("--update", str(page), data={})
            self.assertEqual(page.read_bytes(), original)

            external = self.temp / page.name
            external.write_bytes(original)
            page.write_bytes(original + b"edited")
            for path in (page, external):
                for flag in ("--update", "--reopen"):
                    with self.subTest(path=path, flag=flag), self.assertRaises(SystemExit):
                        self.invoke(flag, str(path), data=self.trace)
            self.assertEqual(page.read_bytes(), original + b"edited")
            self.assertEqual(external.read_bytes(), original)
            self.assertEqual(list(page.parent.iterdir()), [page])
            browser.return_value.open.assert_called_once()

    def test_static_diagram_requires_local_rendering_and_escapes_text(self) -> None:
        data = {"title": "<Flow>", "mermaid": "flowchart LR\n A --> B", "caption": "A & B"}
        with patch("webbrowser.get") as browser, patch("subprocess.run") as run:
            with self.assertRaises(SystemExit):
                self.invoke("--open", data=data)
            run.assert_not_called()
            browser.assert_not_called()

            run.return_value.stdout = b'<svg xmlns="http://www.w3.org/2000/svg"/>'
            page = Path(self.invoke("--open", "--mermaid", data=data))
            html = page.read_text(encoding="utf-8")
            self.assertIn("data:image/svg+xml;base64,", html)
            self.assertIn("&lt;Flow&gt;", html)
            self.assertIn("A &amp; B", html)

            run.side_effect = FileNotFoundError
            with self.assertRaises(SystemExit):
                self.invoke("--update", str(page), "--mermaid", data=data)
            self.assertEqual(page.read_text(encoding="utf-8"), html)
            browser.return_value.open.assert_called_once()
