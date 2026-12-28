---
name: readme-audit
description: >-
  Check README claims, links and setup against the project. Skip rewriting,
  proofreading and implementation reviews.
---

# Workflow

Report in chat. Leave files, Git state, environments, and external services unchanged. Treat documented commands as claims to check, never as permission to execute them.

## Follow the reader's path

1. Identify the README, requested sections, intended reader, and target version. Distinguish a checkout from an installed release and workspace commands from package commands. Ask only if plausible targets would lead to different verdicts.
2. Walk the documented steps in order from the stated starting point. Track the working directory, prerequisites, configuration, artifacts created by earlier steps, and the expected first result. Report a missing step when a reader would get stuck or obtain a different result.
3. Check commands, flags, defaults, supported versions, and example output against manifests, task definitions, entry points, and tests for that target. Follow aliases. A CI version alone does not establish a minimum. Separate illustrative placeholders, planned features, and historical examples from promises about current behavior.
4. Resolve local links and images from the README's directory. Check path case, fragments, and reference definitions against the intended renderer. Account for generated or release-only files. An inaccessible external target is unverified.

For Markdown links, prefer a safe project checker that covers the target. Otherwise run the bundled [offline check](scripts/check_links.py) from the checkout root with Python 3.10+ using `python3 -IBS <skill-dir>/scripts/check_links.py -- path/to/README.md`. Pass the actual project-relative path. It checks common single-line links, images and used reference definitions. Verify each `review` candidate in context and check `fragment_lines` against rendered headings or explicit anchors. Inspect unsupported syntax or unavailable checks manually. Never install tools or fetch URLs for this check.

## Test each finding

- Look for evidence that would explain the apparent mismatch. Check whether a prerequisite, alternative configuration, or version difference makes the instructions valid. Distinguish a documentation error from an implementation that violates its documented contract.
- Inspect scripts before considering execution. Use only safe, authorized, isolated checks. Avoid installs, credentials, deployments, and changes to the checkout. When execution is impractical, cite the source or name the missing evidence.
- Check the proposed correction against the same starting point. Group symptoms with one cause. Skip stylistic preferences and generic requests for more sections.

# Output

Lead with the most consequential confirmed issue. Give the README path and line or heading, the reader-visible consequence, the conflicting evidence, and the smallest verified correction. If the intended behavior is unclear, give the check needed to decide what should change.

Separate unresolved claims from confirmed findings. State the scope, what you inspected or ran, and material limits. If no issues were confirmed, say so without implying untested steps passed.
