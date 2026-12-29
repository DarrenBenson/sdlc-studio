# BG2266: A repair brief quotes one seat's rejection where two seats rejected the same round

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the build and review of BG2262 and BG2263, 2026-12-28
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T14:26:20Z

## Summary

On a high-risk unit two seats judge one delivery. When both reject it, `sprint.py lane brief --repair` quotes only the latest unanswered REJECT, so the first seat's finding is in the ledger and not in the repair prompt. The first seat's own re-review still raises it, so it is not lost, but it can cost a review round.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Record a REJECT from each of two seats in one round and run `sprint.py lane brief --units <id> --repair`: one seat's findings are missing.

## Proposed Fix

Quote every seat's unanswered REJECT of the round.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A repair brief quotes the findings of every seat whose rejection of the unit is unanswered
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lane_builder_brief.py::TwoSeatRepairTests::test_both_rejections_are_quoted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
