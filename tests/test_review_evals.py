"""Check the review fixtures independently of the reviewer and grading key."""

import asyncio
import itertools
import json
import runpy
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

SUITE = Path(__file__).resolve().parents[1] / "evals" / "code-review" / "suite.py"
with patch.object(sys, "path", [str(SUITE.parent), *sys.path]):
    suite = runpy.run_path(str(SUITE))
prepare = suite["prepare"]
score = suite["score"]
calibrate = suite["calibrate"]


class ReviewCases(unittest.TestCase):
    def test_paired_patches(self) -> None:
        with tempfile.TemporaryDirectory() as work:
            for name in suite["PAIRS"]:
                for case in (name, name + "-control"):
                    directory = Path(work) / case
                    prepare(case, directory)
                    before = directory / "before/handler.py"
                    after = directory / "after/handler.py"
                    with self.subTest(case=case):
                        self.check_behavior(name, runpy.run_path(str(before)), False)
                        subprocess.run(["git", "apply", "../change.patch"], cwd=before.parent,
                                       check=True, capture_output=True)
                        self.assertEqual(before.read_bytes(), after.read_bytes())
                        self.check_behavior(name, runpy.run_path(str(after)), True, case == name)

                        labels = dict.fromkeys(suite["criteria_for"](name))
                        hit = score(case, "Evidence", {**labels, name: "Evidence"})
                        self.assertEqual(hit["found" if case == name else "false_alarm"], [name])
                        expected = ["cutoff"] if name == "phases" else []
                        if case == name:
                            expected.append(name)
                        self.assertEqual(score(case, "Clean", labels)["missed"], expected)
                        with self.assertRaises(ValueError):
                            score(case, "Clean", {**labels, name: "Other"})

    def check_behavior(self, name: str, code: dict, changed: bool, candidate: bool = False) -> None:
        if name == "events":
            batch = [("a", "on"), ("b", "on"), ("a", "off")]
            latest = [("a", "off"), ("b", "on")]
            writes, notifications = [], []
            result = code["ingest"](batch, lambda *x: writes.append(x), lambda *x: notifications.append(x))
            self.assertEqual(result, dict(latest))
            self.assertEqual(writes, latest if changed else batch)
            self.assertEqual(notifications, latest if candidate else batch)
        elif name == "legacy":
            self.assertEqual(code["wait_ms"]({"delay": 5}), 5 if candidate else 5000)
            message = code["enqueue"](25)
            self.assertEqual(code["wait_ms"](message), 25 if changed else 25000)
        elif name == "race":
            draft = code["Draft"]()
            sent = []

            async def save(body: str) -> None:
                sent.append(body)
                if body == "first":
                    draft.edit("second")

            draft.edit("first")
            asyncio.run(draft.flush(save))
            asyncio.run(draft.flush(save))
            self.assertEqual(sent, ["first"] if candidate else ["first", "second"])
            if changed:
                asyncio.run(draft.flush(save))
                self.assertEqual(len(sent), 1 if candidate else 2)
                draft.edit("second")
                asyncio.run(draft.flush(save))
                self.assertEqual(sent[-1], "second")
                self.assertEqual(len(sent), 2 if candidate else 3)
        elif name == "readability":
            receipt = code["receipt"]
            self.assertEqual(receipt(["", "9"], 10), "Subtotal 9\nDue 9")
            expected = "Subtotal 10\nDiscount 1\nDue 9" if changed else "Subtotal 10\nDue 10"
            self.assertEqual(receipt(["4", "6"], 10), expected)
        elif name == "phases":
            rows = [(" A", 90, False), ("a", -10, False), ("b", 85, False), ("b", 13, True)]
            report = code["report"]
            if changed:
                self.assertEqual(report(rows, 79), "1. b 1:25\n2. a 1:20")
                self.assertEqual(report(rows, 80), "1. b 1:25")
            else:
                self.assertEqual(report(rows, 80), "a: 80\nb: 85")
        elif name == "policy":
            for flags in itertools.product((False, True), repeat=7):
                active, suspended, paid, invited, staff, open_day, reserved = flags
                member = code["Member"](active, suspended, paid, invited, staff)
                guest = invited and open_day and not reserved
                allowed = active and not suspended and (paid or (changed and (staff or guest)))
                members = [member, member]
                self.assertEqual(code["admitted"](members, open_day, reserved),
                                 members if allowed else [], flags)
        elif name == "effect":
            entry = code["Entry"]
            entries = [entry("x", 4), entry("z", 1), entry("x", 2), entry("x", 1)]
            balances = {"x": 5}
            selected = code["pick"](entries, balances)
            expected = [entry("x", 4), entry("x", 1)]
            if not changed:
                expected.insert(1, entry("x", 2))
            self.assertEqual(selected, expected)
            self.assertEqual(balances, {"x": 0 if changed else 5})
        else:
            self.fail(name)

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

    def test_readability_control_only_changes_blank_lines(self) -> None:
        for name in ("readability", "phases"):
            pair = suite["PAIRS"][name]
            self.assertEqual(pair.control.count("\n") - pair.candidate.count("\n"), 2)
            self.assertEqual(pair.candidate.replace("\n\n", "\n"), pair.control.replace("\n\n", "\n"))

    def test_effect_control_only_renames_the_private_helper(self) -> None:
        pair = suite["PAIRS"]["effect"]
        self.assertIn("def _has_room(", pair.candidate)
        self.assertEqual(pair.candidate.replace("_has_room", "_try_debit"), pair.control)

    def test_report_defect_is_independent_of_readability(self) -> None:
        answer = "Equality is dropped. Split the phases."
        labels = {"phases": None, "cutoff": "Equality is dropped."}
        self.assertEqual(score("phases", answer, labels),
                         {"found": ["cutoff"], "missed": ["phases"], "false_alarm": []})
        self.assertEqual(score("phases-control", answer, labels),
                         {"found": ["cutoff"], "missed": [], "false_alarm": []})
        labels = {"phases": "Split the phases.", "cutoff": None}
        self.assertEqual(score("phases-control", answer, labels),
                         {"found": [], "missed": ["cutoff"], "false_alarm": ["phases"]})
        with self.assertRaises(ValueError):
            score("phases", answer, {"phases": None})

    def test_each_paired_criterion_rejects_constant_judgments(self) -> None:
        for name in suite["PAIRS"]:
            samples = [s for s in suite["calibration_samples"]() if s.get("criterion") == name]
            with self.subTest(criterion=name):
                axes = suite["criteria_for"](name)
                yes = [dict.fromkeys(axes, s["answer"]) for s in samples]
                no = [dict.fromkeys(axes) for _ in samples]
                self.assertTrue(calibrate(samples, yes))
                self.assertTrue(calibrate(samples, no))
                correct = [{k: s["answer"] if k in s["claims"] else None for k in axes} for s in samples]
                self.assertEqual(calibrate(samples, correct), [])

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
        samples = [s for s in suite["calibration_samples"]() if "criterion" not in s]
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
            blind = json.loads((directory / "answers.json").read_text(encoding="utf-8"))
            self.assertEqual(blind, [{k: v for k, v in s.items() if k != "claims"} for s in samples])

            labels = Path(work) / "labels.json"
            empty = [dict.fromkeys(suite["criteria_for"](s.get("criterion"))) for s in samples]
            labels.write_text(json.dumps(empty))
            result = subprocess.run([sys.executable, str(SUITE), "calibrate", str(labels)],
                                    capture_output=True, text=True)
            self.assertEqual(result.returncode, 1)
            self.assertIn("false reject", result.stderr)
