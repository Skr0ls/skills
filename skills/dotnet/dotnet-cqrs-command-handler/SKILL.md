---
name: dotnet-cqrs-command-handler
description: >
  Generate exactly one .NET CQRS command record and paired command handler for MediatR or DispatchR.
  Use when adding a command, command handler, command use case, or write-side CQRS operation in VSA
  or Clean Architecture. Do not use for queries, validators, endpoints, projections, tests, or full feature slices.
---

# Purpose

Generate one `{Name}Command` record and one `{Name}CommandHandler` class in the correct namespace and directory.
Create a safe skeleton first, then fill command fields and handler logic only when the user request or existing project context provides enough information.

# Use when

- The user asks to "add a command", "create a command handler", or "implement a use case" via CQRS.
- The target mediator library is MediatR or DispatchR.
- The project follows VSA (`Features/`) or Clean Architecture (`Application/`) conventions.
- The user provides business rules or the repository already contains enough nearby patterns to infer the handler body.

# Do not use when

- The user asks to create a query; this skill only handles commands.
- The user asks to scaffold a full feature slice (command + query + endpoint + validator).
- The project uses a different mediator library (e.g., raw `IMediator` custom impl, Brighter, etc.).
- A handler for this command already exists and only logic changes are needed.

# Inputs

Script-consumed inputs:

- `command_name` — PascalCase name without the `Command` suffix (e.g., `CreateOrder`).
- `response_type` — Return type string, e.g. `Guid`, `int`, `Unit`/`void` for no result.
- `mediator` — Library: `mediatr` or `dispatchr`.
- `namespace` — Root namespace of the target project (e.g., `Acme.Orders`). The script appends feature segments.
- `feature_path` — Relative path under `Features/` or `Application/Features/` (e.g., `Orders/CreateOrder`). Defaults to `{command_name}`.
- `architecture` — `vsa` or `clean`. Auto-detected when omitted.
- `output_dir` — Absolute or relative directory override for the generated file. Also becomes the effective start path for project detection.
- `command_fields` — Conceptual skill input for command record parameters. Pass to the script as repeatable `--field` values in the form `Type Name`, e.g. `Guid CustomerId`.
- `dependencies` — Conceptual skill input for constructor dependencies. Pass to the script as repeatable `--dep` values in the form `Type` or `Type name`, e.g. `IOrdersRepository` or `IOrdersRepository orders`.
- `access_modifier` — Optional type visibility for both the command and handler: `public` (default) or `internal`.

Agent-only context:

- `business_rules` — Explicit checks or use-case steps supplied by the user. Not consumed by the script; use only when manually filling the handler body.
- `result_style` — Existing error style when known, e.g. `ErrorOr<T>`, `Result<T>`, exceptions, or plain return. Not consumed by the script; apply only when editing the generated file.
- Nearby project conventions — Naming, auth/current-user, unit-of-work, repository, and error-style patterns used only after the skeleton exists.

# Output

This skill creates exactly one file:

- `{feature_path}/{Name}Command.cs` containing both the command record and the handler class.

This skill must not:

- Create validators, endpoints, domain entities, repositories, or tests.
- Modify existing `.cs`, `.csproj`, or configuration files.
- Register the handler in DI (MediatR and DispatchR auto-scan via `AddMediatR` / `AddDispatchR`).
- Create fake domain APIs or persistence abstractions to make the handler look complete.

# Workflow

1. Resolve the effective start path:
   - `output_dir` when supplied;
   - otherwise the current working directory.
2. Walk upward from the effective start path to find the nearest ancestor `.csproj`.
   - If one is found, use that project for mediator detection, namespace detection, architecture detection, and default output resolution.
   - If no ancestor `.csproj` exists, fall back to the first descendant `.csproj` reachable from the effective start path.
