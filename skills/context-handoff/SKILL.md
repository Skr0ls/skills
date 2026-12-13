---
name: context-handoff
description: >-
  Save a concise task handoff for another chat, agent, or teammate. Use when asked
  to transfer ongoing work, save a checkpoint for a fresh session, or prepare a
  continuation brief. Skip in-session compaction, general project documentation,
  and requests to resume an existing handoff.
---

# Workflow

1. Identify the active task, target workspace, latest user corrections, and anything the user explicitly wants preserved. Ask only if the task or destination is ambiguous. Use the current session to write the brief. Do not start another agent, continue implementation, or change project settings.
2. Verify progress against the relevant files. From the target project root, run `python3 <skill-dir>/scripts/collect_workspace_state.py` using this skill's directory. Use its bounded path lists as evidence. Never paste the Git inventory into the brief. Without Python 3.10+ or Git, use available read-only evidence and note material gaps.
3. Apply the [selection rules](references/context-selection.md) and fill the [handoff template](assets/handoff-template.md) in the project's documentation language unless directed otherwise. Give exact project-relative paths for key files, group related changes by directory, and flag pre-existing work only where it needs protection. Replace all prompts and drop empty sections.
4. Read the brief as someone with no chat history. Validate paths and state each fact once. Keep resume instructions separate from the next task action. Respect any stop condition. For completed tasks, end the brief with the completion status. Omit instructions for evaluating the handoff itself, secrets, raw transcripts, and private logs.
5. Unless the user asked for chat-only output, pass the brief as literal UTF-8 stdin to `python3 <skill-dir>/scripts/save_handoff.py <topic>` from the target project root. Choose a short, non-sensitive kebab-case topic. Prevent shell expansion of the text. The helper creates `.ai/handoffs/<topic>.md`, adds a numeric suffix on collisions, and verifies the contents locally. No separate readback is needed.
6. For a custom destination or when Python is unavailable, create and verify the file directly. Avoid overwrites and symlinked destinations. Leave Git staging, ignore rules, and other files untouched.

# Output

On success, relay the helper's single stdout line verbatim as plain text. Add no links, formatting, or commentary. For a manual save, use the same format, `Resume from <absolute path>`. If saving or verification fails, report the error without a resume prompt. For chat-only requests, return the brief.
