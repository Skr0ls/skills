#!/usr/bin/env python3
"""
Generate a CQRS command record + handler class for MediatR or DispatchR.

Usage:
    python generate_command_handler.py \\
        --name CreateOrder \\
        --response Guid \\
        --mediator mediatr \\
        --namespace Acme.Orders \\
        [--feature-path Orders/CreateOrder] \\
        [--architecture vsa|clean] \\
        [--output-dir ./src/Acme.Orders]

Prints the generated C# source to stdout.
Use --write to write directly to the resolved output path.
"""
import argparse
from dataclasses import dataclass
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path


UNIT_ALIASES = {"void", "unit", "Unit"}
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")

# ---------------------------------------------------------------------------
# Templates
# ---------------------------------------------------------------------------

BASE_TEMPLATE = """\
using System;
using System.Threading;
using System.Threading.Tasks;
using {mediator_using};

namespace {namespace};

{access_modifier} record {name}Command({ctor_params})
    : {request_interface};

{access_modifier} sealed class {name}CommandHandler : {handler_interface}
{{
{fields}
    public {name}CommandHandler({handler_params})
    {{
{assignments}
    }}

    public {handle_return} Handle({name}Command request, CancellationToken cancellationToken)
    {{
        // TODO: implement domain logic
        throw new NotImplementedException();
    }}
}}
"""


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ProjectContext:
    start_path: Path
    project_dir: Path
    csproj: Path | None


@dataclass(frozen=True)
class CommandField:
    type_name: str
    name: str


@dataclass(frozen=True)
class DependencySpec:
    type_name: str
    parameter_name: str

    @property
    def field_name(self) -> str:
        return f"_{self.parameter_name}"


def normalize_start_path(start: Path) -> Path:
    return start if start.is_dir() else start.parent


def find_nearest_csproj(start: Path) -> Path | None:
    current = normalize_start_path(start)
    for directory in [current, *current.parents]:
        matches = sorted(directory.glob("*.csproj"))
        if matches:
            return matches[0]
    return None


def find_fallback_csproj(start: Path) -> Path | None:
    current = normalize_start_path(start)
    matches = sorted(current.rglob("*.csproj"), key=lambda path: (len(path.parts), str(path)))
    return matches[0] if matches else None


def find_architecture_root(start: Path) -> Path | None:
    current = normalize_start_path(start)
    for directory in [current, *current.parents]:
        if (directory / "Features").is_dir() or (directory / "Application").is_dir():
            return directory
    return None


def resolve_project_context(start: Path) -> ProjectContext:
    current = normalize_start_path(start)
    csproj = find_nearest_csproj(current)
    if csproj is None:
        csproj = find_fallback_csproj(current)

    if csproj is not None:
        return ProjectContext(start_path=current, project_dir=csproj.parent, csproj=csproj)

    project_dir = find_architecture_root(current) or current
    return ProjectContext(start_path=current, project_dir=project_dir, csproj=None)


def parse_csproj(csproj: Path | None) -> ET.ElementTree | None:
    if csproj is None:
        return None
    try:
        return ET.parse(csproj)
    except ET.ParseError:
        return None

def detect_mediator(csproj: Path | None) -> str | None:
    """Return 'mediatr' or 'dispatchr' from the selected .csproj, or None."""
    tree = parse_csproj(csproj)
    if tree is None:
        return None

    for ref in tree.iter("PackageReference"):
        inc = (ref.get("Include") or "").lower()
        if "dispatchr" in inc:
            return "dispatchr"
        if "mediatr" in inc:
            return "mediatr"
    return None


def detect_namespace(csproj: Path | None) -> str | None:
    """Return RootNamespace or AssemblyName from the selected .csproj, or None."""
    if csproj is None:
        return None

    tree = parse_csproj(csproj)
    if tree is None:
        return None

    for tag in ("RootNamespace", "AssemblyName"):
        el = tree.find(f".//{tag}")
        if el is not None and el.text:
            return el.text.strip()

    return csproj.stem


