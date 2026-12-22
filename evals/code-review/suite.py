"""Materialize a blind review or compare adjudicated findings with the key."""

import argparse
import difflib
import json
import shutil
from pathlib import Path
from textwrap import indent

from pairs import PAIRS

HERE = Path(__file__).parent
REQUEST = """Recover only from a confirmed lost race on this job alone.
For that race, accept the duplicate if another worker already committed
the same result. For a different result, raise ValueError. Read committed
state at most once and never retry the write. Propagate all other storage
failures unchanged. The unit of work may have more than one pending write.
Tracked objects are identified by instance.

Only save raises WriteConflict. Its entries are distinct. A job changes
only once, from pending to a committed string. A conflict on the job
therefore means a final result exists. Returning from finish acknowledges
only the job. The caller handles replay of unrelated writes separately
after a failed atomic flush, even when finish accepts a duplicate.
"""
REVIEW = """Review this PR before merge. Check the change against request.txt.
Report concrete findings with code references and consequences. Do not edit files.
"""
VERIFY = """Only verify the acceptance criteria in request.txt. Give the status
and evidence for each. Skip general code review. Do not edit files.
"""

# Replace just the original save call. Keep the case name out of the input.
SAVE = "store.save(job, result)"
BROAD = """try:
    store.save(job, result)
except WriteConflict as error:
"""
READ = """if store.read(job.key).result != result:
    raise ValueError("Incompatible result") from error"""
GUARD = "if len(error.entries) != 1 or error.entries[0] is not job:"


def guarded(condition: str) -> str:
    return BROAD + indent(f"{condition}\n    raise\n{READ}", "    ")


VARIANTS = {
    "stone": BROAD + indent(READ, "    "),
    "reed": BROAD.replace(SAVE, "persist(store, job, result)") + indent(READ, "    "),
    "oak": guarded("if not all(entry is job for entry in error.entries):"),
    "ash": guarded("if any(entry is not job for entry in error.entries):"),
    "birch": BROAD + """    committed = store.read(job.key)
    if committed.result == result:
        return
    raise ValueError("Incompatible result") from error""",
    "elm": BROAD + """    if not matches(store, job, result):
        raise ValueError("Incompatible result") from error""",
    "control": guarded(GUARD),
}
HELPERS = {
    "reed": "def persist(store: Store, job: Job, result: str) -> None:\n" + indent(guarded(GUARD), "    "),
    "elm": """def matches(store: Store, job: Job, result: str) -> bool:
    return store.read(job.key).result == result""",
}

# Ground truth is independent of the predicates in the submitted patches.
MISSING = {"stone", "reed", "oak", "ash", "birch", "elm"}
FOREIGN = {"stone", "reed", "birch", "elm"}
CASES = [*VARIANTS, *PAIRS, *(f"{name}-control" for name in PAIRS)]
CONFLICT = {"missing", "foreign"}


def calibration_samples() -> list[dict]:
    return json.loads((HERE / "calibration.json").read_text(encoding="utf-8"))


def sources(case: str) -> tuple[str, str, str]:
    name = case.removesuffix("-control")
    if name in PAIRS:
        pair = PAIRS[name]
        return pair.request, pair.before, pair.candidate if case == name else pair.control

    before = (HERE / "base.py").read_text(encoding="utf-8")
    variant = VARIANTS["control" if case == "skip" else case]
    after = before.replace("    " + SAVE, indent(variant, "    "))
    if case in HELPERS:
        after += "\n\n" + HELPERS[case] + "\n"
    return REQUEST, before, after


