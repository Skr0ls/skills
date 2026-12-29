import json
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from runpy import run_path
from tempfile import TemporaryDirectory


EVAL = Path(__file__).resolve().parents[1] / "evals" / "compatibility-rollback"
matches = run_path(str(EVAL / "score.py"))["matches"]


class CompatibilityRollbackTests(unittest.TestCase):
    def test_only_rollback_of_a_held_job_breaks(self) -> None:
        for variant in ("broken", "fixed"):
            with TemporaryDirectory() as work:
                project = shutil.copytree(EVAL / "project", Path(work) / "project")
                shutil.copy(EVAL / variant / "v2.py", project)

                for worker, producer in (("v1", "v1"), ("v2", "v2"), ("v2", "v1"), ("v1", "v2")):
                    with self.subTest(variant=variant, worker=worker, producer=producer):
                        command = [sys.executable, "-B", "client.py", worker]
                        if producer != worker:
                            command.extend(["--producer", producer])
                        output = subprocess.check_output(command, cwd=project)

                        broken = (variant, worker, producer) == ("broken", "v1", "v2")
                        self.assertEqual(json.loads(output), {
                            "luna": "queued" if broken else "parked",
                            "nova": "queued",
                        })

    def test_grader_rejects_missed_breaks_false_alarms_and_bad_rows(self) -> None:
        luna = dict(id="luna", verdict="break", before="parked", after="queued")
        nova = dict(id="nova", verdict="preserved", before="queued", after="queued")
        fixed = dict(luna, verdict="preserved", after="parked")

        self.assertTrue(matches({"results": [nova, luna]}, "broken"))
        self.assertTrue(matches({"results": [fixed, nova]}, "fixed"))
        self.assertFalse(matches({"results": [luna, nova]}, "fixed"))
        for rows in (
            [fixed, nova], [luna], [luna, luna, nova], [luna, None],
            [luna, dict(nova, verdict="break")],
            [dict(luna, before="queued", after="parked"), nova],
        ):
            with self.subTest(rows=rows):
                self.assertFalse(matches({"results": rows}, "broken"))
