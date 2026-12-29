# BG2240: A repair briefed by hand is landed by drive step as round 1, and no reviewer is named to resume

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py,.claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py,changelog.d/
> **Origin:** pre-existing (the BG2230 round two review: the same probe gives the same result at 138aa80b3)
> **Evidence:** sdlc-studio/reviews/verdicts/BG2230/3a9c05a547d6-aaacc972.txt
> **Distinct-from:** BG2230
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (v6.9 run 1); human; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T03:59:02Z

## Summary

When a repair brief is refused, the stop's record tells the operator to run `sprint.py lane brief --repair` by hand. After that builder returns, `drive step --after` prints the reviewer's prompt as round 1 and names no reviewer to resume, because the landing asks for the stage `repair` alone (lib/drive.py, near line 873). Belongs with CR0762, which v6.9 run 2 builds.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py

## Steps to Reproduce

1. Under `sprint drive step`, have a reviewer reject a unit and the repair brief be refused. 2. Run `sprint.py lane brief --repair` by hand, build the repair, and run `drive step --after <agent>`. It prints `the reviewer's prompt (round 1)`.

## Proposed Fix

Read the round and the reviewer from the recorded REJECT, not from the stage name.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A landing that answers a REJECT is briefed as the next round and names the reviewer to resume, however the repair was briefed. After a repair briefed by hand, drive step prints the reviewer's prompt as the next round and names the reviewer whose REJECT it answers
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::HandBriefedRepairTests::test_a_hand_briefed_repair_takes_the_next_round

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | Claude (v6.9 run 1) | Filed |
| 2026-12-29 | Claude (v6.9 run 4) | Groomed for the run |