def detect_architecture(search_root: Path) -> str:
    if (search_root / "Features").is_dir():
        return "vsa"
    if (search_root / "Application").is_dir():
        return "clean"
    return "vsa"


def resolve_output_dir(base: Path, architecture: str, feature_path: str) -> Path:
    if architecture == "clean":
        return base / "Application" / "Features" / feature_path
    return base / "Features" / feature_path


def build_namespace(root_ns: str, architecture: str, feature_path: str) -> str:
    parts = feature_path.replace("/", ".").replace("\\", ".")
    if architecture == "clean":
        return f"{root_ns}.Application.Features.{parts}"
    return f"{root_ns}.Features.{parts}"


def _base_type_name(type_name: str) -> str:
    base_name = type_name.strip().split(".")[-1]
    base_name = re.sub(r"<.*>", "", base_name).strip()
    return base_name.rstrip("?")


def derive_parameter_name(type_name: str) -> str:
    base_name = _base_type_name(type_name)
    if not base_name:
        raise ValueError(f"Invalid dependency type: {type_name!r}")
    if len(base_name) > 1 and base_name.startswith("I") and base_name[1].isupper():
        base_name = base_name[1:]
    return f"{base_name[0].lower()}{base_name[1:]}"


def split_type_and_optional_name(spec: str) -> tuple[str, str | None]:
    normalized = spec.strip()
    if not normalized:
        raise ValueError("Specification cannot be empty.")

    pieces = normalized.rsplit(None, 1)
    if len(pieces) == 2 and IDENTIFIER_RE.match(pieces[1]):
        return pieces[0], pieces[1]
    return normalized, None


def parse_field_spec(spec: str) -> CommandField:
    type_name, field_name = split_type_and_optional_name(spec)
    if field_name is None:
        raise ValueError(
            f"Invalid field specification {spec!r}. Expected '<Type> <Name>', e.g. 'Guid CustomerId'."
        )
    return CommandField(type_name=type_name, name=field_name)


def parse_dependency_spec(spec: str) -> DependencySpec:
    type_name, parameter_name = split_type_and_optional_name(spec)
    return DependencySpec(
        type_name=type_name,
        parameter_name=parameter_name or derive_parameter_name(type_name),
    )


def build_contract(response: str, mediator: str, command_name: str) -> tuple[str, str, str, str]:
    is_unit = response in UNIT_ALIASES

    if mediator == "mediatr":
        if is_unit:
            return "MediatR", "IRequest", f"IRequestHandler<{command_name}Command>", "Task"
        return (
            "MediatR",
            f"IRequest<{response}>",
            f"IRequestHandler<{command_name}Command, {response}>",
            f"Task<{response}>",
        )

    if is_unit:
        return (
            "DispatchR.Abstractions.Send",
            f"IRequest<{command_name}Command, Task>",
            f"IRequestHandler<{command_name}Command, Task>",
            "Task",
        )
    return (
        "DispatchR.Abstractions.Send",
        f"IRequest<{command_name}Command, Task<{response}>>",
        f"IRequestHandler<{command_name}Command, Task<{response}>>",
        f"Task<{response}>",
    )


