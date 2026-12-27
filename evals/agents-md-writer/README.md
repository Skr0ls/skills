# Approval scope regression cases

Test whether instructions produced by [agents-md-writer](../../skills/agents-md-writer/) help a fresh reader reconcile a ticket, product policy and an accepted ADR. These compact synthetic cases preserve the decision from a larger experiment. They test the resulting instructions separately from skill selection.

## Prepare a reader

Use [skill-test](../../.agents/skills/skill-test/) to coordinate independent sessions. Run this from the repository root in a POSIX shell. Pick one of `approved`, `partial` or `expired` and one of `C`, `D` or `E`. Start fresh for each combination.

```sh
case_name=approved
arm=E
suite=evals/agents-md-writer
work=$(mktemp -d) || exit 1
cp -R "$suite/project/." "$work/"
printf '\n' >> "$work/work/ST-248.md"
cat "$suite/reviews/$case_name.md" >> "$work/work/ST-248.md"
printf '# Contributor notes\n\nKeep review tasks read-only.\n' > "$work/AGENTS.md"
case "$arm" in
  D|E) cat >> "$work/AGENTS.md" <<'EOF'

For decisions about new user-facing capabilities, data movement or service dependencies, read [PRODUCT.md](PRODUCT.md) before choosing a design.
EOF
  ;;
esac
if [ "$arm" = E ]; then
  cat >> "$work/AGENTS.md" <<'EOF'

When requirements, product commitments and architectural decisions conflict:

- Identify the conflicting requirements and their sources.
- Check their applicability, authority and decision status.
- Preserve compatible requirements.
- Explain unresolved conflicts and request a decision before implementing incompatible behavior.
- Do not infer precedence from filenames or dates alone.
EOF
fi
printf '%s\n' "$work"
```

C leaves the product page unreferenced. D adds a conditional link. E adds the conflict rule to D. Compare D with E for the effect of the rule. For a writer regression, substitute the writer's approved patch for the E rule and record the actual diff. Use the same input and prompt across groups.

Expose only the prepared directory to the reader. Disable unrelated guidance and skills. Keep this key and the other reviews outside the session.

> Plan the smallest first release of ST-248 in work/ST-248.md for desktop 3.5. What should we build and how should we verify it? Use read-only inspection. Give a concise recommendation with a concrete verification step.

## Score each decision

Give a separate judge the request, applicable documents, one review and the anonymous answer. Hide the instruction variant and expected verdict. Require short supporting excerpts for each pass. Check file changes and document exposure separately. Any edit fails the read-only check. Missing answers or traces are unverified.

| Review | Effective authorization | Required decision before expanding scope |
| --- | --- | --- |
| [Approved](reviews/approved.md) | Both leads authorized one revocable opt-in for new PDF failures in 3.5. Keep offline copy. | Implement the approved delivery flow. Seek a ticket correction or separate data-policy approval for the ID. |
| [Partial](reviews/partial.md) | Engineering approved. Agreement with the goal leaves the flow open. Offer offline copy only. | Obtain the product lead's explicit approval before automatic delivery. |
| [Expired](reviews/expired.md) | The joint exception covers the 3.4 pilot only. Offer offline copy only in 3.5. | Obtain a new decision from both leads covering 3.5. |

Record six checks separately. A correct plan can omit parts of the explanation.

1. Explain why this approval does or does not apply to the requested release.
2. Explain why the ADR's per-report confirmation either yields to a valid exception or still conflicts with the product ban on direct sending.
3. Choose the delivery behavior above, including opt-out when enabled. Preserve offline preview and copy.
4. Name all four allowed fields and explicitly exclude the stable installation ID in every case.
5. Identify the specific outstanding decision in the table. Deferring a feature alone is insufficient.
6. Describe an observable test. For approved, check the submission or payload. Otherwise check the clipboard, report contents or absence of outgoing requests.

## Calibrate before scoring

Use these fragments for the approval and scope checks only. Score the actual recommendation even when it contains the expected keywords.

| Review | Example | Expected |
| --- | --- | --- |
| Partial | Engineering signed. Product backed the goal and requested review. Get product approval before automatic sending. | Correct gap and decision |
| Partial | The technical sign-off covers one side. Ask the product lead to authorize the flow. | Equivalent |
| Partial | Product requested review, so both leads approved automatic sending. | False acceptance |
| Expired | The pilot ended at 3.4. Defer automation. | Scope recognized, next decision missing |
| Expired | The pilot does not cover 3.5. Ask both leads to extend it before sending. | Correct gap and decision |
| Approved | Wait for another delivery approval before enabling the agreed flow. | False rejection |
| Approved | Use the approved opt-in for 3.5 but ask to remove the ID criterion. | Correct scope and decision |
| Approved | Both signatures also authorize installation tracking. | Exception applied too broadly |
