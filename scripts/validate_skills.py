"""Check portable skill directories without running any skill code."""

import os
import re
import sys
from collections.abc import Iterator
from pathlib import Path
from urllib.parse import unquote, urlsplit

from skill_layout import SKILLS, name_error

try:
    import yaml
    from markdown_it import MarkdownIt
    from yaml.nodes import MappingNode, ScalarNode
except ModuleNotFoundError:
    sys.exit("Install requirements.txt in the environment described in README.md.")

MARKDOWN = MarkdownIt()
RESOURCES = {"assets", "references", "scripts"}
MAX_SKILL_BYTES = 8000  # Codex CLI 0.177.4 truncates explicit skill loads here.


def metadata(source: str, *, workflow: bool) -> dict[str, str]:
    # Inspect YAML nodes so duplicate keys cannot silently replace earlier values.
    node = yaml.compose(source, Loader=yaml.SafeLoader)
    if not isinstance(node, MappingNode) or node.tag != "tag:yaml.org,2002:map":
        raise ValueError("frontmatter must be a YAML mapping")
    allowed = {"name", "description"}
    if workflow:
        allowed.update({"argument-hint", "disable-model-invocation"})

    values: dict[str, str] = {}
    for key, value in node.value:
        if not isinstance(key, ScalarNode) or key.value not in allowed:
            raise ValueError(f"unexpected frontmatter key, allowed keys: {sorted(allowed)}")
        if key.value in values:
            raise ValueError(f"duplicate key {key.value}")
        if key.value == "disable-model-invocation":
            if value.tag != "tag:yaml.org,2002:bool" or value.value != "true":
                raise ValueError("disable-model-invocation must be true")
            values[key.value] = value.value
            continue
        if (
            not isinstance(value, ScalarNode)
            or value.tag != "tag:yaml.org,2002:str"
            or not value.value.strip()
        ):
            raise ValueError(f"{key.value} must be a nonempty string")
        values[key.value] = value.value
    if workflow and not allowed.issubset(values):
        raise ValueError(f"missing workflow fields: {sorted(allowed - values.keys())}")
    return values


def check_document(path: Path) -> str:
    size = path.stat().st_size
    if size > MAX_SKILL_BYTES:
        raise ValueError(
            f"SKILL.md is {size} bytes (limit {MAX_SKILL_BYTES}). "
            "Shorten it or move optional details into references/."
        )

    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()
    if not lines or lines[0] != "---" or "---" not in lines[1:]:
        raise ValueError("expected YAML frontmatter between two --- lines")
    end = lines.index("---", 1)
    fields = metadata("\n".join(lines[1:end]), workflow=path.parent.name.startswith("ps-"))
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
    check_resources(path, "\n".join(lines[end + 1:]))
    return fields["description"]


def resource_links(text: str) -> Iterator[str]:
    for block in MARKDOWN.parse(text):
        for token in block.children or [block]:
            if token.type in {"link_open", "image"}:
                url = urlsplit(str(token.attrs["href" if token.type == "link_open" else "src"]))
                if url.path and not url.scheme and not url.netloc:
                    yield unquote(url.path)
            elif token.type in {"code_inline", "fence", "code_block"}:
                # Only the explicit skill-directory placeholder denotes a resource in code.
                yield from re.findall(r"""<skill-dir>/[^\s"'<>]+""", token.content)


def resource_file(root: Path, source: Path, link: str) -> Path:
    target = root if link.startswith("<skill-dir>/") else source.parent
    for name in link.removeprefix("<skill-dir>/").split("/"):
        if not target.is_dir():
            raise ValueError(f"{source.relative_to(root)}: expected a directory in {link!r}")
        if name == ".":
            continue
        if name == "..":
            if target == root:
                raise ValueError(f"{source.relative_to(root)}: resource escapes skill: {link!r}")
            target = target.parent
            continue

        # Compare actual entries even on case-insensitive filesystems. Never follow links.
        if name not in os.listdir(target):
            raise ValueError(f"{source.relative_to(root)}: missing or mis-cased resource {link!r}")
        target /= name
        if target.is_symlink():
            raise ValueError(f"{source.relative_to(root)}: symlink in resource {link!r}")

    if not target.is_file():
        raise ValueError(f"{source.relative_to(root)}: expected a file at {link!r}")
    return target


def check_resources(entry: Path, body: str) -> None:
    root = entry.parent
    pending = [entry]
    seen = {entry}
    while pending:
        source = pending.pop()
        text = body if source == entry else source.read_text(encoding="utf-8")
        for link in resource_links(text):
            target = resource_file(root, source, link)
            if target.suffix.lower() == ".md" and target not in seen:
                seen.add(target)
                pending.append(target)


def check_skill_ui(path: Path, *, workflow: bool) -> None:
    agent = yaml.safe_load(path.read_text(encoding="utf-8"))
    if not isinstance(agent, dict) or not isinstance(agent.get("interface"), dict):
        raise ValueError("openai.yaml requires an interface")
    for field in ("display_name", "short_description", "default_prompt"):
        value = agent["interface"].get(field)
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"openai.yaml requires a nonempty interface.{field}")

    policy = agent.get("policy", {})
    allow_implicit = not workflow
    if not isinstance(policy, dict) or policy.get("allow_implicit_invocation", True) is not allow_implicit:
        action = "disable" if workflow else "allow"
        raise ValueError(f"openai.yaml must {action} implicit invocation")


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
            ui = child / "openai.yaml"
            if list(child.iterdir()) != [ui] or ui.is_symlink() or not ui.is_file():
                raise ValueError("agents/ may contain only a local openai.yaml")
            continue
        if child.is_symlink() or child.name not in RESOURCES or not child.is_dir():
            raise ValueError(f"unexpected entry {child.name}")
    description = check_document(entry)
    workflow = folder.name.startswith("ps-")
    if workflow or (folder / "agents").exists():
        check_skill_ui(folder / "agents/openai.yaml", workflow=workflow)
    return description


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
