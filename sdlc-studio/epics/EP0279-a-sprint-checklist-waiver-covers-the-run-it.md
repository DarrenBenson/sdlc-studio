# EP0279: A sprint-checklist waiver covers the run it names, until the date it names, and the waive help says which subjects take a scope

> **Status:** Superseded
> **Derived Point Total:** 16
> **Parent:** CR0614
> **Created:** 2026-10-09
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0614. Delivers the work CR0614 requested.

## Story Breakdown

- [x] [US1007: A sprint-checklist waiver scoped to one run covers that run's close and no other](../stories/US1007-a-sprint-checklist-waiver-scoped-to-one-run.md)
- [x] [US1008: A sprint-checklist waiver scoped to a unit in one run answers that unit's part of a row and nothing else](../stories/US1008-a-sprint-checklist-waiver-scoped-to-a-unit.md)
- [x] [US1009: A sprint-checklist waiver can carry an expiry date, after which its row is enforced again](../stories/US1009-a-sprint-checklist-waiver-can-carry-an-expiry.md)
- [x] [US1010: decisions.py waive says exactly which subjects take a scope tail and what an unscoped waiver covers, and refuses a tail nothing reads](../stories/US1010-decisions-py-waive-says-exactly-which-subjects-take.md)

## Acceptance Criteria (Epic Level)

- [ ] A sprint-checklist waiver can name a unit (or run) it covers, and covers nothing else
- [ ] A waiver can carry an expiry (a run id or date) after which the row is enforced again
- [ ] The --subject help states exactly which rules accept a scope tail

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-10-09 | sdlc-studio | Created via `new` (deterministic) |
