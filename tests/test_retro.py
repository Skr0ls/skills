import os
import shutil
import stat
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

from skills.retro.scripts import save_retro

SCRIPT = Path(__file__).resolve().parents[1] / "skills/retro/scripts/save_retro.py"
NOTE = "## Keep\n\nPreview → approval → edit.\n".encode()


@unittest.skipUnless(os.name == "posix" and shutil.which("git"), "requires POSIX and Git")
class RetroTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.notes = self.root / ".ai/retros"
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env["HOME"] = str(self.root)

    def cli(self, *args: str, data: bytes = NOTE) -> subprocess.CompletedProcess[bytes]:
        return subprocess.run(
            [sys.executable, "-IBS", SCRIPT, *args], input=data, capture_output=True,
            cwd=self.root, env=self.env,
        )

    def init(self, rule: str = "/.ai/retros/") -> None:
        subprocess.run(["git", "init", "-q"], cwd=self.root, env=self.env, check=True)
        (self.root / ".gitignore").write_text(rule + "\n", encoding="utf-8")

    def test_saves_one_private_note_and_prints_verified_path(self) -> None:
        self.init()
        result = self.cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        path = Path(os.fsdecode(result.stdout).strip())
        self.assertEqual(list(self.notes.iterdir()), [path])
        self.assertRegex(path.name, r"^\d{4}-\d{2}-\d{2}-\d{6}-retro\.md$")
        self.assertEqual(path.read_bytes(), NOTE)
        self.assertEqual(stat.S_IMODE(path.stat().st_mode), 0o600)
        self.assertEqual((self.root / ".gitignore").read_bytes(), b"/.ai/retros/\n")
        self.assertFalse((self.root / ".git/index").exists())

    def test_help_and_invalid_input_do_not_create_directories(self) -> None:
        self.init()
        self.assertEqual(self.cli("--help").returncode, 0)
        self.assertEqual(self.cli("../elsewhere").returncode, 2)
        for data in (b" \n", b"\xff"):
            self.assertEqual(self.cli(data=data).returncode, 2)
        self.assertFalse(self.notes.parent.exists())

    def test_requires_worktree_root_and_ignored_filename(self) -> None:
        self.assertEqual(self.cli().returncode, 2)
        self.init("/.ai/retros/*.txt")
        self.assertEqual(self.cli().returncode, 2)
        self.assertFalse(self.notes.parent.exists())

        child = self.root / "child"
        child.mkdir()
        (child / ".gitignore").write_text(".ai/\n", encoding="utf-8")
        self.root = child
        self.assertEqual(self.cli().returncode, 2)
        self.assertFalse((child / ".ai").exists())

    def test_symlinked_directories_cannot_redirect_a_note(self) -> None:
        self.init()
        target = self.root / "outside"
        target.mkdir()
        for folder in (self.notes.parent, self.notes):
            with self.subTest(folder=folder):
                folder.parent.mkdir(exist_ok=True)
                folder.symlink_to(target, target_is_directory=True)
                self.assertEqual(self.cli().returncode, 2)
                self.assertEqual(list(target.iterdir()), [])
                folder.unlink()

    def test_same_second_collision_preserves_original(self) -> None:
        self.init()
        self.addCleanup(os.chdir, Path.cwd())
        os.chdir(self.root)
        now = datetime(2026, 3, 20, 14, 30)
        original = save_retro.save(NOTE, now)
        with self.assertRaises(FileExistsError):
            save_retro.save(b"replacement", now)
        self.assertEqual(original.read_bytes(), NOTE)
        self.assertEqual(list(self.notes.iterdir()), [original])
