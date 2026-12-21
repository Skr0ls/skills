"""Check portable skill directories without running any skill code."""

import sys
from pathlib import Path

from skill_layout import SKILLS, name_error

try:
    import yaml
    from yaml.nodes import MappingNode, ScalarNode
except ModuleNotFoundError:
    sys.exit("PyYAML is required. Activate the environment described in README.md.")

RESOURCES = {"assets", "references", "scripts"}


def metadata(source: str) -> dict[str, str]:
    # Inspect YAML nodes so duplicate keys cannot silently replace earlier values.
    node = yaml.compose(source, Loader=yaml.SafeLoader)
    if not isinstance(node, MappingNode) or node.tag != "tag:yaml.org,2002:map":
        raise ValueError("frontmatter must be a YAML mapping")
    values: dict[str, str] = {}
    for key, value in node.value:
        if not isinstance(key, ScalarNode) or key.value not in {"name", "description"}:
            raise ValueError("only name and description are allowed in frontmatter")
        if key.value in values:
            raise ValueError(f"duplicate key {key.value}")
        if (
            not isinstance(value, ScalarNode)
            or value.tag != "tag:yaml.org,2002:str"
            or not value.value.strip()
        ):
            raise ValueError(f"{key.value} must be a nonempty string")
        values[key.value] = value.value
    return values


def check_document(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("expected YAML frontmatter between two --- lines")
    end = lines.index("---", 1)
    fields = metadata("\n".join(lines[1:end]))
    if fields.get("name") != path.parent.name:
        raise ValueError("name must match the directory name")
    if "description" not in fields:
        raise ValueError("missing description")
    if len(fields["description"].strip()) > 1024:
        raise ValueError("description exceeds 1024 characters")
    if not any(line.strip() for line in lines[end + 1:]):
        raise ValueError("missing skill instructions")
    if "[TODO" in text:
        raise ValueError("replace the template placeholders")
    return fields["description"]


def check_skill(folder: Path) -> str:
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError("expected a local skill directory")
    if error := name_error(folder.name):
        raise ValueError(error)
    entry = folder / "SKILL.md"
    if entry.is_symlink() or not entry.is_file():
        raise ValueError("missing local SKILL.md")
    for child in folder.iterdir():
        if child.name in {"SKILL.md", ".DS_Store"}:
            continue
        if child.name == "agents" and child.is_dir() and not child.is_symlink():
            policy = child / "openai.yaml"
            if list(child.iterdir()) != [policy] or policy.is_symlink() or not policy.is_file():
                raise ValueError("agents/ may contain only a local openai.yaml")
            continue
        if child.is_symlink() or child.name not in RESOURCES or not child.is_dir():
            raise ValueError(f"unexpected entry {child.name}")
    return check_document(entry)


def skill_folders() -> list[Path]:
    if SKILLS.is_symlink() or not SKILLS.is_dir():
        raise ValueError("Expected a local skills/ directory")
    return [p for p in sorted(SKILLS.iterdir()) if p.name not in {".gitkeep", ".DS_Store"}]


def main() -> int:
    try:
        folders = skill_folders()
    except (OSError, ValueError) as exc:
        print(exc, file=sys.stderr)
        return 1
    failed = 0
    for folder in folders:
        try:
            check_skill(folder)
        except (OSError, ValueError, yaml.YAMLError) as exc:
            print(f"skills/{folder.name}: {exc}", file=sys.stderr)
            failed += 1
    print(f"Checked {len(folders)} skills, {failed} failed.")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
