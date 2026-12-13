"""Create one skill from the repository template."""

import argparse

from skill_layout import ROOT, SKILLS, name_error


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name")
    name = parser.parse_args().name
    if error := name_error(name):
        parser.error(error)
    if SKILLS.is_symlink():
        parser.error("skills/ must be a local directory")

    folder = SKILLS / name
    target = folder / "SKILL.md"
    try:
        template = (ROOT / "SKILL_TEMPLATE.md").read_text(encoding="utf-8")
        folder.mkdir(parents=True)
        with target.open("x", encoding="utf-8") as output:
            output.write(template.replace("name: skill-name", f'name: "{name}"', 1))
    except FileExistsError:
        parser.error(f"{folder} already exists")
    except OSError as exc:
        parser.error(str(exc))
    print(f"Created {target}. Replace all [TODO ...] placeholders before validation.")


if __name__ == "__main__":
    main()
