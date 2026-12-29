# Organize linked guidance

Keep coherent short files together. Identify task-specific details when organizing instructions.

- Keep critical rules, exceptions and mandatory checks inline. For path-specific rules, name the affected files or directory when scope is unclear. Opening a nested AGENTS.md does not extend its rules to other paths.
- Say when to read a maintained section and why. If a nearby task could be mistaken for a match, spell out the agreed exclusion. For example, `Before changing public CSV columns, read [Compatibility](docs/exports.md#compatibility) to check column order. Skip this guide for copy-only edits.` Keep optional reading optional. Never invent an exemption.
- Use Markdown links relative to the file containing them. Make the instruction understandable without automatic imports. Preserve existing client-specific imports unless asked to change them.
- Move details only when requested. Preserve conditions, commands and working directories. Rebase relative links from the new location. Keep a single source for the procedure. If a guide is missing or contradicts an approved rule, keep the rule inline and report the gap. Create a guide only when requested.
- Verify each changed link and heading. Trace a matching task, a near miss and any overlapping triggers. For nested projects, check the same target from the root and a subdirectory. Distinguish automatic loading, deliberate reading and compliance. Do not promise token savings.
