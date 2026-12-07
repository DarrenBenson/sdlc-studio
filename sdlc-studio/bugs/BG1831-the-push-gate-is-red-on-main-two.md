# BG1831: The push gate is red on main: two landed test modules put a class after the main guard and a new tools test is unattributed

> **Status:** Fixed
> **Severity:** High
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_archive.py, .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py, tools/tests/test_ci_coverage_core.py, changelog.d/BG1831.md
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:16:53Z

## Summary

The boundary push gate refused main at b4b339a2d (full suite 7,487 s, 2 red). (1) `test_repo_hygiene.py`::GuardAtEofTests::`test_every_main_guard_is_the_last_statement`: `tests/test_archive.py` puts `_bug_repo` and `ArchiveUlidIdsTests` after its `if __name__ == "__main__"` guard (line 359, from BG1820's 8c6faa931) and `tests/test_epic_index_derivation.py` puts `UlidEpicRowTests` after its guard (line 171, from BG1818's 7847d94ed); a class after the guard still runs under pytest but not when the module is run as a script. (2) `tools/tests/test_test_census.py`::RealRepoTests::`test_this_repos_test_files_are_mostly_attributed`: US1422's new `tools/tests/test_ci_coverage_core.py` has no source module by name and no declared subject, so 34 test files are unattributed against the declared baseline of 33. Each unit's commit-time selection did not run these whole-repo guards; the push gate did. Nothing on origin is affected: the push was refused.

## Steps to Reproduce

`python3 -m pytest -q -p no:cacheprovider .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests tools/tests/test_test_census.py::RealRepoTests::test_this_repos_test_files_are_mostly_attributed` at main: 2 failed.

## Proposed Fix

Move each class (and the helper) above its module's main guard, unchanged; give `test_ci_coverage_core.py` the census's declared-subject marker naming the module it covers (`tools/test_census.py` `_declared_subject`), without raising the baseline.

## Acceptance Criteria

- [ ] **AC1** Given main with the two modules and the new tools test as landed, when the hygiene guard and the census attribution test run, then both pass with the census baseline unchanged at 33, and the moved classes' tests are still collected and pass
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement tools/tests/test_test_census.py::RealRepoTests::test_this_repos_test_files_are_mostly_attributed .claude/skills/sdlc-studio/scripts/tests/test_archive.py::ArchiveUlidIdsTests .claude/skills/sdlc-studio/scripts/tests/test_epic_index_derivation.py::UlidEpicRowTests
  - **Verified:** yes (2026-12-07)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
