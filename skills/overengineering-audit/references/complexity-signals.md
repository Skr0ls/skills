# Complexity signals and counterexamples

Pick only rows relevant to the observed flow. Start with the strongest reason to keep the design.

| What caught your attention | Cost to demonstrate | What might justify it |
| --- | --- | --- |
| Interface, factory, or strategy with one implementation | Adding one operation requires synchronized edits across interchangeable declarations. | A module boundary, external consumer, injection point, or independent release cycle needs the contract. |
| Forwarding layer or repeated conversion | The same data crosses several representations with no change in meaning, forcing parallel edits. | The boundary enforces permissions, owns a transaction, hides storage details, or versions a public schema. |
| Options and extension points for future use | Each new setting adds branches, validation, or compatibility work with no identified consumer. | Deployment overrides, staged rollout, or an agreed compatibility requirement need the variation. |
| Shared generic base for similar workflows | A change to one workflow requires flags, overrides, and tests for unrelated workflows. | All consumers must enforce the same invariant or change together. |
| Extra dependency or custom replacement for a platform feature | A specific upgrade, build step, or compatibility fix could be avoided with an existing capability. | Required semantics, target versions, or measured resource limits rule out the simpler option. |
| Queue, cache, or distributed workflow | Trace the extra invalidation, ordering, recovery, or deployment work. | Independent failure recovery, durability, latency targets, or load isolation require it. |
| Repeated validation, retries, or guards | Equivalent checks drift or nested retries multiply attempts on the same failure. | Different trust boundaries, concurrency, or partial failures can invalidate an earlier check. |
| Detailed fixtures and mocks | A change unrelated to behavior breaks many tests that mirror internal call order. | Isolation prevents real side effects, or the interaction order itself is contractual. |

For example, two checks for an existing file can look redundant. An early check can give a useful message, while exclusive creation prevents concurrent writers from overwriting data. Removing the latter changes behavior. To justify removing the early check, verify that the exclusive operation still returns the required error and produces no additional side effects.
