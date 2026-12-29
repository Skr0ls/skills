import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import yaml

ROOT = Path(__file__).resolve().parents[1]
with patch.object(sys, "path", [str(ROOT / "scripts"), *sys.path]):
    from validate_skills import check_skill

SAMPLE = """---
name: readme-audit
description: >-
  Find stale README commands when asked to audit setup instructions.
  Skip requests to rewrite the README.
---

# Workflow

Compare documented commands with the project scripts without executing them.

# Output

Report each stale command with the README line and supporting evidence.
"""


class RoutingTests(unittest.TestCase):
    def test_routing_cases_cover_the_automatic_catalog(self) -> None:
        suite = ROOT / "evals/routing"
        cases = yaml.safe_load((suite / "cases.yaml").read_text(encoding="utf-8"))
        fixtures = json.loads((suite / "fixtures.json").read_text(encoding="utf-8"))
        automatic = {
            path.parent.name for path in (ROOT / "skills").glob("*/SKILL.md")
            if not path.parent.name.startswith("ps-")
        }

        for group, count in (("direct", 1), ("mixed", 2), ("skip", 0)):
            self.assertTrue(cases[group])
            for case in cases[group]:
                with self.subTest(request=case["request"]):
                    self.assertIn(case["fixture"], fixtures)
                    self.assertEqual(len(set(case["expected"])), count)
                    self.assertTrue(set(case["expected"]) <= automatic)

        self.assertEqual({name for case in cases["direct"] for name in case["expected"]}, automatic)


class PluginTests(unittest.TestCase):
    def test_clients_share_plugin_identity_and_version(self) -> None:
        codex = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
        for folder in (".claude-plugin", ".kimi-plugin", ".cursor-plugin"):
            with self.subTest(folder=folder):
                manifest = json.loads((ROOT / folder / "plugin.json").read_text(encoding="utf-8"))
                self.assertEqual(codex["version"], manifest["version"])
                self.assertEqual(codex["name"], manifest["name"])

        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        self.assertEqual(package["version"], codex["version"])
        self.assertEqual(package["name"], f"opencode-{codex['name']}")

        for folder in (".agents/plugins", ".claude-plugin", ".cursor-plugin"):
            with self.subTest(folder=folder):
                path = ROOT / folder / "marketplace.json"
                marketplace = json.loads(path.read_text(encoding="utf-8"))
                self.assertEqual(marketplace["name"], "skr0ls")
                sources = {p["name"]: p["source"] for p in marketplace["plugins"]}
                self.assertIn(codex["name"], sources)
                if folder != ".agents/plugins":
                    self.assertEqual(sources[codex["name"]], "./")

    def test_native_plugins_ship_the_portable_catalog(self) -> None:
        for folder in (".kimi-plugin", ".cursor-plugin"):
            manifest = json.loads((ROOT / folder / "plugin.json").read_text(encoding="utf-8"))
            self.assertEqual(Path(manifest["skills"]), Path("skills"))

        package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
        entry = Path(package["exports"]["."])
        self.assertTrue((ROOT / entry).is_file())
        self.assertIn(entry.as_posix(), package["files"])
        self.assertIn("skills/*/SKILL.md", package["files"])
        self.assertNotIn("skills", package["files"])
        self.assertNotIn(".agents", package["files"])

    def test_codex_menu_labels_and_starter_prompts(self) -> None:
        labels = set()
        for entry in (ROOT / "skills").glob("*/SKILL.md"):
            name = entry.parent.name
            with self.subTest(skill=name):
                path = entry.parent / "agents/openai.yaml"
                ui = yaml.safe_load(path.read_text(encoding="utf-8"))["interface"]
                label = ui["display_name"]
                self.assertNotIn(label, labels)
                labels.add(label)

                # Keep the English labels visible in the 80-column Codex CLI picker.
                self.assertLessEqual(len(label), 27)
                self.assertLessEqual(len(ui["short_description"]), 39)
                self.assertIn(f"$portable-skills:{name} ", ui["default_prompt"])
                if name.startswith("ps-"):
                    self.assertTrue(label.startswith(name + " "))

    def test_workflows_are_opt_in_and_install_all_stages(self) -> None:
        skills = ROOT / "skills"
        workflows = {
            "ps-design": ("grill-me", "plan-proposal"),
            "ps-debug": ("root-cause-analysis", "test-writer"),
            "ps-refactor": ("change-impact-analysis", "refactoring-safety"),
            "ps-review": ("code-review", "implementation-verification"),
            "ps-feedback": ("review-triage", "implementation-verification"),
            "ps-ship": ("code-review", "implementation-verification", "commit-split"),
        }
        self.assertCountEqual(workflows, [p.parent.name for p in skills.glob("ps-*/SKILL.md")])
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        installs = re.findall(r"^npx skills add Skr0ls/skills/skills --skill (ps-.*)$", readme, re.M)
        self.assertCountEqual(installs, [" ".join((name, *stages)) for name, stages in workflows.items()])

        for name, stages in workflows.items():
            with self.subTest(workflow=name):
                workflow = skills / name
                policy = yaml.safe_load((workflow / "agents/openai.yaml").read_text(encoding="utf-8"))
                self.assertIs(policy["policy"]["allow_implicit_invocation"], False)

                instructions = (workflow / "SKILL.md").read_text(encoding="utf-8")
                fields = yaml.safe_load(instructions.split("---", 2)[1])
                self.assertIs(fields["disable-model-invocation"], True)
                self.assertTrue(fields["argument-hint"].strip())
                for stage in stages:
                    self.assertIn(stage, instructions)
                    self.assertTrue((skills / stage / "SKILL.md").is_file())


