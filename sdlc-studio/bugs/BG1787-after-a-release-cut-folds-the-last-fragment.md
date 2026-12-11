# BG1787: After a release cut folds the last fragment, the changelog.d directory leaves the tree and the fragment check passes every commit until a fragment is written

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/changelog.py, .claude/skills/sdlc-studio/scripts/release_cut.py, .claude/skills/sdlc-studio/scripts/tests/test_changelog_cut_keeps_dir.py, changelog.d/.gitkeep, changelog.d/BG1787.md
> **Evidence:** Run twenty-eight, 2026-11-28: after f2440fd9b main holds no changelog.d/; executed in a throwaway clone, `changelog.required` returned [] with no directory and refused once one fragment re-created it. US1330's qa seat noted the directory's absence (pre-existing) at c52e294ed593-ae8295f6.
> **Created:** 2026-11-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8B7DJ - raised during the run, 2026-11-28T06:30:35Z

## Summary

`changelog.required` applies only where the project keeps a `changelog.d/` directory. `release_cut.py changelog-cut` folds every fragment and removes each file, and git tracks no empty directory, so after the cut commit the directory is gone from every clone and the commit-msg check returns no refusal for a code commit that carries no fragment. It stays off until some commit writes a fragment and re-creates the directory. The 6.4.0 cut (9fa295586) and the 6.5.0 cut (f2440fd9b) both left the tree this way, so the first commits after each release are not held to their fragment.

## Steps to Reproduce

1. In a clone of main after the 6.5.0 cut, where `changelog.d/` does not exist, stage a change to a code file.
2. Call `changelog.required('.', 'fix(BG9999): a code change with no fragment')`.
3. It returns `[]`. Create `changelog.d/` with any one fragment and the same call refuses: `BG9999: the commit stages code but not changelog.d/BG9999.md`.

## Proposed Fix

Keep the directory through a cut, for example with a tracked keep file that `changelog-cut` leaves in place and compose ignores, or read the rule's presence from the project's config rather than from the directory existing. Pin both: a commit after a cut that stages code and no fragment is refused.

## Acceptance Criteria

- [ ] **AC1** After `changelog.compose(root, apply=True)` (the fold `release_cut.py changelog-cut` runs) consumes the last fragment, `changelog.d/` still exists and still holds a tracked keep file that compose neither folds nor removes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_changelog_cut_keeps_dir.py::ChangelogCutKeepsDirTests::test_folding_the_last_fragment_leaves_the_keep_file
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** In a git repo whose `changelog.d/` holds only the keep file (the state right after a cut), `changelog.required` refuses a commit that stages a code file and no fragment, naming `changelog.d/<ID>.md`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_changelog_cut_keeps_dir.py::ChangelogCutKeepsDirTests::test_a_code_commit_after_a_cut_with_no_fragment_is_refused
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** This repository tracks the keep file, so the fragment rule stays on across the next cut
  - **Verify:** shell git ls-files --error-unmatch changelog.d/.gitkeep
  - **Verified:** yes (2026-12-11)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-28 | sdlc-studio | Filed |
| 2026-12-10 | orchestrator | Groomed: criteria with Verify lines |
