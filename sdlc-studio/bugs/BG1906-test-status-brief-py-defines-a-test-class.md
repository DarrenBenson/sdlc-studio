# BG1906: `test_status_brief.py` defines a test class after its main guard, so main is red on the repo-hygiene guard check

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_status_brief.py, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py
> **Severity:** High
> **Points:** 1

## Summary

BG1898 added BriefDocSampleTests to `tests/test_status_brief.py` after the module's `if __name__ == "__main__": unittest.main()` block. The repo-hygiene check GuardAtEofTests::`test_every_main_guard_is_the_last_statement` requires every main guard to be the last statement, and it fails on main. Running the file directly also skips the new class. The landing gate did not select `test_repo_hygiene.py` for that change, so it landed red.

## Steps to Reproduce

On main, run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py -k GuardAtEof`: it fails naming test_status_brief.py.

## Proposed Fix

Move BriefDocSampleTests above the main guard in `test_status_brief.py` so the guard is the last statement.

## Acceptance Criteria

- [ ] **AC1** The main guard in `test_status_brief.py` is the last statement and the repo-hygiene guard check passes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::GuardAtEofTests::test_every_main_guard_is_the_last_statement
  - **Verified:** yes (2026-12-11)

## Impact

main is red on a repository hygiene test, so every push-boundary full suite fails until it is fixed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