class CatalogTests(unittest.TestCase):
    def test_portable_skills_match_catalog_and_examples(self) -> None:
        names = [entry.parent.name for entry in (ROOT / "skills").glob("*/SKILL.md")]
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        catalog = readme.partition("## Skill catalog\n")[2].partition("\n## ")[0]
        rows = re.findall(r"^\|\s*\[([^]]+)\]\(([^)]+)\).*\[Try it\]\(([^)]+)\)", catalog, re.M)

        self.assertRegex(readme.partition("\n## ")[0], rf"\b{len(names)} skills\b")
        self.assertCountEqual(rows, [
            (name, f"skills/{name}/SKILL.md", f"docs/examples.md#try-{name}") for name in names
        ])

        examples = (ROOT / "docs/examples.md").read_text(encoding="utf-8")
        headings = re.findall(r"^## Try (.+)$", examples, re.M)
        self.assertCountEqual(headings, names)
        for name in names:
            with self.subTest(skill=name):
                section = examples.partition(f"## Try {name}\n")[2].partition("\n## ")[0]
                self.assertRegex(section, rf"\]\(\.\./skills/{name}/(?:SKILL\.md)?\)")
                self.assertRegex(section, r"(?m)^> \S")


class MaintainerSkillTests(unittest.TestCase):
    def test_maintainer_skills_are_internal(self) -> None:
        entries = list((ROOT / ".agents" / "skills").rglob("SKILL.md"))
        self.assertTrue(entries)
        for entry in entries:
            with self.subTest(path=entry):
                header, separator, _ = entry.read_text(encoding="utf-8").partition("\n---\n")
                self.assertTrue(header.startswith("---\n") and separator)
                self.assertEqual(yaml.safe_load(header).get("metadata"), {"internal": "true"})


