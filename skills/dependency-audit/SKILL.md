---
name: dependency-audit
description: >-
  Audit package dependencies for unused declarations, misplaced scope, and
  overlapping functionality. Use for "which packages can we drop?", "do we
  still need this dependency?", or "can these libraries be consolidated?"
  Skip requests to change packages, scan for vulnerabilities or licenses,
  check for updates, or find unused source symbols.
---

# Workflow

Report in chat. Keep the audit read-only. Use existing files, local metadata, and safe inspection commands. Leave manifests, lockfiles, installed packages, caches, and Git state unchanged. Avoid commands that fetch packages or run project hooks.

## Identify what is declared

- Honor the requested package, workspace, change, or repository. Locate the owning manifest and supported build, test, and runtime variants. For a change, compare with the baseline before attributing a finding to it.
- Distinguish direct requirements from transitive packages, shared version constraints, and overrides. Trace resolved versions back to their parents. A lockfile entry alone is no reason to remove a package. Dropping a direct declaration may leave the package installed.

## Trace actual use

1. Map package names to the modules, aliases, binaries, assets, or build targets they provide. Follow consumers across workspace boundaries. Check scripts, CI, packaging, and deployment as well as application code.
2. Try to disprove each proposed removal. Look for configuration-driven plugins, discovery or registration, generated code, platform conditions, optional features, and downstream contracts such as peer requirements or public types. Missing imports and analyzer warnings are leads only.
3. Check what makes the package available. A shared install or another package's dependency can mask a missing direct declaration. For test-only or build-only use, verify when that dependency group is installed and what ships before proposing a scope change.
4. For apparent duplicates, compare the operations actually used, behavior callers rely on, and compatibility constraints. Show how one provider could cover both uses and what migration would cost. Multiple versions or similar descriptions alone do not establish redundancy.

# Output

Lead with the verdict and scope. Cite the declaration and decisive evidence for each finding.

- **Removal candidate** — Name the exact declaration and explain why no supported path in scope needs it.
- **Move or consolidate** — Identify the remaining consumer, proposed scope or replacement, and behavior at risk.
- **Needs verification** — Name the missing evidence and how to obtain it. Withhold a removal recommendation.
- **Keep** — Show a concrete use for an explicitly questioned package. Omit routine live dependencies from broad reports.

For each proposed change, give the smallest check that could expose a mistake, such as a clean production install followed by a plugin startup check. Separate proposed checks from those actually run. State material blind spots and say when no candidates qualify.
