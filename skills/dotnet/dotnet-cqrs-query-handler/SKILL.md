---
name: dotnet-cqrs-query-handler
description: >
  Generate exactly one .NET CQRS query record and paired query handler for MediatR or DispatchR.
  Use when adding a query, query handler, read use case, or read-side CQRS operation in VSA
  or Clean Architecture. Do not use for commands, validators, endpoints, projections, specifications,
  tests, or full feature slices.
---

# Purpose

Generate one `{Name}Query` record and one `{Name}QueryHandler` class in the correct namespace and directory.
Create a safe skeleton first, then fill query fields and read logic only when the user request or existing project context provides enough information.

# Use when

- The user asks to "add a query", "create a query handler", or "implement a read use case" via CQRS.
- The target mediator library is MediatR or DispatchR.
- The project follows VSA (`Features/`) or Clean Architecture (`Application/`) conventions.
- The user provides read requirements or the repository already contains enough nearby patterns to infer the handler body.

# Do not use when

- The user asks to create a command; this skill only handles queries.
- The user asks to scaffold a full feature slice (query + command + endpoint + validator).
- The project uses a different mediator library (e.g., raw `IMediator` custom impl, Brighter, etc.).
- A handler for this query already exists and only logic changes are needed.

# Inputs

Script-consumed inputs:

- `query_name` — PascalCase name without the `Query` suffix (e.g., `GetVmById`).
- `response_type` — Required non-void return type, e.g. `Result<GetVmByIdResponse>`, `ErrorOr<GetVmByIdResponse>`, `GetVmByIdResponse`, or `IReadOnlyList<OrderDto>`.
- `mediator` — Library: `mediatr` or `dispatchr`.
- `namespace` — Root namespace of the target project (e.g., `Acme.Orders`). The script appends feature segments.
- `feature_path` — Relative path under `Features/` or `Application/Features/` (e.g., `Orders/GetOrderById`). Defaults to `{query_name}`.
- `architecture` — `vsa` or `clean`. Auto-detected when omitted.
- `output_dir` — Absolute or relative directory override for the generated file. Also becomes the effective start path for project detection.
- `query_fields` — Conceptual skill input for query record parameters. Pass to the script as repeatable `--field` values in the form `Type Name`, e.g. `GetVmByIdRequest Request`.
- `dependencies` — Conceptual skill input for constructor dependencies. Pass to the script as repeatable `--dep` values in the form `Type` or `Type name`, e.g. `IRepository<VirtualMachine> repository`.
- `access_modifier` — Optional type visibility for both the query and handler: `public` (default) or `internal`.

Agent-only context:

- `request_wrapper_shape` — Existing input shape, e.g. direct properties or nested `request.Request.Id`. Not consumed by the script.
- `response_shape` — Existing response DTO or list wrapper shape. Not consumed by the script.
- `specification_type` — Existing Ardalis Specification/spec class or static factory to use. Not consumed by the script.
- `repository_read_methods` — Existing read methods such as `GetSingleOrDefaultAsync`, `ListAsync`, or `CountAsync`. Not consumed by the script.
- `mapper_type` — Existing mapper class and methods such as `VmMapper.ToDto` or `ToDtos`. Not consumed by the script.
- `current_user_scope` — Existing authenticated-user filtering pattern. Not consumed by the script.
- `result_style` — Existing style: FluentResults, ErrorOr, custom `Result`, exceptions, nullable returns, or plain DTO/list returns. Not consumed by the script.
- Nearby project conventions — Naming, pagination, filtering, sorting, specifications, repository, mapper, and error-style patterns used only after the skeleton exists.

# Output

This skill creates exactly one file:

- `{feature_path}/{Name}Query.cs` containing both the query record and the handler class.

This skill must not:

- Create validators, endpoints, projections, specifications, DTOs, mappers, domain entities, repositories, or tests.
- Modify existing `.cs`, `.csproj`, or configuration files.
- Register the handler in DI (MediatR and DispatchR auto-scan via `AddMediatR` / `AddDispatchR`).
- Create fake read models, specs, mapper methods, repository methods, or result wrappers to make the handler look complete.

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
   - Read nearby query handlers in the same feature/module, especially adjacent `GetById` and `GetMany` handlers.
   - Read only the repository/service interfaces that the handler will call.
   - Read the target specification, mapper, request, or response type only if needed to call existing APIs correctly.
   - Identify result style, current-user scoping, pagination, filtering, sorting, repository read methods, and cancellation-token conventions.
7. Resolve output directory when `output_dir` is not supplied:
   - VSA: `Features/{feature_path}/`
   - Clean: `Application/Features/{feature_path}/`
8. Run `scripts/generate_query_handler.py` with the resolved inputs:
   - pass each record parameter via repeatable `--field`;
   - pass each dependency via repeatable `--dep`;
   - pass `--access-modifier internal` only when the target repo prefers internal handlers.
9. Let the script print to stdout or write the new file with `--write`.
10. Edit only the new file to add read logic when enough context exists. The script produces a safe skeleton only.
11. Leave a `// TODO` placeholder when a request shape, response shape, spec, mapper method, repository method, result style, or error message is unknown. Report exactly what is missing.

# Rules

- Generate exactly one file containing the query record and the handler class.
- Apply the chosen `access_modifier` to both the query record and the handler class. Default to `public` when not specified.
- Use `sealed` on the handler class.
- Require a non-void response type. Reject `void`, `Unit`, `System.Void`, `MediatR.Unit`, blank, or missing response values.
- For MediatR responses: use `IRequest<TResponse>` + `IRequestHandler<TQuery, TResponse>`; `Handle` returns `Task<TResponse>`.
- For DispatchR responses: use `IRequest<TQuery, Task<TResponse>>` + `IRequestHandler<TQuery, Task<TResponse>>`; `Handle` returns `Task<TResponse>`.
- Use constructor injection for dependencies; do not use service locator.
- The script emits baseline framework usings: `System`, `System.Threading`, `System.Threading.Tasks`, plus the mediator-specific using.
- Add result-library, domain, application, or infrastructure usings only when manual logic added after generation actually requires them.
- The script emits a file-scoped namespace skeleton. Convert that only if the target repo clearly requires a different style.
- `assets/templates/` are richer reference examples only. The generator output comes from `scripts/generate_query_handler.py`, not by expanding those template files directly.
- Do not invent query fields, specs, mapper methods, repository methods, projections, filters, response wrappers, errors, IDs, or authorization rules.
- Do not claim the script consumes `result_style`, `specification_type`, or mapper context; those are post-generation agent context only.
- Preserve the repository's result style. Do not introduce or convert between FluentResults, ErrorOr, custom `Result`, exceptions, nullable returns, or plain return values.
- Preserve existing Ardalis Specification patterns when present. Do not create specification files from this skill.
- For paged/list queries, use existing spec factories, pagination extensions, `CountAsync`, and `ListAsync` patterns only when present nearby.
- Query handlers are read-only by default: do not mutate aggregates/entities, call `SaveChangesAsync`, or inject/invent `IUnitOfWork`.
- Always pass `cancellationToken` to async repository or service calls when the target method accepts it. If the existing interface omits cancellation tokens, follow the existing signature.

# Tooling

- Scripts: `scripts/generate_query_handler.py`
- Assets:
  - `assets/templates/mediatr-query-handler.cs.tmpl` — richer MediatR reference example only; not consumed directly by the script.
  - `assets/templates/dispatchr-query-handler.cs.tmpl` — richer DispatchR reference example only; not consumed directly by the script.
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
4. Result/specification/mapper/repository conventions applied, if handler logic was added.
5. Any `// TODO` placeholders left for the developer.