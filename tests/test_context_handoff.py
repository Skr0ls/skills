import io
import json
import os
import runpy
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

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
            input=text, capture_output=True, encoding="utf-8", check=False, env=self.env,
        )

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_clean_snapshot_leaves_index_unchanged(self) -> None:
        self.git("init", "-q")
        target = self.root / "same"
        target.write_text("unchanged", encoding="utf-8")
        self.git("add", target.name)
        self.git("commit", "-qm", "Initial")

        # Stale stat data lets an ordinary git status refresh the index without changing its output.
        earlier = target.stat().st_mtime - 60
        os.utime(target, (earlier, earlier))
        index = self.root / ".git/index"
        before = index.read_bytes()

        result = self.snapshot()

        self.assertEqual(result["state"], "clean")
        self.assertEqual(index.read_bytes(), before)

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_snapshot_keeps_leading_space(self) -> None:
        self.git("init", "-q")
        target = self.root / " leading space.md"
        target.touch()

        result = self.snapshot()

        self.assertEqual(result["untracked"], [target.name])

    def test_missing_git_and_non_repository(self) -> None:
        self.assertEqual(self.snapshot()["state"], "unavailable")
        self.env["PATH"] = ""
        self.assertEqual(self.snapshot()["state"], "unavailable")

    def test_help_and_unknown_flags_skip_collection(self) -> None:
        for flag, code in [("--help", 0), ("--unknown", 2)]:
            with self.subTest(flag=flag):
                result = subprocess.run(
                    [sys.executable, SCRIPTS / "collect_workspace_state.py", flag],
                    cwd=self.root, capture_output=True, text=True,
                )
                self.assertEqual(result.returncode, code)
                self.assertNotIn("captured_at", result.stdout)
                if code == 0:
                    self.assertIn("omitted", result.stdout)

    def test_git_timeout_prints_unavailable_snapshot(self) -> None:
        output = io.StringIO()
        timeout = subprocess.TimeoutExpired("git status", 15)
        with (
            patch.object(sys, "argv", ["collect_workspace_state.py"]),
            patch("subprocess.run", side_effect=timeout),
            redirect_stdout(output),
        ):
            runpy.run_path(str(SCRIPTS / "collect_workspace_state.py"), run_name="__main__")

        result = json.loads(output.getvalue())
        self.assertIsInstance(result.get("captured_at"), str)
        captured_at = datetime.fromisoformat(result.pop("captured_at"))
        self.assertEqual(captured_at.tzinfo, timezone.utc)
        self.assertEqual(result, {"state": "unavailable"})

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
    def test_recreated_staged_deletion_appears_in_both_categories(self) -> None:
        self.git("init", "-q")
        target = self.root / "recreated.md"
        target.touch()
        self.git("add", target.name)
        self.git("commit", "-qm", "Initial")
        self.git("rm", target.name)
        target.write_text("replacement", encoding="utf-8")

        result = self.snapshot()

        self.assertEqual(result["staged"], [target.name])
        self.assertEqual(result["untracked"], [target.name])
        self.assertEqual(result["unstaged"], [])

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_staged_move_preserves_both_paths(self) -> None:
        self.git("init", "-q")
        self.git("config", "status.renames", "true")
        original = self.root / "original.md"
        original.write_text("unchanged", encoding="utf-8")
        self.git("add", original.name)
        self.git("commit", "-qm", "Initial")
        moved = "moved\nfile.md" if os.name == "posix" else "moved file.md"
        self.git("mv", original.name, moved)

        result = self.snapshot()

        self.assertCountEqual(result["staged"], [moved, original.name])
        self.assertEqual(result["unstaged"], [])
        self.assertEqual(result["untracked"], [])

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

        staged = [f"staged-{i:02}.md" for i in range(31)]
        for name in staged:
            (self.root / name).touch()
        self.git("add", "--", *staged)
        (self.root / staged[-1]).write_text("worktree edit", encoding="utf-8")

        untracked = [f"notes/note-{i:02}.md" for i in range(34)]
        (self.root / "notes").mkdir()
        for name in untracked:
            (self.root / name).touch()

        result = self.snapshot()

        self.assertEqual(result["conflicts"], [target.name])
        self.assertEqual(result["staged"], staged[:30])
        self.assertEqual(result["unstaged"], [staged[-1]])
        self.assertEqual(result["untracked"], untracked[:30])
        self.assertEqual(result["omitted"], {"staged": 1, "untracked": 4})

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

    @unittest.skipUnless(shutil.which("git"), "requires Git")
    def test_save_records_head_at_each_save_without_touching_the_index(self) -> None:
        self.git("init", "-q")
        folder = self.root / ".ai/handoffs"
        self.assertEqual(self.save("new", "No commits").returncode, 0)
        self.assertEqual((folder / "new.md").read_bytes(), b"No commits")

        for topic, title in (("first", "# Handoff — test\n\n"), ("second", "")):
            self.git("commit", "--allow-empty", "-qm", topic)
            commit = self.git("rev-parse", "HEAD")
            target = self.root / "draft"
            target.write_text(topic, encoding="utf-8")
            self.git("add", target.name)
            index = self.root / ".git/index"
            before = index.read_bytes()

            result = self.save(topic, title + "Next step\n")

            path = folder / f"{topic}.md"
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stdout, f"Resume from {path}\n")
            expected = f"{title}Git HEAD at save time: `{commit}`\n\nNext step\n"
            self.assertEqual(path.read_bytes(), expected.encode("utf-8"))
            self.assertEqual(index.read_bytes(), before)

    def test_save_without_git_preserves_input(self) -> None:
        self.env["PATH"] = ""
        result = self.save("offline", "Local note")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual((self.root / ".ai/handoffs/offline.md").read_bytes(), b"Local note")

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
