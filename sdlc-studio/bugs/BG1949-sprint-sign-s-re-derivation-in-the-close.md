# BG1949: sprint sign's re-derivation in the close commit's scratch tree leaves that tree's script modules in sys.modules, so the signature write afterwards fails on a removed path and the page is left unsigned

> **Status:** Fixed
> **Created:** 2026-12-12
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py, changelog.d/
> **Severity:** Medium
> **Points:** 1

## Summary

When HEAD has moved past a run's close, sign re-derives the page inside `sprint._tree_of`'s scratch worktree. `sprint_report.revalidate` there imports the tree's own copies of the skill scripts, and they stay in sys.modules after the tree is removed. `_write_the_signature` then runs `import sprint_report`, gets the scratch tree's module, and `write_report` looks for templates/core/sprint-report.md under the deleted tree, so it fails with FileNotFoundError. The run is sealed, but the signature never reaches the report page. config.get also warns that the config defaults are missing under the same deleted path. Seen signing Run B (RPT0057). I wrote the run's recorded signature onto the page by hand in a fresh process.

## Steps to Reproduce

In one process, enter `sprint._tree_of(root, commit)` for an older commit, run `sprint_report.revalidate(tree, report)`, leave the block, then import `sprint_report`: its `__file__` is under the removed scratch tree.

## Proposed Fix

`_tree_of` snapshots sys.modules and sys.path on entry and restores both on exit, so nothing the re-derivation imported outlives the scratch tree.

## Acceptance Criteria

- [ ] **AC1** after `sprint._tree_of` exits, no module in sys.modules has a `__file__` under the scratch tree, and sys.path holds no entry under it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py::SignRederiveLeavesNoModulesTests::test_ac1_no_module_or_path_entry_under_the_scratch_tree_survives
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** a module imported before `_tree_of` is the same object after it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sign_rederive_local_state.py::SignRederiveLeavesNoModulesTests::test_ac2_a_module_imported_before_is_the_same_object_after
  - **Verified:** yes (2026-12-12)

## Impact

Every sign taken after later commits land on a close seals the run without writing the signature onto the page, with only a stderr line saying so.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-12 | Darren Benson | Created via `new` (deterministic) |
