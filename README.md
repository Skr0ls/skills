# Generic agent skills

A personal collection of portable coding skills that work across languages and frameworks.
Each directory under [skills/](skills/) contains one independently usable skill.

## Set up the authoring tools

Use Python 3.10+ and run these commands from the repository root.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
```

Only the repository validator needs PyYAML. Each skill declares any tools it needs in its own instructions.

## Create a skill

```sh
python scripts/new_skill.py readme-audit
```

This example creates `skills/readme-audit/SKILL.md` from the [template](SKILL_TEMPLATE.md).
The command refuses to overwrite an existing directory. Replace every `[TODO ...]` before validation.
Add optional resources only when needed. See [AGENTS.md](AGENTS.md) for authoring rules.

For example, a README audit could use this description.

> Check README instructions against the current repository when asked to find stale setup steps or broken paths. Skip requests to rewrite the README.

Try both “Which setup commands in this README are stale?” and “Rewrite the introduction.”
Only the first should trigger this example. Check that the audit reports evidence and leaves files untouched.

## Check the collection

```sh
python scripts/validate_skills.py
python -m unittest discover
```

The validator checks directory layout, YAML metadata, naming, unfinished placeholders and a nonempty body.
An empty collection is valid. A failed check exits with a nonzero status.
Check trigger quality and task results separately with realistic requests.

## Archived .NET prototypes

Commit `64f7d40` preserves the CQRS command and query generators, tests, examples and a backlog.
The original idea was to generate one request and its handler in one file using local project conventions.
Inspect the backlog with `git show 64f7d40:SKILL_IDEAS.md`.
Before reuse, constrain output paths, handle ambiguous projects and duplicate parameter names,
and review duplicated code and project-specific examples.
