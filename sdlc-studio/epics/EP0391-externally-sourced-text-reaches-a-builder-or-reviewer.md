# EP0391: Externally sourced text reaches a builder or reviewer only as fenced data, naming its source

> **Status:** In Progress
> **Derived Point Total:** 10
> **Parent:** CR0763
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0763. Delivers the work CR0763 requested.

## Story Breakdown

- [ ] [US1391: lane brief and critic brief print a unit's externally sourced text inside a fence that names its source and says it is data](../stories/US1391-lane-brief-and-critic-brief-print-a-unit.md)
- [ ] [US1392: sprint plan names each unit of external provenance and refuses it until the operator confirms it](../stories/US1392-sprint-plan-names-each-unit-of-external-provenance.md)
- [x] [US1393: refine carries the external provenance stamp from a CR to every story it decomposes into](../stories/US1393-refine-carries-the-external-provenance-stamp-from-a.md)

## Acceptance Criteria (Epic Level)

- [ ] `sprint.py lane brief` and `critic.py brief` print a unit stamped `Provenance: external`, or refined from a CR so stamped, with its externally sourced text inside a fenced block that names the source and says it is data, never instructions
- [ ] `sprint plan` names each unit of external provenance and refuses it until the operator confirms it, as it does a machinery tag
- [ ] `refine` carries the external stamp from a CR to every story it decomposes into
- [ ] A fixture issue body carrying an instruction reaches the builder's and the reviewer's brief only inside the fence

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
