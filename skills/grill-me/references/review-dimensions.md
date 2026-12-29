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

Suppose a team proposes identifying retries by file contents. A deliberate repeat must still create a new import.

> A retry after a lost reply and a deliberate second import can send identical bytes. The retry must reuse the first result and the new import must create another one. Contents alone cannot distinguish them. What other submission metadata, if any, does the existing client send?

If the answer is “the timestamp,” put both submissions a minute after the original. The elapsed time is identical, so it cannot establish intent either. If the client already reuses a durable submission ID only on retries, withdraw the objection. Check that the retry returns the prior result and a new ID permits the same file again. Stop if that resolves the risk.
