# Verifying an OpenSpec change

1. Use the change the user named and the project's schema. If several changes plausibly match, ask which to verify. Keep unrelated changes out of scope.
2. For an active change in the standard layout, read the affected requirements in `openspec/changes/<change>/specs/<capability>/spec.md` alongside the baseline in `openspec/specs/<capability>/spec.md`. A new capability may have no baseline.
3. Check added scenarios, use modified requirements in place of their earlier versions, and verify any specified removal or migration behavior. Do not require the old behavior to continue solely because it appears in the baseline. Retain unaffected constraints relevant to the change.
4. For an archived change, use the merged spec for current behavior. For a historical review, use the artifacts and revision from that change. Avoid applying an archived delta twice.
5. Use `proposal.md` for scope, `design.md` for agreed constraints, and `tasks.md` to locate work and checks. A checked box records reported progress. Verify the observable result independently. If the project intentionally omits specs, cite the available accepted criteria and identify any gaps.

## Compatibility without Git history

When the baseline spec and accepted changes fully define compatibility, test the target against that contract, including legacy inputs. A general promise to preserve compatibility adds no separate requirement to reproduce every prior behavior. Missing Git history limits change attribution but does not block closure.

If acceptance explicitly requires a historical comparison or depends on behavior the spec leaves undefined, mark only the affected outcome **Unverified** until you have the prior revision or equivalent evidence. Name the missing comparison.

## Evidence

In the Source column, cite the actual path plus requirement and scenario headings. For repeated paths, define a short label once and reuse it with the relevant headings. Keep code locations and observed results in Implementation evidence.
