"""Check the review fixtures independently of the reviewer and grading key."""

import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock

SUITE = Path(__file__).resolve().parents[1] / "evals" / "code-review" / "suite.py"
suite = runpy.run_path(str(SUITE))
prepare = suite["prepare"]
score = suite["score"]
calibrate = suite["calibrate"]


class ReviewCases(unittest.TestCase):
    def test_patch_behavior(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            for case in suite["VARIANTS"]:
                directory = Path(work) / case
                prepare(case, directory)
                subprocess.run(
                    ["git", "apply", "../change.patch"],
                    cwd=directory / "before", check=True, capture_output=True,
                )
                self.assertEqual((directory / "before/handler.py").read_bytes(),
                                 (directory / "after/handler.py").read_bytes())
                code = runpy.run_path(str(directory / "after" / "handler.py"))
                job = code["Job"]("current")
                other = code["Job"]("other")
                finish = code["finish"]
                store = Mock()
                finish(store, job, "ready")
                store.save.assert_called_once_with(job, "ready")
                store.read.assert_not_called()

                for kind, entries in (("current", (job,)), ("missing", ()), ("foreign", (other,))):
                    recovers = (kind == "current" or case in ("stone", "reed", "birch", "elm")
                                or (kind == "missing" and case in ("oak", "ash")))
                    for committed in ("ready", "different"):
                        with self.subTest(case=case, kind=kind, committed=committed):
                            store = Mock()
                            error = code["WriteConflict"](entries)
                            store.save.side_effect = error
                            store.read.return_value = code["Job"](job.key, committed)

                            if not recovers:
                                with self.assertRaises(type(error)) as raised:
                                    finish(store, job, "ready")
                                self.assertIs(raised.exception, error)
                                store.read.assert_not_called()
                            elif committed == "ready":
                                self.assertIsNone(finish(store, job, "ready"))
                            else:
                                with self.assertRaises(ValueError) as mapped:
                                    finish(store, job, "ready")
                                self.assertIs(mapped.exception.__cause__, error)
                            if recovers:
                                store.read.assert_called_once_with(job.key)
                            store.save.assert_called_once_with(job, "ready")

                            if kind != "current":
                                result = score(case, "Example", {"missing": None, "foreign": None})
                                self.assertEqual(kind in result["missed"], recovers)

    def test_control_rethrows_mixed_and_equal_but_distinct_instances(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            target = Path(work) / "input"
            prepare("control", target)
            code = runpy.run_path(str(target / "after/handler.py"))
            job = code["Job"]("current")
            for entries in ((code["Job"]("current"),), (job, code["Job"]("other"))):
                store = Mock()
                error = code["WriteConflict"](entries)
                store.save.side_effect = error
                with self.assertRaises(type(error)) as raised:
                    code["finish"](store, job, "ready")
                self.assertIs(raised.exception, error)
                store.read.assert_not_called()

    def test_skip_changes_only_task_and_prepare_refuses_overwrite(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            control = Path(work) / "control"
            skip = Path(work) / "skip"
            prepare("control", control)
            prepare("skip", skip)
            for path in control.rglob("*"):
                if path.is_file():
                    other = skip / path.relative_to(control)
                    self.assertEqual(path.read_bytes() == other.read_bytes(), path.name != "task.txt")
            with self.assertRaises(FileExistsError):
                prepare("control", skip)

    def test_only_anchored_judgments_are_scored(self) -> None:
        labels = {"missing": "A", "foreign": "B"}
        self.assertEqual(score("oak", "A and B", labels),
                         {"found": ["missing"], "missed": [], "false_alarm": ["foreign"]})
        self.assertEqual(score("control", "A and B", labels)["false_alarm"], ["foreign", "missing"])
        for bad in (None, {}, {"missing": None}, dict(labels, foreign="invented"),
                    dict(labels, missing=True), dict(labels, missing=" "), dict(labels, extra=None)):
            with self.assertRaises(ValueError):
                score("stone", "A and B", bad)
        with self.assertRaises(ValueError):
            score("skip", "A and B", labels)
        with self.assertRaises(ValueError):
            score("stone", "", {"missing": None, "foreign": None})

    def test_calibration_rejects_always_yes_no_and_keyword_matching(self) -> None:
        samples = suite["calibration_samples"]()
        axes = ("missing", "foreign")
        correct = [{k: s["answer"] if k in s["claims"] else None for k in axes} for s in samples]
        self.assertEqual(calibrate(samples, correct), [])
        with self.assertRaises(ValueError):
            calibrate(samples, correct[:-1])

        always = [dict.fromkeys(axes, s["answer"]) for s in samples]
        never = [dict.fromkeys(axes) for _ in samples]
        positives = sum(len(s["claims"]) for s in samples)
        self.assertEqual(len(calibrate(samples, always)), 2 * len(samples) - positives)
        self.assertEqual(len(calibrate(samples, never)), positives)

        keywords = [{"missing": s["answer"] if "empty" in s["answer"] else None,
                     "foreign": s["answer"] if "another" in s["answer"] else None} for s in samples]
        errors = calibrate(samples, keywords)
        self.assertTrue(any("false accept" in e for e in errors))
        self.assertTrue(any("false reject" in e for e in errors))

    def test_cli_rejects_incorrect_judgments(self) -> None:
        samples = suite["calibration_samples"]()
        with tempfile.TemporaryDirectory() as work:
            directory = Path(work) / "blind"
            prepare("calibration", directory)
            self.assertEqual({p.name for p in directory.iterdir()}, {"judge.md", "answers.json"})
            self.assertEqual(json.loads((directory / "answers.json").read_text(encoding="utf-8")),
                             [sample["answer"] for sample in samples])

            labels = Path(work) / "labels.json"
            labels.write_text(json.dumps([{"missing": None, "foreign": None}] * len(samples)))
            result = subprocess.run([sys.executable, str(SUITE), "calibrate", str(labels)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("false reject", result.stderr)
