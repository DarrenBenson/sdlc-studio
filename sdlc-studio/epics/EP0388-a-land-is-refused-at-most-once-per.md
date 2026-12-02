# EP0388: A land is refused at most once per cause

> **Status:** In Progress
> **Derived Point Total:** 19
> **Parent:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0760. Delivers the work CR0760 requested.

## Story Breakdown

- [ ] [US1366: `sprint lane brief` states the self-check's claim-surface rules and the command that lists the commit's selected test modules](../stories/US1366-sprint-lane-brief-states-the-self-check-s.md)
- [ ] [US1367: `sprint lane land` leaves no tracked file deleted at the root after it writes a self-check record](../stories/US1367-sprint-lane-land-leaves-no-tracked-file-deleted.md)
- [x] [US1368: `file_finding.py` refuses a flag-passed field carrying a completed-substitution mark and accepts the same text through `--fields-file`](../stories/US1368-file-finding-py-refuses-a-flag-passed-field.md)
- [x] [US1369: A land waits for, or names, a push gate holding the gate host before its commit hooks start](../stories/US1369-a-land-waits-for-or-names-a-push.md)
- [x] [US1370: `sprint drive step` commits a light re-review's paperwork answering a full REJECT without a refusal from the conformance lane](../stories/US1370-sprint-drive-step-commits-a-light-re-review.md)

## Acceptance Criteria (Epic Level)

- [ ] `sprint.py lane brief` prints the claim surfaces the unit's self-check will accept and require, and the command that lists the commit's selected test modules
- [ ] `sprint.py lane land` commits the self-check records it writes, or names them for the paperwork commit, so no tracked file is left deleted at the root
- [ ] `file_finding.py` refuses, rather than warns on, a field carrying a completed-substitution mark unless the caller passes the field through `--fields-file`
- [ ] A land whose commit hooks would contend with a running push gate on the gate host waits for it or says so before starting
- [ ] `sprint.py drive step` commits a light re-review's paperwork, answering a full REJECT recorded in the same run, without a refusal from the pre-commit conformance lane

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
