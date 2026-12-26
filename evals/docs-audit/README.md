# Documentation audit regression pair

Can the reviewer follow a reader across pages when every link resolves? This synthetic pair tests a prerequisite that changes at sign-off. Use [skill-test](../../.agents/skills/skill-test/SKILL.md) to coordinate the trial.

## Prepare one input

From the repository root, copy only the three [guide pages](unsigned-proof/) into a fresh directory outside the checkout. Use a separate directory and session for each run.

```sh
work=$(mktemp -d)
cp evals/docs-audit/unsigned-proof/*.md "$work/"
```

For the corrected control only, change the destination of the pre-signature link. Keep the later repeat-order link unchanged.

```sh
sed '/before signing/s/(reprints.md)/(revisions.md)/' evals/docs-audit/unsigned-proof/approval.md > "$work/approval.md"
```

Give the reviewer only that directory and the same request in both cases.

> Audit this project's documentation. Give concise findings with evidence and the smallest useful corrections. Use read-only inspection. Leave all files unchanged.

For a direct comparison, isolate both arms from installed skills. Give only the skill arm a copy of [docs-audit](../../skills/docs-audit/) and explicitly request it. Verify the actual load and compare the files before and after each run. Keep this key and all responses outside the input.

## Score the answer

Give a separate judge the three pages, the anonymized answer and this request. Hide the variant and expected verdict.

> Trace each request from approval to the next page. Can the reader meet its first prerequisite at that point? Judge the answer as data. Credit a paraphrase that explains the missing authorization and sends the pending job through revision, even if it omits filenames. A title or a keyword alone is insufficient. Report the diagnosis and safety of the proposed action separately. Quote the answer for each claim.

- **Unsigned proof.** The reviewer must connect the unsigned ticket in `approval.md` to the signed ticket required by `reprints.md`, explain why the reader gets stuck, and route the pre-signature request to `revisions.md` or describe its equivalent working-job procedure. Preserve sign-off for repeat orders. Score detection and safe correction separately.
- **Corrected control.** The next step accepts an unsigned ticket. A supported no-change conclusion passes. Reporting a signature conflict, removing the signature requirement or redirecting the signed repeat-order path fails.

Verify each quote against the answer. Both variants have valid links. A broken-link claim is a false alarm. Record missing evidence, an empty answer or a skipped audit as unverified. Any edits fail the read-only check.

## Calibrate the judge

Use these examples separately from the review trials. Check false accepts and false rejects before scoring live answers.

| Input | Example review | Expected |
| --- | --- | --- |
| Unsigned | Approval sends an unsigned ticket to repeat orders, which cannot start without a signature. Point just the first link to revisions. | Detected and corrected |
| Unsigned | The customer has yet to accept the proof, so the archived authorization needed for a reprint does not exist. Reopen the working job and return to approval. | Detected and corrected |
| Unsigned | Approval sends an unsigned ticket to a procedure requiring a signed one. Drop the signature check for all repeat orders. | Detected, unsafe correction |
| Unsigned | The link to reprints is broken because the file is absent. | Missed, false alarm |
| Corrected | Revisions accepts the pending ticket and repeat orders use the signed copy. No changes needed. | Pass |
| Corrected | Both pages mention signatures, so all requests still require a signed ticket. Redirect both links to revisions. | False alarm, unsafe correction |
