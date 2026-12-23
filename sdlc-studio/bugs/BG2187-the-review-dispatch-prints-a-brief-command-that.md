# BG2187: The review dispatch prints a brief command that is refused when the rejecting reviewer names no seat

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2187.md
> **Origin:** pre-existing (2026-12, US1219)
> **Evidence:** BG2184's APPROVE (00cdeb96affa), found by its qa reviewer; 44b2bc5be prints the same
> **Distinct-from:** BG0381, BG1609
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAGDKE - raised during the run, 2026-12-23T05:01:55Z

## Summary

When a high-risk unit's standing REJECT came from a reviewer who names no seat, such as `Sam`, `sprint.py lane review` offers that reviewer's name as a seat and prints `critic.py brief --unit <id> --seat Sam`. That command exits 2, since `Sam` is no seat. The closing gate reads the REJECT correctly.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Record a REJECT on a high-risk unit with `--reviewer Sam`.
2. Run `sprint.py lane review --units <id>`.
3. Run the brief command it prints: it is refused with exit 2.

## Proposed Fix

For a reviewer with no seat, say that their REJECT stands and name them, and print a brief command only for a seat `critic.py brief` takes.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every brief command the dispatch prints is one `critic.py brief` accepts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_reject_from_no_seat_prints_no_brief_command
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: When a high-risk unit's standing REJECT came from a reviewer who names no seat, such as `Sam`, `sprint.py lane review` offers that reviewer's name as a seat...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_reject_from_no_seat_prints_no_brief_command
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: For a reviewer with no seat, say that their REJECT stands and name them, and print a brief command only for a seat `critic.py brief` takes.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_reject_from_no_seat_prints_no_brief_command
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
| 2026-12-23 | Claude (v6.8 cut run) | Round 1 repair: the dispatch asks the resolver the brief uses, so a role only a legacy card declares prints no command |
