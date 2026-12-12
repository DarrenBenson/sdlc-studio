# BG1938: `test_repo_hygiene` `ProbeIsolationTests` snapshots `tests/` including `__pycache__`, so a concurrent pytest run fails it

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found when another landing ran its suite during a run. `ProbeIsolationTests._snapshot` lists every file under the tests directory with `rglob("*")`, `__pycache__` included, so a pytest process writing a `.pyc` in the same tree between the two snapshots makes `test_the_probe_fixtures_write_nothing_into_the_repository_tree` fail with no defect present.

## Steps to Reproduce

1. Run the test while another pytest process imports a test module in the same checkout.

## Proposed Fix

Skip `__pycache__` (and `.pyc` files) in `_snapshot`.

## Acceptance Criteria

- [ ] **AC1** The snapshot ignores `__pycache__` and compiled files, so a concurrent compile does not fail the test, while a real fixture written under tests/ still does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_repo_hygiene.py::ProbeIsolationTests::test_a_concurrent_pyc_does_not_fail_the_snapshot
  - **Verified:** yes (2026-12-12)

## Impact

A flaky red test during any concurrent work in the tree.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
