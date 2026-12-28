# EP0401: The v6.6.0 tag run's frictions that CR0762 does not cover

> **Status:** In Progress
> **Derived Point Total:** 9
> **Parent:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0770. Delivers the work CR0770 requested.

## Story Breakdown

- [x] [US1416: lane accept's behaviour when a criterion goes red after the move to Fixed is stated and tested, and its output says which](../stories/US1416-lane-accept-s-behaviour-when-a-criterion-goes.md)
- [x] [US1417: Every reviewer brief names a private scratch directory, and lane brief --repair creates no worktree for a fresh start](../stories/US1417-every-reviewer-brief-names-a-private-scratch-directory.md)
- [ ] [US1418: A criterion that runs the release bar inside a unit the bar counts is refused, naming the self-reference](../stories/US1418-a-criterion-that-runs-the-release-bar-inside.md)
- [x] [US1419: A unit that corrects a release-notes claim is briefed with every shipped page that states the same claim](../stories/US1419-a-unit-that-corrects-a-release-notes-claim.md)

## Acceptance Criteria (Epic Level)

- [ ] `lane accept` honours its `--timeout` for the criteria run, and the cap's carry path lets the operator rule on another round before drive drops the unit, with the round count carried across `batch add` and the brief naming the reviewer a carried unit must resume
- [ ] `lane brief --repair` creates no worktree for a fresh start, the in-flight warning omits a unit whose status is terminal, and every reviewer brief names a private scratch directory
- [ ] `file_finding.py` or `sprint plan` refuses a criterion that runs `known_issues.py bar` in the unit's own delivery while the unit is in the population the bar counts, naming the self-reference
- [ ] `lane accept`'s behaviour when a criterion goes red after the move to Fixed is stated and tested: the status either holds at Fixed with the red run recorded, or returns, and the output says which
- [ ] A unit that corrects a release-notes claim is briefed with every shipped page that states the same claim, found by searching for the claim, not only the files its Affects names

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
