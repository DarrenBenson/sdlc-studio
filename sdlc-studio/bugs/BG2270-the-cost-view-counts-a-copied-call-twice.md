# BG2270: The cost view counts a copied call twice in dollars once the parent's transcript is gone

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the second review of BG2254, 2026-12-28
> **Distinct-from:** BG2254
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:59:02Z

## Summary

Where a forked session's parent has lost its transcript, or had it cut short, after a stamp saw the copied calls, the run's total is right but the cost view puts the copied call in both `orchestrator` and `gone <session>`, and a negative `difference` row cancels it in tokens. The dollars are not cancelled: $0.13 shown where $0.11 was spent, as before BG2254. The sentence under the row does not name this case. Three mutants of the count survive its tests, one of them equivalent.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`

## Steps to Reproduce

Fork a session, stamp both, remove the parent's transcript, then run `sprint.py cost --anatomy`.

## Proposed Fix

Take the stamped `sessions_copied` figure off the gone session's row, by model, so tokens and dollars both hold the call once. Pin each share's components and the largest usage over several sessions with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: Where a forked session's parent has lost its transcript, or had it cut short, after a stamp saw the copied calls, the run's total is right but the cost view...
- [ ] **AC2** The cost view's dollars and tokens hold a copied call once, whether or not the parent's transcript is still there
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py::ForkedSessionTests::test_a_gone_parent_leaves_the_copied_call_counted_once

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
