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
5. Save one Markdown file. From the target project root, pass the finished text as literal UTF-8 stdin to `python3 <skill-dir>/scripts/save_handoff.py <topic>`. Choose a short, non-sensitive kebab-case topic. Use a literal input stream that cannot expand shell commands in the text. The helper creates `.ai/handoffs/<topic>.md`, adding `-2`, `-3`, etc. on collisions. It prints the absolute path.
6. For a requested custom destination or when Python is unavailable, create the file directly with the same no-overwrite behavior. Avoid symlinked destinations. Verify the actual saved file before reporting success. Leave Git staging, ignore rules, and other files untouched.

# Output

Return only the saved file's absolute path in chat. When links are supported, use the full path as the visible link text so the user can copy it. Do not paste the brief. If saving fails, report the failure without claiming a path. If the user explicitly asks for chat-only output, skip saving and return the brief.
