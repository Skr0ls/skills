import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SCRIPT = SKILLS / "grill-me/scripts/render_playback.py"
playback = runpy.run_path(str(SCRIPT))["playback"]


class PlaybackTests(unittest.TestCase):
    def setUp(self) -> None:
        self.first = {"event": "Send", "from": "Client", "to": "Worker", "states": {"Job": "Pending"}}
        self.last = {"event": "Cancel", "states": {"Job": "Gone"}}
        self.trace = {"title": "Race", "steps": [self.first, self.last]}

    def test_individual_installs_ship_the_same_player(self) -> None:
        for path in ("scripts/render_playback.py", "assets/playback.html"):
            self.assertEqual((SKILLS / "plan-proposal" / path).read_bytes(),
                             (SKILLS / "grill-me" / path).read_bytes())

    def test_fragment_escapes_all_fields_and_scopes_each_player(self) -> None:
        attack = '"><script>bad()</script>'
        step = {"event": attack, "from": attack, "to": attack, "states": {attack: attack}}
        data = {"title": attack, "steps": [step, step], "labels": {"play": attack}}
        first = playback(data)
        self.assertNotIn(attack, first)
        self.assertIn("&lt;script&gt;", first)
        self.assertEqual(first.count("<script>"), 1)
        self.assertNotEqual(first.split('id="')[1].split('"')[0],
                            playback(data).split('id="')[1].split('"')[0])

    def test_rejects_missing_states_ambiguous_routes_and_invalid_controls(self) -> None:
        for change in ({"from": "Worker"}, {"to": "Client"}, {"event": ""},
                       {"pause": "false"}, {"states": {}}, {"states": {"Job": None}},
                       {"states": {"Other": "Done"}}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                playback(dict(self.trace, steps=[self.first, {**self.last, **change}]))

        for invalid in (None, {}, dict(self.trace, steps=[self.first]), dict(self.trace, labels=[])):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                playback(invalid)

    def test_cli_writes_only_an_explicit_new_page(self) -> None:
        with tempfile.TemporaryDirectory() as folder:
            target = Path(folder) / "trace.html"

            def invoke(*args: str) -> subprocess.CompletedProcess[str]:
                return subprocess.run([sys.executable, "-B", str(SCRIPT), *args], cwd=folder,
                                      input=json.dumps(self.trace), capture_output=True, encoding="utf-8")

            fragment = invoke("--fragment")
            self.assertEqual(fragment.returncode, 0, fragment.stderr)
            self.assertIn("Pending", fragment.stdout)
            self.assertNotIn("<!doctype", fragment.stdout)
            self.assertNotEqual(invoke("--fragment", str(target)).returncode, 0)
            self.assertNotEqual(invoke("script.py").returncode, 0)
            self.assertFalse(list(Path(folder).iterdir()))

            saved = invoke(str(target))
            self.assertEqual(saved.returncode, 0, saved.stderr)
            self.assertEqual(saved.stdout.strip(), str(target.resolve()))
            page = target.read_bytes()
            self.assertIn(b"<!doctype html>", page)
            self.assertNotEqual(invoke(str(target)).returncode, 0)
            self.assertEqual(target.read_bytes(), page)
