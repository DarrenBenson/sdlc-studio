# BG2108: A commit that changes sdlc-studio/prd.md does not select `test_lean_prd_refresh`, so a PRD edit with no Changelog row passes the commit hook and reddens main

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, tools/tests/test_lean_prd_refresh.py, changelog.d/BG2108.md
> **Origin:** gap (2026-12-21 v6.8 run 2)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-21T01:03:41Z

## Summary

Twice in RUN-01MAAV49 a commit changed the PRD and passed its pre-commit selection, then left `tools/tests/test_lean_prd_refresh.py`::PrdRulesTests::`test_every_prd_change_since_6_1_0_has_a_changelog_row` red on main: f0e366b64 (BG2106) and 707717051 (BG2107's first commit, whose own new row did not name BG2107). The rule is checked only at the push boundary, which on agentbox01 tonight could not run, so the red was found by another unit's selection. The check also cannot pass for the commit that adds the row unless the row names that commit's own unit, which nobody is told.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `tools/tests/test_lean_prd_refresh.py`

## Steps to Reproduce

1. Stage a one-line change to sdlc-studio/prd.md with no Changelog row and commit under a unit id.
2. The pre-commit selection passes.
3. `python3 -m pytest -q tools/tests/test_lean_prd_refresh.py` on the new HEAD fails naming the commit.

## Proposed Fix

Make the commit selection pick `test_lean_prd_refresh` (and the TRD and TSD refresh tests) when the staged set includes the page it guards, and have the failure say the row must name the committing unit's own id.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A commit that changes a page a refresh rule guards runs that rule before it lands.
  - **Verify:** manual a PRD edit with no Changelog row is refused at commit in a throwaway clone
- [ ] **AC2** AC2: Staging a PRD change selects `test_lean_prd_refresh` in gate.py --suite-decision --staged, and the commit is refused when the Changelog does not name its unit.
  - **Verify:** manual stage a PRD edit in a throwaway clone and read the --suite-decision output and the commit's refusal

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
