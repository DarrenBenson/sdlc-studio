# BG2146: The review dispatch misstates which seats a high-risk unit still owes in two rare states

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2146.md
> **Origin:** gap (US1219)
> **Evidence:** qa review of US1219, sdlc-studio/reviews/verdicts/US1219/905f7903d722-52280a4d.txt
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T12:06:32Z

## Summary

`sprint.py lane review` lists the seats a high-risk unit owes through `_owed_seats`. A unit built at the qa seat with one engineering APPROVE is told both approvals are held, while `critic.second_seat_owed` still reads it as owing a seat. A third seat whose APPROVE is stale is listed although two seats' approvals already count, so a surplus review is asked for. Nothing closes on either message, since the gate reads `second_seat_owed`.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Brief a high-risk unit with `sprint.py lane brief --seat qa` and record one engineering APPROVE.
2. Run `sprint.py lane review --units <id>`: it says both seats' approvals are held.
3. Try to close the unit: the gate says only the engineering seat has approved.

## Proposed Fix

Take the owed seats from `critic.second_seat_owed`, and offer a seat other than the builder's until two approvals count, never more.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The dispatch names exactly the seats the closing gate still needs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `sprint.py lane review` lists the seats a high-risk unit owes through `_owed_seats`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Take the owed seats from `critic.second_seat_owed`, and offer a seat other than the builder's until two approvals count, never more.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_seats_owed_are_those_the_closing_gate_still_needs
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
