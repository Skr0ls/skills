# Review dimensions

Use only the dimensions that could change the current decision. Turn a relevant risk into a specific scenario using the project's actors, data, and constraints.

| Dimension | Evidence to inspect | Decision worth testing |
| --- | --- | --- |
| Goal and scope | User outcome, current workaround, acceptance criteria | What is the smallest change that delivers the outcome? Could an existing workflow already do it? |
| Complexity | Existing components, actual consumers, proposed abstractions | Which requirement justifies another service, dependency, or abstraction? |
| Ownership and consistency | Writers, state transitions, transaction boundaries | If two writers disagree, which state is authoritative and what invariant must survive? |
| Partial failure | External calls, timeouts, durable records | If an operation succeeds but its reply is lost, how can the caller discover the result? |
| Concurrency and retries | Duplicate delivery, ordering, cancellation, retry policy | What happens when two attempts overlap or an old event arrives late? |
| Access and input | Actor identity, permissions, trust boundaries, data retention | Where is authority checked when the request is made and when delayed work runs? |
| Compatibility | Existing clients, stored data, rollout order | Can old and new versions coexist? What happens to new data after rollback? |
| Operations | Resource limits, observable signals, recovery procedure | How would someone detect and recover from a partial failure? |
| Verification | Tests, examples, observable outcomes | What observation distinguishes success from a superficially successful failure? |

## Example branch

Suppose a bulk import accepts a file, but the client may lose the response.

> If a teammate submits the same file tomorrow, should that create a second import? I recommend treating an explicit new submission as a new import and retrying an interrupted submission under its original ID. This preserves legitimate repeats, but the client must retain that ID.

If repeated content must always be rejected, explore what counts as identical. If repeats are legitimate, explore how to recover the original submission ID. Skip both branches if existing tests and the agreed requirements already settle them.