class SkillToolTests(unittest.TestCase):
    def setUp(self) -> None:
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.skills = self.root / "skills"
        self.skills.mkdir()
        self.folder = self.skills / "readme-audit"
        self.entry = self.folder / "SKILL.md"
        shutil.copy(ROOT / "SKILL_TEMPLATE.md", self.root)
        shutil.copytree(
            ROOT / "scripts", self.root / "scripts", ignore=shutil.ignore_patterns("__pycache__")
        )

    def cli(self, script: str, *args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, self.root / "scripts" / script, *args],
            cwd=self.root, capture_output=True, text=True, check=False,
        )

    def validate(self, success: bool) -> str:
        result = self.cli("validate_skills.py")
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stderr

    def test_empty_collection(self) -> None:
        (self.skills / ".gitkeep").touch()
        self.validate(True)

    def test_overlap_prioritizes_triggers_and_ignores_exclusions_and_bodies(self) -> None:
        for name, description in {
            "draft": 'Draft CSV reports. Use for "preview". Skip file deletion.',
            "sample": 'Show rows. Use for "Preview". Skip file deletion.',
            "guide": "Explain CSV reports. Skip file deletion.",
            "cleanup": "Handle file deletion.",
        }.items():
            folder = self.skills / name
            folder.mkdir()
            (folder / "SKILL.md").write_text(
                f"---\nname: {name}\ndescription: {description}\n---\nShared body text.\n",
                encoding="utf-8",
            )

        result = self.cli("skill_overlap.py")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.splitlines()[:3], [
            "Skills: 4 | Pairs compared: 6 | Lexical candidates: 2",
            'draft / sample — "preview"',
            "draft / guide — csv, reports",
        ])
        self.assertIn("Skip file deletion.", result.stdout)

        focused = self.cli("skill_overlap.py", "sample")
        self.assertIn("Pairs compared: 3 | Lexical candidates: 1", focused.stdout)
        self.assertNotIn("draft / guide", focused.stdout)
        self.assertNotEqual(self.cli("skill_overlap.py", "missing").returncode, 0)

    def test_overlap_rejects_invalid_input_without_printing_partial_results(self) -> None:
        self.folder.mkdir()
        self.entry.write_text(SAMPLE.replace("description:", "name: duplicate\ndescription:"))
        result = self.cli("skill_overlap.py")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("duplicate key name", result.stderr)
        self.assertEqual(result.stdout, "")

    def test_create_complete_and_revalidate(self) -> None:
        result = self.cli("new_skill.py", self.folder.name)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(list(self.folder.iterdir()), [self.entry])
        self.assertIn("placeholder", self.validate(False))
        self.entry.write_text(SAMPLE, encoding="utf-8")
        for resource in ("assets", "references", "scripts"):
            (self.folder / resource).mkdir()
        self.validate(True)

    def test_refuses_overwrite(self) -> None:
        self.folder.mkdir()
        self.entry.write_text(SAMPLE, encoding="utf-8")
        result = self.cli("new_skill.py", self.folder.name)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(self.entry.read_text(encoding="utf-8"), SAMPLE)

    def test_rejects_bad_names_before_writing(self) -> None:
        invalid = ("../escape", str(self.root / "escape"), "bad--name", "MixedCase", "skill-name", "x" * 65)
        for name in invalid:
            with self.subTest(name=name):
                self.assertNotEqual(self.cli("new_skill.py", name).returncode, 0)
        self.assertFalse((self.root / "escape").exists())
        self.assertEqual(list(self.skills.iterdir()), [])

    def test_rejects_symlinked_collection(self) -> None:
        self.skills.rmdir()
        self.skills.symlink_to(self.root, target_is_directory=True)
        self.assertNotEqual(self.cli("new_skill.py", self.folder.name).returncode, 0)
        self.assertFalse((self.root / self.folder.name).exists())
        self.validate(False)

    def test_reports_multiple_invalid_folders(self) -> None:
        self.folder.mkdir()
        (self.skills / "Bad_Name").mkdir()
        errors = self.validate(False)
        self.assertIn(self.folder.name, errors)
        self.assertIn("Bad_Name", errors)

    def test_rejects_unexpected_resource(self) -> None:
        self.folder.mkdir()
        self.entry.write_text(SAMPLE, encoding="utf-8")
        (self.folder / "vendor").mkdir()
        self.assertIn("vendor", self.validate(False))

    def test_resource_links_follow_nested_guides_and_ignore_examples(self) -> None:
        guide = self.folder / "references/staging.md"
        guide.parent.mkdir(parents=True)
        self.entry.write_text(SAMPLE + """
[Guide](references/staging.md#paths) and [external](https://example.org).
`[Example](references/missing.md)`

~~~
[Example](scripts/missing.py)
~~~
""", encoding="utf-8")
        self.assertIn("references/staging.md", self.validate(False))

        guide.write_text("![diagram][d] [back](../SKILL.md) [local](#paths)\n\n"
                         "[d]: ../assets/plan%20example.svg\n", encoding="utf-8")
        self.assertIn("references/staging.md", self.validate(False))
        assets = self.folder / "assets"
        assets.mkdir()
        (assets / "plan example.svg").touch()
        self.validate(True)

    def test_resource_paths_require_exact_local_files(self) -> None:
        scripts = self.folder / "scripts"
        scripts.mkdir(parents=True)
        (scripts / "run.py").write_text("raise RuntimeError", encoding="utf-8")
        (scripts / "alias").symlink_to(self.root, target_is_directory=True)
        for path in ("Scripts/run.py", "scripts/Run.py", "scripts", "scripts/alias/SKILL_TEMPLATE.md",
                     "scripts/run.py/../run.py", "../../SKILL_TEMPLATE.md",
                     "scripts/%2e%2e/../../SKILL_TEMPLATE.md"):
            with self.subTest(path=path):
                self.entry.write_text(SAMPLE + f"\n[run]({path})\n", encoding="utf-8")
                with self.assertRaisesRegex(ValueError, r"^SKILL\.md:"):
                    check_skill(self.folder)

        self.entry.write_text(SAMPLE + "\nRun `python3 <skill-dir>/scripts/run.py --help`.\n",
                              encoding="utf-8")
        self.validate(True)
        (scripts / "run.py").unlink()
        self.assertIn("scripts/run.py", self.validate(False))

    def test_checks_agent_metadata_layout(self) -> None:
        self.folder.mkdir()
        self.entry.write_text(SAMPLE, encoding="utf-8")
        agents = self.folder / "agents"
        agents.mkdir()
        ui = agents / "openai.yaml"
        self.assertIn("agents/", self.validate(False))
        ui.write_text("policy: {allow_implicit_invocation: false}", encoding="utf-8")
        self.assertIn("interface", self.validate(False))
        shutil.copyfile(ROOT / "skills/readme-audit/agents/openai.yaml", ui)
        self.validate(True)
        with ui.open("a", encoding="utf-8") as output:
            output.write("policy: {allow_implicit_invocation: false}\n")
        self.assertIn("allow implicit invocation", self.validate(False))
        (agents / "extra.yaml").touch()
        self.assertIn("agents/", self.validate(False))

    def test_workflows_require_explicit_invocation_and_menu_metadata(self) -> None:
        command = self.skills / "ps-review"
        shutil.copytree(ROOT / "skills/ps-review", command)
        self.validate(True)

        entry = command / "SKILL.md"
        original = entry.read_text(encoding="utf-8")
        for flag in ("false", '"true"', "yes"):
            entry.write_text(original.replace("invocation: true", f"invocation: {flag}"), encoding="utf-8")
            with self.subTest(flag=flag), self.assertRaisesRegex(ValueError, "disable-model-invocation"):
                check_skill(command)

        entry.write_text(re.sub(r"(?m)^argument-hint: .*\n", "", original), encoding="utf-8")
        self.assertIn("argument-hint", self.validate(False))
        entry.write_text(original, encoding="utf-8")

        path = command / "agents/openai.yaml"
        ui = yaml.safe_load(path.read_text(encoding="utf-8"))
        for field in ("short_description", "display_name", "default_prompt"):
            broken = {**ui, "interface": {**ui["interface"], field: " "}}
            path.write_text(yaml.safe_dump(broken), encoding="utf-8")
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                check_skill(command)

        ui["policy"]["allow_implicit_invocation"] = True
        path.write_text(yaml.safe_dump(ui), encoding="utf-8")
        self.assertIn("implicit invocation", self.validate(False))

    def test_skill_size_counts_frontmatter_utf8_and_line_endings(self) -> None:
        self.folder.mkdir()
        content = (SAMPLE.replace("\n", "\r\n") + "Résumé").encode("utf-8")
        self.entry.write_bytes(content.ljust(8000, b"x"))
        self.validate(True)

        self.entry.write_bytes(content.ljust(8001, b"x"))
        self.assertIn("SKILL.md is 8001 bytes", self.validate(False))

    def test_rejects_incomplete_or_invalid_documents(self) -> None:
        documents = {
            "empty": "",
            "plain-text": "plain text",
            "unclosed-frontmatter": "---\nname: readme-audit\n",
            "wrong-name": SAMPLE.replace("readme-audit", "another-skill"),
            "long-description": SAMPLE.replace("Find stale", "x" * 1025),
            "duplicate-key": SAMPLE.replace("description:", "name: readme-audit\ndescription:"),
            "extra-key": SAMPLE.replace("description:", "vendor: true\ndescription:"),
            "command-hint": SAMPLE.replace("description:", "argument-hint: target\ndescription:"),
            "command-flag": SAMPLE.replace("description:", "disable-model-invocation: true\ndescription:"),
            "internal": SAMPLE.replace("description:", 'metadata: {internal: "true"}\ndescription:'),
            "invalid-yaml": SAMPLE.replace("description: >-", "description: ["),
            "missing-description": "---\nname: readme-audit\n---\nBody",
            "blank-description": "---\nname: readme-audit\ndescription: ' '\n---\nBody",
            "list-description": "---\nname: readme-audit\ndescription: [one, two]\n---\nBody",
            "missing-body": "---\nname: readme-audit\ndescription: Audit docs\n---\n",
        }
        for name, document in documents.items():
            folder = self.skills / name
            folder.mkdir()
            (folder / "SKILL.md").write_text(document.replace("readme-audit", name), encoding="utf-8")

        errors = self.validate(False)
        for name in documents:
            with self.subTest(name=name):
                self.assertIn(f"skills/{name}:", errors)
