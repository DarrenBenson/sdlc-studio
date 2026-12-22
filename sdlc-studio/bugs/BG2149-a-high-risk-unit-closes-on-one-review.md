# BG2149: A high-risk unit closes on one review seat through the small-change path

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, changelog.d/BG2149.md, .claude/skills/sdlc-studio/reference-sprint.md
> **Origin:** gap (US1050)
> **Evidence:** five-leg review before v6.8.0, CODE-2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:25Z

## Summary

`transition.small_change_standing` asks `conformance.critiqued_unmet` and never `critic.second_seat_owed`, so a high-risk unit reaches Fixed with one approval although its review brief says it takes two independent seats. Under `review.cross_family: block` the same function also gives a wrong reason: it calls a same-family approval a self-review.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py

## Steps to Reproduce

1. Mark a component high in `risk.components` and take a bug on it down the small-change path.
2. Record one qa APPROVE.
3. `transition.py set <id> Fixed` succeeds, while `critic.second_seat_owed` still says only the qa seat has approved.

## Proposed Fix

Ask `second_seat_owed` in `small_change_standing` and print its reason, and print the family reason when that is what refuses the approval.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A high-risk unit never reaches a delivered terminal on fewer seats than its risk class demands: on the small-change path one approval is refused naming the seat owed, and two close it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatTests::test_a_high_risk_fix_needs_both_seats
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** Under `review.cross_family: block` a same-family approval is refused for its family, not as a self-review
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatTests::test_a_same_family_approval_is_refused_for_its_family
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
