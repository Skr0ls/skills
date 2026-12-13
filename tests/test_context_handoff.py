import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "skills/context-handoff/scripts"


class HandoffTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def snapshot(self) -> dict[str, object]:
        output = subprocess.check_output(
            [sys.executable, SCRIPTS / "collect_workspace_state.py"], cwd=self.root, env=self.env
        )
        return json.loads(output)

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.root, env=self.env, text=True,
        ).strip()

    def save(self, topic: str, text: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, SCRIPTS / "save_handoff.py", topic], cwd=self.root,
            input=text, capture_output=True, encoding="utf-8", check=False,
        )

    def test_missing_git_and_non_repository(self) -> None:
        self.assertEqual(self.snapshot()["state"], "unavailable")
        self.env["PATH"] = ""
        self.assertEqual(self.snapshot()["state"], "unavailable")

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_git_state_and_private_contents(self) -> None:
        self.git("init", "-q", "-b", "main")
        self.assertIsNone(self.snapshot()["commit"])
        target = self.root / "two words.md"
        target.write_text("first", encoding="utf-8")
        self.git("add", target.name)
        self.git("commit", "-qm", "Initial")
        clean = self.snapshot()
        self.assertEqual(clean["state"], "clean")
        self.assertEqual(clean["branch"], "main")
        self.assertEqual(clean["commit"], self.git("rev-parse", "HEAD"))

        target.write_text("staged", encoding="utf-8")
        self.git("add", target.name)
        target.write_text("PRIVATE_VALUE", encoding="utf-8")
        (self.root / "draft.md").touch()
        dirty = self.snapshot()
        self.assertEqual(dirty["state"], "dirty")
        self.assertEqual(dirty["staged"], [target.name])
        self.assertEqual(dirty["unstaged"], [target.name])
        self.assertEqual(dirty["untracked"], ["draft.md"])
        self.assertNotIn("PRIVATE_VALUE", json.dumps(dirty))

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_unmerged_and_truncated_paths(self) -> None:
        self.git("init", "-q")
        target = self.root / "conflicted file"
        target.write_text("left", encoding="utf-8")
        left = self.git("hash-object", "-w", target.name)
        target.write_text("right", encoding="utf-8")
        right = self.git("hash-object", "-w", target.name)
        subprocess.run(
            ["git", "update-index", "--index-info"], cwd=self.root, env=self.env, check=True,
            text=True, input=f"100644 {left} 2\t{target.name}\n100644 {right} 3\t{target.name}\n",
        )
        for i in range(34):
            (self.root / f"note-{i}").touch()
        result = self.snapshot()
        self.assertEqual(result["conflicts"], [target.name])
        self.assertEqual(result["omitted"], {"untracked": 4})

    def test_save_prints_one_resume_prompt_for_each_unique_path(self) -> None:
        self.root /= "project with spaces"
        self.root.mkdir()
        folder = self.root / ".ai/handoffs"
        for name, body in (("fix", "# Handoff — first\n"), ("fix-2", "Second")):
            result = self.save("fix", body)
            self.assertEqual(result.returncode, 0, result.stderr)
            path = folder / f"{name}.md"
            self.assertEqual(result.stdout, f"Resume from {path}\n")
            if os.name == "posix":
                self.assertEqual(path.stat().st_mode & 0o077, 0)
        self.assertEqual((folder / "fix.md").read_text(encoding="utf-8"), "# Handoff — first\n")
        self.assertEqual((folder / "fix-2.md").read_text(encoding="utf-8"), "Second")

    def test_rejects_bad_topic_or_empty_content_before_writing(self) -> None:
        for topic, body in (("../outside", "note"), ("nested/path", "note"), ("task", " \n")):
            result = self.save(topic, body)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
        self.assertFalse((self.root / ".ai").exists())

    def test_refuses_symlinked_destination(self) -> None:
        (self.root / ".ai").symlink_to(self.root, target_is_directory=True)
        self.assertNotEqual(self.save("task", "note").returncode, 0)
        self.assertFalse((self.root / "handoffs").exists())