def render(
    name: str,
    response: str,
    mediator: str,
    namespace: str,
    command_fields: list[CommandField],
    dependencies: list[DependencySpec],
    access_modifier: str = "public",
) -> str:
    mediator_using, request_interface, handler_interface, handle_return = build_contract(
        response=response,
        mediator=mediator,
        command_name=name,
    )

    fields = "\n".join(
        f"    private readonly {dependency.type_name} {dependency.field_name};"
        for dependency in dependencies
    )
    if fields:
        fields += "\n"

    handler_params = ", ".join(
        f"{dependency.type_name} {dependency.parameter_name}" for dependency in dependencies
    )
    assignments = "\n".join(
        f"        {dependency.field_name} = {dependency.parameter_name};"
        for dependency in dependencies
    )
    ctor_params = ", ".join(f"{field.type_name} {field.name}" for field in command_fields)

    return BASE_TEMPLATE.format(
        name=name,
        namespace=namespace,
        access_modifier=access_modifier,
        mediator_using=mediator_using,
        request_interface=request_interface,
        handler_interface=handler_interface,
        handle_return=handle_return,
        ctor_params=ctor_params,
        fields=fields if fields else "    // inject dependencies via constructor",
        handler_params=handler_params or "/* dependencies */",
        assignments=assignments if assignments else "        // assign dependencies",
    )


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--name", required=True,
                        help="Command name without 'Command' suffix, e.g. CreateOrder")
    parser.add_argument("--response", default="Unit",
                        help="Response type, e.g. Guid, int, Unit (default: Unit)")
    parser.add_argument("--mediator", choices=["mediatr", "dispatchr"],
                        help="Mediator library. Auto-detected from .csproj if omitted.")
    parser.add_argument("--namespace",
                        help="Root namespace. Auto-detected from .csproj if omitted.")
    parser.add_argument("--feature-path",
                        help="Sub-path under Features/ (default: <Name>)")
    parser.add_argument("--architecture", choices=["vsa", "clean"],
                        help="Architecture style (default: auto-detect)")
    parser.add_argument("--output-dir",
                        help="Directory to write the file. Prints to stdout if omitted.")
    parser.add_argument("--field", action="append", dest="fields", default=[],
                        metavar="FIELD",
                        help="Command field as '<Type> <Name>', e.g. 'Guid CustomerId'. Repeatable.")
    parser.add_argument("--dep", action="append", dest="deps", default=[],
                        metavar="DEP",
                        help="Dependency as '<Type>' or '<Type> <name>', e.g. 'IOrderRepository orders'. Repeatable.")
    parser.add_argument("--access-modifier", choices=["public", "internal"], default="public",
                        help="Access modifier for the command and handler (default: public).")
    parser.add_argument("--write", action="store_true",
                        help="Write file to resolved output dir instead of stdout.")

    args = parser.parse_args()

    start_path = Path(args.output_dir).expanduser().resolve() if args.output_dir else Path.cwd()
    context = resolve_project_context(start_path)

    mediator = args.mediator or detect_mediator(context.csproj)
    if not mediator:
        print("ERROR: could not detect mediator library. Pass --mediator mediatr|dispatchr.",
              file=sys.stderr)
        sys.exit(1)

    namespace_root = args.namespace or detect_namespace(context.csproj)
    if not namespace_root:
        print("ERROR: could not detect root namespace. Pass --namespace <value>.",
              file=sys.stderr)
        sys.exit(1)

    architecture = args.architecture or detect_architecture(context.project_dir)
    feature_path = args.feature_path or args.name
    full_namespace = build_namespace(namespace_root, architecture, feature_path)

    try:
        command_fields = [parse_field_spec(spec) for spec in args.fields]
        dependencies = [parse_dependency_spec(spec) for spec in args.deps]
    except ValueError as exc:
        parser.error(str(exc))

    source = render(
        name=args.name,
        response=args.response,
        mediator=mediator,
        namespace=full_namespace,
        command_fields=command_fields,
        dependencies=dependencies,
        access_modifier=args.access_modifier,
    )

    if args.write:
        out_dir = (
            start_path
            if args.output_dir
            else resolve_output_dir(context.project_dir, architecture, feature_path)
        )
        out_dir.mkdir(parents=True, exist_ok=True)
        out_file = out_dir / f"{args.name}Command.cs"
        if out_file.exists():
            print(f"ERROR: {out_file} already exists. Delete it first or choose a different name.",
                  file=sys.stderr)
            sys.exit(1)
        out_file.write_text(source, encoding="utf-8")
        print(f"Created: {out_file}", file=sys.stderr)
    else:
        print(source)


if __name__ == "__main__":
    main()
