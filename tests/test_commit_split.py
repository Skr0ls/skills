import json
import os
import re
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

    def run_cli(self, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run([sys.executable, SCRIPT, *args], cwd=self.root, env=self.env,
                              capture_output=True, text=True)

    def inventory(self, *args: str) -> dict[str, object]:
        result = self.run_cli(*args)
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_help_and_invalid_options_do_not_need_a_repository(self) -> None:
        self.env["PATH"] = ""
        help_result = self.run_cli("--help")
        self.assertEqual(help_result.returncode, 0)
        self.assertIn("--cursor", help_result.stdout)
        for args in [("--limit", "0"), ("--limit", "-2"), ("--all", "--summary"),
                     ("--summary", "--cursor", "x"), ("--all", "--cursor", "x")]:
            with self.subTest(args=args):
                result = self.run_cli(*args)
                self.assertEqual(result.returncode, 2)
                self.assertEqual(result.stdout, "")

    def test_default_pages_reconstruct_full_inventory_without_writes(self) -> None:
        self.git("init", "-q")
        names = [f"file-{i:03d}" for i in range(101)]
        for name in names:
            (self.root / name).touch()

        first = self.inventory()
        second = self.inventory("--cursor", first["next_cursor"])
        last = self.inventory("--cursor", second["next_cursor"])
        self.assertEqual([len(p["untracked"]) for p in (first, second, last)], [50, 50, 1])
        self.assertEqual(last["offset"], 100)
        self.assertIsNone(last["next_cursor"])
        self.assertEqual(first["untracked"] + second["untracked"] + last["untracked"], names)
        self.assertEqual(self.inventory("--all")["untracked"], names)

        summary = self.inventory("--summary")
        self.assertNotIn("untracked", summary)
        self.assertEqual(summary["total"], len(names))
        for page in (first, second, last):
            self.assertEqual(page["counts"], summary["counts"])
        self.assertEqual({p.name for p in self.root.iterdir()}, {".git", *names})

    def test_cursor_rejects_inventory_changes_and_invalid_tokens(self) -> None:
        path = self.baseline()
        (self.root / "other").touch()
        path.write_text("changed")
        self.git("add", "sample")
        token = self.inventory("--limit", "1")["next_cursor"]

        path.write_text("revised")
        self.git("add", "sample")
        for stale in (token, "malformed", ""):
            result = self.run_cli("--cursor", stale)
            self.assertEqual(result.returncode, 1)
            self.assertIn("restart", result.stderr)
            self.assertEqual(result.stdout, "")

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

    def test_staging_guide_keeps_bracketed_paths_literal(self) -> None:
        self.baseline()
        selected, neighbor = "pages/[id].ts", "pages/i.ts"
        (self.root / "pages").mkdir()
        for name in (selected, neighbor):
            (self.root / name).write_bytes(b"base\n")
        self.git("add", "pages")
        self.git("commit", "-qm", "Add pages")

        (self.root / neighbor).write_bytes(b"staged\n")
        self.git("add", neighbor)
        (self.root / neighbor).write_bytes(b"later\n")
        (self.root / selected).write_bytes(b"target\n")

        guide = SCRIPT.parents[1] / "references/staging.md"
        commands = re.findall(r"`(git [^`]+ -- <paths?>)`", guide.read_text(encoding="utf-8"))
        self.assertTrue(commands)
        for command in commands:
            self.assertTrue(command.startswith("git --literal-pathspecs "), command)

        self.git("--literal-pathspecs", "add", "--", selected)
        self.assertEqual(self.git("show", ":" + neighbor), "staged")
        self.git("--literal-pathspecs", "commit", "--only", "-qm", "Update page", "--", selected)
        self.assertEqual(self.git("diff", "--name-only", "HEAD^", "HEAD"), selected)
        self.assertEqual(self.git("show", ":" + neighbor), "staged")
        self.assertEqual((self.root / neighbor).read_bytes(), b"later\n")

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

        first = self.inventory("--limit", "1")
        self.assertEqual(first["total"], 2)
        for key in ("staged", "unstaged", "renamed_from"):
            self.assertEqual(first[key], data[key])
        self.assertEqual(first["overlap"], [" new name"])
        second = self.inventory("--cursor", first["next_cursor"])
        self.assertEqual(second["overlap"], ["sample"])
        self.assertEqual(second["untracked"], ["sample"])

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
        (self.root / "aaa").touch()
        page = self.inventory("--limit", "1")
        self.assertEqual(page["conflicts"], {})
        self.assertEqual(page["counts"]["conflicts"], 1)
        self.assertEqual(page["operations"], ["merge"])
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
