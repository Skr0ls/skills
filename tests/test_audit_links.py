import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[1] / "skills"
SCRIPT = SKILLS / "readme-audit/scripts/check_links.py"


class AuditLinkTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.docs = self.root / "docs"
        self.docs.mkdir()
        self.readme = self.docs / "README.md"

    def invoke(self, *files: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-IBS", SCRIPT, "--", *files], cwd=self.root,
            capture_output=True, encoding="utf-8",
        )

    def test_selective_installs_get_the_same_checker(self) -> None:
        self.assertEqual(SCRIPT.read_bytes(), (SKILLS / "docs-audit/scripts/check_links.py").read_bytes())

    def test_badge_checks_both_the_image_and_its_destination(self) -> None:
        self.readme.write_bytes(b"[![License](badge.svg)](../LICENSE)\n")
        report, = json.loads(self.invoke("docs/README.md").stdout)
        self.assertEqual([item["path"] for item in report["review"]], ["badge.svg", "../LICENSE"])
        (self.docs / "badge.svg").touch()
        (self.root / "LICENSE").touch()
        report, = json.loads(self.invoke("docs/README.md").stdout)
        self.assertEqual(report["review"], [])
        self.assertEqual(report["found"], 2)

    def test_relative_paths_images_and_used_references(self) -> None:
        (self.root / "logo small.svg").touch()
        (self.docs / "v(1).md").touch()
        self.readme.write_text("""![Logo][brand]
[Guide](v(1).md?test=1#heading "Title") and [here](#top)
[Other](<../logo small.svg>) and [bad](v(1).md/child)
[Oops][missing]

[BRAND]: ../logo%20small.svg
[missing]: wrong.md
[unused]: ignored.md
""", encoding="utf-8")
        result = self.invoke("docs/README.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        report, = json.loads(result.stdout)
        self.assertEqual(report["found"], 4)
        self.assertEqual(report["fragment_lines"], [2])
        self.assertEqual(report["review"], [
            {"line": 3, "path": "v(1).md/child", "reason": "not a directory"},
            {"line": 7, "path": "wrong.md", "reason": "missing"},
        ])

    def test_check_each_source_separately_and_preserve_inputs(self) -> None:
        (self.root / "notes.md").write_bytes(b"[next](docs/README.md)\n")
        self.readme.write_bytes(b"[case](../Notes.md)\n![image](missing.png)\n")
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}

        result = self.invoke("notes.md", "docs/README.md")
        self.assertEqual(result.returncode, 0, result.stderr)
        first, second = json.loads(result.stdout)
        self.assertEqual(first["review"], [])
        self.assertEqual(first["transitions"], [{"line": 1, "to": str(Path("docs/README.md"))}])
        self.assertEqual(second["transitions"], [])
        self.assertEqual([item["reason"] for item in second["review"]], ["case mismatch", "missing"])
        self.assertEqual(before, {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()})

    def test_transitions_keep_distinct_steps_to_the_same_page(self) -> None:
        self.readme.write_bytes(b"[First](../next.md#start)\n[Second](../next.md)\n")
        (self.root / "next.md").touch()
        report, other = json.loads(self.invoke("docs/README.md", "next.md").stdout)
        self.assertEqual(report["transitions"], [
            {"line": 1, "to": "next.md"}, {"line": 2, "to": "next.md"},
        ])
        self.assertEqual(other["transitions"], [])
        self.assertEqual(report["review"], [])

    def test_examples_and_remote_links_do_not_produce_missing_files(self) -> None:
        self.readme.write_text("""`[example](missing.md)` and [web](https://example.org/?private)
\\[escaped](not-a-link.md) and text ](not-a-link.md)

~~~md
![example](missing.svg)
~~~

````
```
[not a link](absent)
````

    [code](absent)

[external](//example.org/file)
""", encoding="utf-8")
        result = self.invoke("docs/README.md")
        report, = json.loads(result.stdout)
        self.assertEqual(report["review"], [])
        self.assertEqual(report["external_skipped"], 2)
        self.assertNotIn("private", result.stdout)

    def test_boundaries_are_left_for_review(self) -> None:
        (self.root / "alias").symlink_to(self.docs, target_is_directory=True)
        self.readme.write_text("""[outside](../../a)
[indirect](../alias/page.md)
[route](/page)
[encoded](%2e%2e/%2e%2e/other)
""", encoding="utf-8")
        report, = json.loads(self.invoke("docs/README.md").stdout)
        self.assertEqual([item["reason"] for item in report["review"]],
                         ["outside root", "symlink", "unsupported path", "outside root"])
        for invalid in ("alias/README.md", "../other.md", "missing.md", "docs", str(self.readme)):
            with self.subTest(path=invalid):
                result = self.invoke("docs/README.md", invalid)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, "")
                self.assertNotIn("Traceback", result.stderr)
