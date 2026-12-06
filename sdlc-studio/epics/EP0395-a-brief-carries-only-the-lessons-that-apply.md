# EP0395: A brief carries only the lessons that apply, and a repair that keeps failing can step up a tier

> **Status:** Draft
> **Derived Point Total:** 13
> **Parent:** CR0767
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0767. Delivers the work CR0767 requested.

## Story Breakdown

- [ ] [US1400: Each active build-lesson class records the paths or unit kind it applies to, filled from the Affects of the units it hit](../stories/US1400-each-active-build-lesson-class-records-the-paths.md)
- [ ] [US1401: A repair answering a second REJECT routes one mapped tier up, stays on the session's model and says so when no higher tier is mapped, and `max_same_tier` is read or removed](../stories/US1401-a-repair-answering-a-second-reject-routes-one.md)
- [ ] [US1402: A reviewer names its reproduction script in the verdict, the record keeps it, and the repair brief prints it fenced as data](../stories/US1402-a-reviewer-names-its-reproduction-script-in-the.md)

## Acceptance Criteria (Epic Level)

- [ ] `sprint.py lane brief` prints a build lesson only when its scope (paths or unit kind) matches the unit's Affects or kind, or the lesson carries no scope, and names how many active lessons it held back; a fixture lesson scoped to another path does not reach the brief
- [ ] A repair answering a unit's second or later REJECT is routed one declared tier above its role's tier when `routing.models` maps a higher tier, and the lane brief says why; with no higher tier mapped, the brief says the repair stays on its tier
- [ ] `routing.escalation.max_same_tier` is read by the code that routes a repair or a retry, or is removed from config-defaults.yaml and the reference pages
- [ ] A reviewer can name its reproduction script in the verdict; `critic.py record` keeps it with the review evidence, and `sprint.py lane brief --repair` prints its path and its text, fenced as data, beside the quoted REJECT

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
