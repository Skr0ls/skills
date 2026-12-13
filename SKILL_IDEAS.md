# .NET Skill Ideas

Candidate skills for this repository, grouped by priority and type.
Rules from `AGENTS.md` apply: one task per skill, kebab-case name, trigger-focused description, generators only for deterministic artifacts.

Legend: **[G]** generator, **[C]** checker, **[R]** refactoring.

## Tier 1 — Generators: one file, zero decisions

Deterministic artifacts with near-fixed structure. Same category as the existing `dotnet-cqrs-command-handler` / `dotnet-cqrs-query-handler`.

| Skill | Type | Output |
|---|---|---|
| `dotnet-ef-entity-configuration` | [G] | One `IEntityTypeConfiguration<T>` class with Fluent API. Conventions read from neighboring configurations. |
| `dotnet-fluent-validator` | [G] | One `AbstractValidator<T>` for a command or DTO. |
| `dotnet-fastendpoints-endpoint` | [G] | One FastEndpoints endpoint class (`Endpoint<TRequest, TResponse>`), with optional validator and mapper. |
| `dotnet-minimal-api-endpoint` | [G] | One endpoint mapping (`MapGet`/`MapPost`/... + filters + ProblemDetails). Not a whole route group. |
| `dotnet-api-controller-action` | [G] | One controller action with attributes, ProducesResponseType, ProblemDetails. Not a whole controller. |
| `dotnet-handler-unit-test` | [G] | xUnit/NUnit test class for an existing handler. Mocking framework detected from project conventions. |
| `dotnet-integration-event-consumer` | [G] | One Kafka/MassTransit consumer inside its feature slice (local infrastructure). |

## Tier 2 — Repositories and entities: checkers over generators

Conventions vary too much between projects (DDD vs anemic, base classes, generic vs feature-specific repositories). Generating these produces template noise; checking them against existing project conventions produces value.

| Skill | Type | Output |
|---|---|---|
| `dotnet-entity-convention-check` | [C] | Report: base class inheritance, private setters, constructors, navigation props, audit fields — vs project conventions. The agent writes the entity, the skill validates it. |
| `dotnet-ef-repository-check` | [C] | Report: does the repository follow the project's pattern (global generic repository vs feature-local repository), does it leak `IQueryable`, does it bypass the DbContext conventions. |
| `dotnet-feature-consistency-check` | [C] | Report: handler + validator + endpoint + test present in the slice; nothing leaked outside the slice. |
| `dotnet-dependency-direction-check` | [C] | Report: Domain does not reference Infrastructure, etc. Plain grep over `using` / `ProjectReference`, no Roslyn. |

Optional generator if a project stabilizes its conventions: `dotnet-ef-repository` [G] — one feature-specific repository with an interface. Defer until a real project needs it.

## Tier 3 — Bounded refactorings

| Skill | Type | Output |
|---|---|---|
| `dotnet-datetime-to-timeprovider` | [R] | Replace `DateTime.UtcNow`/`Now` with `TimeProvider` in one class plus its call sites. |
| `dotnet-sync-to-async` | [R] | Convert one method and its call sites to async. Risky; keep the scope hard-bounded. |

## Entities: DDD vs anemic

Decision: **no entity generators**.

- Anemic entity = ~10 lines of POCO. A skill does not pay off; the agent writes it directly.
- Rich domain entity requires understanding the aggregate, invariants, domain events. A generator either emits a hollow template or violates "no architecture invention".
- Fallback if generation is ever required: one skill `dotnet-domain-entity` with explicit input `mode: ddd | anemic` and two templates in `assets/`. Start with `dotnet-entity-convention-check` instead.

## Endpoints: three flavors, three skills

FastEndpoints, Minimal API, and controllers differ in structure and conventions — do not merge into one "endpoint" skill. The trigger contract in each `description` disambiguates: FastEndpoints class vs `MapGet`/`MapPost` vs `[ApiController]`.

## Recommended implementation order

1. `dotnet-ef-entity-configuration` — most deterministic.
2. `dotnet-fluent-validator`
3. `dotnet-fastendpoints-endpoint` (or `dotnet-minimal-api-endpoint`, whichever stack the current project uses)
4. `dotnet-handler-unit-test` — completes the CQRS pair.
5. `dotnet-feature-consistency-check` — glues the above into a full slice check.

Items 1–4 cover the full path from database to endpoint with tests. Item 5 verifies the path stays intact.
