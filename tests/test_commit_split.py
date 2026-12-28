import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "skills/commit-split/scripts/inventory.py"


@unittest.skipUnless(shutil.which("git"), "requires Git")
class InventoryTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("GIT_")}
        self.env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM="1")

    def git(self, *args: str) -> str:
        return subprocess.check_output(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.invalid", *args],
            cwd=self.root, env=self.env, text=True,
        ).strip()

    def baseline(self) -> Path:
        self.git("init", "-q", "-b", "main")
        path = self.root / "sample"
        path.write_bytes(b"base\n")
        self.git("add", "sample")
        self.git("commit", "-qm", "Initial")
        return path

    def run_cli(self) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, SCRIPT], cwd=self.root, env=self.env,
                              capture_output=True, text=True)

    def inventory(self) -> dict[str, object]:
        result = self.run_cli()
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_unborn_branch_lists_all_untracked_files(self) -> None:
        self.git("init", "-q", "-b", "main")
        (self.root / ".gitignore").write_bytes(b"ignored\n")
        self.git("add", ".gitignore")
        (self.root / "ignored").touch()
        names = [f"file {i}" for i in range(35)] + [" leading", "-dash", "résumé"]
        if os.name != "nt":
            names.append("line\nbreak")
        for name in names:
            (self.root / name).touch()

        data = self.inventory()
        self.assertIsNone(data["head"])
        self.assertEqual(data["branch"], "main")
        self.assertEqual(data["staged"], {".gitignore": "A"})
        self.assertEqual(data["untracked"], sorted(names))

    def test_cancelled_changes_are_still_visible_in_both_layers(self) -> None:
        path = self.baseline()
        path.write_bytes(b"staged\n")
        self.git("add", "sample")
        path.write_bytes(b"base\n")
        self.assertEqual(self.git("diff", "HEAD"), "")

        data = self.inventory()
        self.assertEqual(data["head"], self.git("rev-parse", "HEAD"))
        self.assertEqual(data["overlap"], ["sample"])
        self.assertEqual(data["staged"], {"sample": "M"})
        self.assertEqual(data["unstaged"], {"sample": "M"})
        self.assertEqual(self.git("show", ":sample"), "staged")
        self.assertEqual(path.read_bytes(), b"base\n")

    def test_rename_keeps_both_paths_and_recreated_source(self) -> None:
        old = self.baseline()
        self.git("mv", "sample", " new name")
        old.write_bytes(b"replacement\n")
        (self.root / " new name").write_bytes(b"later\n")

        data = self.inventory()
        self.assertEqual(data["renamed_from"], {" new name": "sample"})
        self.assertEqual(data["staged"], {" new name": "R"})
        self.assertEqual(data["unstaged"], {" new name": "M"})
        self.assertEqual(data["untracked"], ["sample"])
        self.assertEqual(data["overlap"], [" new name", "sample"])

    def test_clean_worktree_does_not_refresh_index(self) -> None:
        path = self.baseline()
        earlier = path.stat().st_mtime - 60
        os.utime(path, (earlier, earlier))
        index = self.root / ".git/index"
        before = index.read_bytes()

        data = self.inventory()
        for key in ("staged", "unstaged", "untracked", "overlap", "operations", "conflicts"):
            self.assertFalse(data[key])
        self.assertEqual(index.read_bytes(), before)

    def test_conflicts_and_resolved_merge_still_in_progress(self) -> None:
        path = self.baseline()
        self.git("checkout", "-qb", "side")
        path.write_bytes(b"side\n")
        self.git("commit", "-qam", "Side")
        self.git("checkout", "-q", "main")
        path.write_bytes(b"main\n")
        self.git("commit", "-qam", "Main")
        with self.assertRaises(subprocess.CalledProcessError):
            self.git("merge", "side")

        data = self.inventory()
        self.assertEqual(data["conflicts"], {"sample": "UU"})
        self.assertEqual(data["operations"], ["merge"])
        path.write_bytes(b"main\n")
        self.git("add", "sample")
        data = self.inventory()
        self.assertEqual(data["conflicts"], {})
        self.assertEqual(data["operations"], ["merge"])

    def test_detached_linked_worktree_uses_its_own_markers(self) -> None:
        self.baseline()
        self.git("worktree", "add", "-q", "--detach", "linked")
        self.root /= "linked"
        git_dir = Path(self.git("rev-parse", "--absolute-git-dir"))
        (git_dir / "rebase-merge").mkdir()
        data = self.inventory()
        self.assertIsNone(data["branch"])
        self.assertEqual(data["operations"], ["rebase"])

    def test_missing_repository_or_git_never_looks_clean(self) -> None:
        for path in (self.env["PATH"], ""):
            self.env["PATH"] = path
            result = self.run_cli()
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, "")
            self.assertIn("inventory unavailable", result.stderr)
