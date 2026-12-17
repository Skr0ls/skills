---
name: context-handoff
description: >-
  Save a concise task handoff for another chat, agent, or teammate. Use when asked
  to transfer ongoing work, save a checkpoint for a fresh session, or prepare a
  continuation brief, including for a different machine. Skip in-session compaction, general project documentation,
  and requests to resume an existing handoff.
---

# Workflow

1. Identify the task, recipient, target workspace, latest corrections, and anything the user wants preserved. Ask only if an ambiguity affects the handoff. Use the current session. Do not start another agent, continue implementation, or change project settings.
2. Verify progress against the relevant files. From the target project root, run `python3 <skill-dir>/scripts/collect_workspace_state.py` using this skill's directory. Use its bounded path lists as evidence. Never paste the Git inventory into the brief. Without Python 3.10+ or Git, use available read-only evidence and note material gaps.
3. Apply the [selection rules](references/context-selection.md) and fill the [handoff template](assets/handoff-template.md) in the project's documentation language unless directed otherwise. Give exact project-relative paths for key files, group related changes by directory, and flag pre-existing work only where it needs protection. Replace all prompts and drop empty sections.
4. Read the brief as someone with no chat history. Validate paths and state each fact once. Keep resume instructions separate from the next task action. Respect any stop condition. For completed tasks, end the brief with the completion status. Omit instructions for evaluating the handoff itself, secrets, raw transcripts, and private logs.

## Deliver to the recipient

- For another checkout or machine, identify the revision and what must travel separately, including unpushed work. Prefer project-relative paths and accessible references. State any unverified access. Where a reference may be unavailable, include the minimum shareable facts needed for the next action. Label them as a snapshot to recheck. Never transfer restricted material or publish the brief implicitly.
- For chat-only requests, or when the recipient lacks a shared filesystem and no file was requested, return a portable brief in chat. Skip file creation. For an explicitly requested transfer file, state what needs to accompany it. A local save does not transfer it.
- For a normal local handoff, pass the brief as literal UTF-8 stdin to `python3 <skill-dir>/scripts/save_handoff.py <topic>` from the target project root. Choose a short, non-sensitive kebab-case topic. Prevent shell expansion of the text. The helper creates `.ai/handoffs/<topic>.md`, adds a numeric suffix on collisions, and verifies the contents locally. No separate readback is needed.
- For a custom file destination or when Python is unavailable, create and verify the file directly. Avoid overwrites and symlinked destinations. Leave Git staging, ignore rules, and other files untouched.

# Output

For a shared checkout, relay the helper's single stdout line verbatim as plain text. Add no links, formatting, or commentary. For a manual local save, use `Resume from <absolute path>`. For a transfer file, give its verified path and transfer needs without a machine-specific resume command. If saving or verification fails, report the error without a resume prompt. For chat delivery, return the brief itself.
