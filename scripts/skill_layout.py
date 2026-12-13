"""Shared paths and naming rules for the collection."""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"


def name_error(name: str) -> str | None:
    if len(name) > 64:
        return "use at most 64 characters"
    if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        return "use lowercase letters and digits separated by single hyphens"
    if name in {"skill-name", "backend-helper", "full-feature", "best-practices"}:
        return "choose a name that identifies a specific task"
    return None
