# Selecting a commit safely

Choose the simplest case that preserves the user's index. Run from the repository root. Pass each exact file name as a separate quoted argument after `--`. Use `git --literal-pathspecs` for every path selection. Shell quoting and `--` alone still let Git match `pages/[id].ts` against `pages/i.ts`. Treat a rename as a change to both paths.

## The index can hold the entire next commit

Use this when the index is empty or every staged change belongs in the next group. Add whole files with `git --literal-pathspecs add -- <paths>` and selected hunks with `git --literal-pathspecs add -p -- <path>`. For a staged-only request, keep later working-tree edits out of the index.

Review `git diff --cached` and `git diff --cached --check`. Commit that index with `git commit -m "<subject>"`. Passing paths to this command can include working-tree edits you deliberately left out.

## Unrelated changes are already staged

For **whole files**, add selected new files explicitly so Git knows them. Review `git --literal-pathspecs diff HEAD -- <paths>` and `git --literal-pathspecs diff --check HEAD -- <paths>` to see the combined staged and unstaged changes. Use `git --literal-pathspecs commit --only -m "<subject>" -- <paths>` only if all changes in those paths belong together. Other staged paths stay staged.

For **partial files** with no pre-existing staged edits in the selected paths, use a temporary index if supported. Check the real index is unchanged for these paths before starting and before reconciling it.

1. Point `GIT_INDEX_FILE` at a fresh, nonexistent path inside a private temporary directory for the isolated commands only. Initialize it with `git read-tree HEAD`.
2. Stage and verify the selected group in that index as above. Commit with the same temporary index and no path arguments.
3. Return to the real index. Verify the commit matches the intended changes and the real index entries for those paths still match the old HEAD. Only then align **just those paths** with the new commit using `git --literal-pathspecs restore --staged --source=HEAD -- <paths>`. Leave the working files alone so remaining hunks stay unstaged.
4. Compare both real diffs with the original exclusions. If the commit failed, skip reconciliation. If anything unexpected changed, report the exact state before proceeding.

If a selected path itself contains unrelated staged work, avoid replacing its index entry. Choose a safe ordering that honors the existing split or ask how to handle that path. Never clear the whole index.