3. Detect mediator library from the selected `.csproj` when `mediator` is omitted.
4. Detect root namespace from the selected `.csproj` when `namespace` is omitted, using `<RootNamespace>`, then `<AssemblyName>`, then the project file stem.
5. Detect architecture from the selected project directory:
   - `Features/` present → `vsa`
   - otherwise `Application/` present → `clean`
   - otherwise default to `vsa`
6. Gather minimal implementation context only when handler logic is requested:
   - Read nearby command handlers in the same feature/module.
   - Read only the repository/service interfaces that the handler will call.
   - Read the target domain aggregate/value object only if needed to construct or mutate it.
   - Identify result/error style, current-user access, clock/time provider, unit-of-work, and cancellation-token conventions from adjacent code.
7. Resolve output directory when `output_dir` is not supplied:
   - VSA: `Features/{feature_path}/`
   - Clean: `Application/Features/{feature_path}/`
8. Run `scripts/generate_command_handler.py` with the resolved inputs:
   - pass each record parameter via repeatable `--field`;
   - pass each dependency via repeatable `--dep`;
   - pass `--access-modifier internal` only when the target repo prefers internal handlers.
9. Let the script print to stdout or write the new file with `--write`.
10. Edit only the new file to add business logic when enough context exists. The script produces a safe skeleton only.
11. Leave a `// TODO` placeholder when a business rule, domain API, repository method, or result style is unknown. Report exactly what is missing.

# Rules

- Generate exactly one file containing the command record and the handler class.
- Apply the chosen `access_modifier` to both the command record and the handler class. Default to `public` when not specified.
- Use `sealed` on the handler class.
- For MediatR typed responses: use `IRequest<TResponse>` + `IRequestHandler<TCommand, TResponse>`; `Handle` returns `Task<TResponse>`.
- For MediatR `void`/`Unit` responses: use `IRequest` + `IRequestHandler<TCommand>`; `Handle` returns `Task`.
- For DispatchR typed responses: use `IRequest<TCommand, Task<TResponse>>` + `IRequestHandler<TCommand, Task<TResponse>>`; `Handle` returns `Task<TResponse>`.
- For DispatchR `void`/`Unit` responses: use `IRequest<TCommand, Task>` + `IRequestHandler<TCommand, Task>`; `Handle` returns `Task`.
- Use constructor injection for dependencies; do not use service locator.
- The script emits baseline framework usings: `System`, `System.Threading`, `System.Threading.Tasks`, plus the mediator-specific using.
- Add domain or infrastructure usings only when manual logic added after generation actually requires them.
- The script emits a file-scoped namespace skeleton. Convert that only if the target repo clearly requires a different style.
- `assets/templates/` are richer reference examples only. The generator output comes from `scripts/generate_command_handler.py`, not by expanding those template files directly.
- Do not invent command fields, domain methods, repository methods, errors, IDs, or state transitions.
- Do not claim the script consumes `business_rules` or `result_style`; those are post-generation agent context only.
- Prefer the repository's existing application style over generic CQRS examples.
- Keep validation boundaries consistent with adjacent handlers. Do not create validators inside the handler.
- Use existing domain behavior for rich models. For simple CRUD/anemic models, assign properties only when that style already exists nearby.
- Use the repository's result style. Do not introduce `ErrorOr<T>`, `Result<T>`, exceptions, or custom error codes unless already used or requested.
- Always pass `cancellationToken` to async repository, service, and unit-of-work calls.

# Tooling

- Scripts: `scripts/generate_command_handler.py`
- Assets:
  - `assets/templates/mediatr-command-handler.cs.tmpl` — richer MediatR reference example only; not consumed directly by the script.
  - `assets/templates/dispatchr-command-handler.cs.tmpl` — richer DispatchR reference example only; not consumed directly by the script.
- References: none

# Safety

- Do not overwrite an existing file without explicit user confirmation.
- Do not delete any files.
- Do not run `dotnet` CLI commands.

# Report format

When finished, report:

1. File created and its full path.
2. Mediator library used and how it was detected.
3. Namespace and architecture style applied.
4. Any `// TODO` placeholders left for the developer.
