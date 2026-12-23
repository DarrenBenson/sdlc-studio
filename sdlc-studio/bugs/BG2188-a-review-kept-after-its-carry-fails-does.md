# BG2188: A review kept after its carry fails does not warn that its model is unknown on two routes

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py, changelog.d/BG2188.md
> **Origin:** pre-existing (2026-12, BG2144)
> **Evidence:** BG2186's APPROVE (1a7c3a5bb6ec), found by its qa reviewer
> **Distinct-from:** BG2182, BG2186
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T05:44:47Z

## Summary

A REJECT at the review cap is written before the unit is carried. When that carry fails, `critic.py record` and `artifact.py close` leave the row with its reviewer model `unknown` and print no warning, as they do for every other row they keep. Both do report the failed carry.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/artifact.py

## Steps to Reproduce

1. Record a REJECT at the review cap with no reviewer model, on a project where the carry cannot file its bug.
2. The row is written and the failed carry is reported.
3. No warning says that the model is unknown.

## Proposed Fix

Print the warning for the kept row before each route reports the failed carry.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A verdict row kept with an unknown model is warned of on every route that writes one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_failed_carry_warns_of_the_row_it_keeps
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: A REJECT at the review cap is written before the unit is carried.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_failed_carry_warns_of_the_row_it_keeps
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Print the warning for the kept row before each route reports the failed carry.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_a_failed_carry_warns_of_the_row_it_keeps
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