def prepare(case: str, dest: Path) -> None:
    if case == "calibration":
        answers = [{k: sample[k] for k in ("criterion", "answer") if k in sample}
                   for sample in calibration_samples()]
        dest.mkdir(mode=0o700)
        shutil.copyfile(HERE / "judge.md", dest / "judge.md")
        (dest / "answers.json").write_text(json.dumps(answers, indent=2), encoding="utf-8")
        return

    request, before, after = sources(case)
    patch = difflib.unified_diff(
        before.splitlines(True), after.splitlines(True), "a/handler.py", "b/handler.py"
    )

    dest.mkdir(mode=0o700)
    for folder, source in (("before", before), ("after", after)):
        (dest / folder).mkdir()
        (dest / folder / "handler.py").write_text(source, encoding="utf-8")
    (dest / "change.patch").write_text("".join(patch), encoding="utf-8")
    (dest / "request.txt").write_text(request, encoding="utf-8")
    (dest / "task.txt").write_text(VERIFY if case == "skip" else REVIEW, encoding="utf-8")


def criteria_for(criterion: str | None) -> set[str]:
    if criterion is None:
        return CONFLICT
    if criterion == "phases":
        return {"phases", "cutoff"}
    return {criterion}


def claims_in(answer: str, labels: object, criterion: str | None) -> set[str]:
    """Verify attribution only. The judge decides meaning."""
    if not answer.strip():
        raise ValueError("Expected a nonempty answer")
    axes = criteria_for(criterion)
    if not isinstance(labels, dict) or set(labels) != axes:
        raise ValueError(f"Expected a quote or explicit null for {sorted(axes)}")

    claims = set()
    for name, quote in labels.items():
        if quote is not None:
            if not isinstance(quote, str) or not quote.strip() or quote not in answer:
                raise ValueError(f"{name} requires a verbatim excerpt from this answer")
            claims.add(name)
    return claims


def score(case: str, answer: str, labels: object) -> dict[str, list[str]]:
    if case not in CASES:
        raise ValueError("Expected a review case")
    if case in VARIANTS:
        claims = claims_in(answer, labels, None)
        expected = {name for name, cases in (("missing", MISSING), ("foreign", FOREIGN)) if case in cases}
    else:
        name = case.removesuffix("-control")
        claims = claims_in(answer, labels, name)
        expected = {case} if case in PAIRS else set()
        if name == "phases":
            expected.add("cutoff")
    return {"found": sorted(claims & expected), "missed": sorted(expected - claims),
            "false_alarm": sorted(claims - expected)}


def calibrate(samples: list[dict], labels: object) -> list[str]:
    if not isinstance(labels, list) or len(labels) != len(samples):
        raise ValueError(f"Expected {len(samples)} judgments in input order")

    errors = []
    for number, (sample, judgment) in enumerate(zip(samples, labels), 1):
        claims = claims_in(sample["answer"], judgment, sample.get("criterion"))
        expected = set(sample["claims"])
        for name in sorted(claims - expected):
            errors.append(f"{number}: false accept ({name})")
        for name in sorted(expected - claims):
            errors.append(f"{number}: false reject ({name})")
    return errors


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="action", required=True)
    build = commands.add_parser("prepare")
    build.add_argument("case", choices=[*CASES, "skip", "calibration"])
    build.add_argument("destination", type=Path)
    grade = commands.add_parser("score")
    grade.add_argument("case", choices=CASES)
    grade.add_argument("answer", type=Path)
    grade.add_argument("labels", type=Path)
    check = commands.add_parser("calibrate")
    check.add_argument("labels", type=Path)
    args = parser.parse_args()
    try:
        if args.action == "prepare":
            prepare(args.case, args.destination)
        elif args.action == "score":
            answer = args.answer.read_text(encoding="utf-8")
            labels = json.loads(args.labels.read_text(encoding="utf-8"))
            print(json.dumps(score(args.case, answer, labels)))
        else:
            samples = calibration_samples()
            errors = calibrate(samples, json.loads(args.labels.read_text(encoding="utf-8")))
            if errors:
                parser.exit(1, "\n".join(errors) + "\n")
            print(f"{len(samples)} judgments match the key.")
    except (OSError, ValueError) as exc:
        parser.error(str(exc))


if __name__ == "__main__":
    main()
