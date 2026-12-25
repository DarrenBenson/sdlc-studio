# BG2218: A saved brief for a second seat whose role holds a hyphen or a digit is no longer found

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py
> **Origin:** regression (BG2142)
> **Evidence:** the fourth qa review of BG2142, sdlc-studio/reviews/verdicts/BG2142/d18796a59a49-b4e24b78.txt
> **Distinct-from:** BG2142
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T15:35:18Z

## Summary

Since BG2142 the search for saved second-seat briefs takes a role of plain letters only, so a brief saved for a seat such as `cyber-security` is not found and is not cut again when the project first holds outside text. No later command names that file: `lane review` gives the command for a fresh brief. The default persona standard refuses such a role, so it needs `personas.standard: report` or looser.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

1. Set `personas.standard: report` and add a seat card with the role `cyber-security`.
2. Save a second-seat brief for it, then stamp a page as outside text.
3. The saved brief is not among those cut again.

## Proposed Fix

Take the role as the seat cards write it, in `lib/lanes.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every saved brief of a unit is found whatever the role of the seat it was cut for, and no other unit's is
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RepairBriefFilesTests::test_a_saved_brief_is_found_whatever_its_seats_role_holds
  - **Verified:** yes (2026-12-25)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test. Fixed with BG2142, whose repair brought it in |
| 2026-12-25 | Claude (v6.8 run 5) | Correction from its review: the fault was only ever in a draft of BG2142's repair. The commit before that repair finds these briefs, so no release had it |
