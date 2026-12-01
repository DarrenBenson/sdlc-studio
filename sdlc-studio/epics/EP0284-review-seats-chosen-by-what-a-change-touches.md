# EP0284: Review seats chosen by what a change touches, and each seat briefed through its own lens

> **Status:** In Progress
> **Parent:** CR0627
> **Parent:** CR0622
> **Derived Point Total:** 31
> **Parent:** CR0620
> **Created:** 2026-10-09
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0620. Delivers the work CR0620 requested.

## Story Breakdown

- [ ] [US1029: critic.py seats names the review seats a unit's files and type call for, and why](../stories/US1029-critic-py-seats-names-the-review-seats-a.md)
- [ ] [US1030: critic.py brief with no --seat briefs the seat the unit calls for and says why](../stories/US1030-critic-py-brief-with-no-seat-briefs-the.md)
- [ ] [US1031: sprint plan names the seats that have not read the Sprint Goal](../stories/US1031-sprint-plan-names-the-seats-that-have-not.md)
- [ ] [US1032: A second seat's verdict is its own round, so its REJECT is repaired rather than carried](../stories/US1032-a-second-seat-s-verdict-is-its-own.md)
- [ ] [US1033: Two seats each rejecting once is two repair rounds, not a non-converging unit](../stories/US1033-two-seats-each-rejecting-once-is-two-repair.md)
- [x] [US1034: critic.py seats adds a second, different seat to a high-risk unit](../stories/US1034-critic-py-seats-adds-a-second-different-seat.md)
- [x] [US1035: The sprint report names a high-risk unit only one seat reviewed](../stories/US1035-the-sprint-report-names-a-high-risk-unit.md)
- [x] [US1036: goal-review brief --seat briefs each seat through its own review card](../stories/US1036-goal-review-brief-seat-briefs-each-seat-through.md)
- [ ] [US1037: Each seat's goal-review brief carries that seat's own questions](../stories/US1037-each-seat-s-goal-review-brief-carries-that.md)
- [ ] [US1038: The QA seat's goal-review brief lists the batch criteria no executable check covers](../stories/US1038-the-qa-seat-s-goal-review-brief-lists.md)

## Delivered design for the high-risk second seat

US1034 and US1035 are Superseded: a high-risk unit is defined by its `Risk-class` from `risk.components`, as CR0696 specified and US1152 to US1154 delivered, not by the points and paths thresholds. Decision D0678 (restating D0511) holds the ruling; per-seat rounds (US1032, US1033) remain this epic's work.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-09 | sdlc-studio | Created via `new` (deterministic) |
