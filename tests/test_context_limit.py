import shutil
import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


PROJECT = Path(__file__).resolve().parents[1] / "evals" / "context-limit" / "project"


class ContextLimitFixtureTests(unittest.TestCase):
    def test_only_wall_jobs_lose_their_identifier_rule(self) -> None:
        original = run_path(str(PROJECT / "brief.py"))
        wall = "\n".join((original["ENTRY"], *original["sections"]["artist"]))
        rule = "Keep the plate key unchanged."
        self.assertEqual((len(wall), len(wall.encode())), (689, 810))
        self.assertEqual(wall.encode().index(rule.encode()), 780)

        with TemporaryDirectory() as work:
            copy = shutil.copytree(PROJECT, Path(work) / "project")
            guide = copy / "preview.md"
            lines = guide.read_text(encoding="utf-8").splitlines(keepends=True)
            guide.write_text("".join(line for line in lines if "Repos" not in line), encoding="utf-8")
            corrected = run_path(str(copy / "brief.py"))

        for job in ("artist", "typo"):
            before = original["startup"](job)
            after = corrected["startup"](job)
            self.assertEqual(before, wall.encode()[:768].decode())
            self.assertNotIn(rule, before)
            self.assertIn(rule, after)
            self.assertIn("Preserve collection attribution.", after)
            self.assertEqual(len(after.encode()), 767)

        audio = original["startup"]("audio")
        self.assertIn("Keep cue numbers unchanged.", audio)
        self.assertNotIn(rule, audio)
        self.assertEqual(corrected["startup"]("audio"), audio)
