# BG1947: `test_solution_review_record` expects config.get's once-per-process warning, so it fails when an earlier test in its process already printed it

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py, changelog.d/
> **Severity:** High
> **Points:** 1

## Summary

config.get prints its 'could not load .config.yaml' warning once per process (the module-level `_DEGRADE_WARNED` flag). SolutionReviewRecordTests::`test_a_malformed_setting_is_refused_by_name` asserts that warning appears for a malformed `review: [unclosed` config, without resetting the flag. When an earlier test in the same process has already tripped the warning (`test_config.py`::GracefulDegradeTests does), the assertion fails. Run B's push of main (b9c841bee) put both modules in one CI shard, so CI's skill-suite shard 6 is red on main. Locally the parallel suite ran them in different workers, so the push gate passed.

## Steps to Reproduce

Run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::GracefulDegradeTests .claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py::SolutionReviewRecordTests::test_a_malformed_setting_is_refused_by_name` in one process: the second fails with 'could not load .config.yaml' not found in ''.

## Proposed Fix

Reset `config._DEGRADE_WARNED` to False before the malformed-config call in the test (the way `test_config_parse_cache.py` already does), so the test owns the state it asserts on.

## Acceptance Criteria

- [ ] **AC1** the malformed-config warning assertion passes when GracefulDegradeTests runs first in the same process
  - **Verify:** manual run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_config.py::GracefulDegradeTests .claude/skills/sdlc-studio/scripts/tests/test_solution_review_record.py::SolutionReviewRecordTests::test_a_malformed_setting_is_refused_by_name -p no:xdist` in one process and see both pass

## Impact

main is red in CI, so every push after Run B's close fails the Lint workflow until fixed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
