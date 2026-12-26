# US1484: The release verify lane's after figures are taken from the v6.8 cut's release gate

> **Status:** Done
> **Parent:** CR0793
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md, changelog.d/US1484.md, sdlc-studio/retros/evidence/release-gate-v6.8.0-verify-lane.txt
> **Epic:** EP0417
> **Points:** 1
> **Persona:** Abena Osei

## User Story

**As a** delivery lead deciding whether the release gate is cheap enough to run
**I want** the v6.8 cut's release gate figures recorded beside the v6.7 ones
**So that** the claim that the gate costs less is judged on what was measured

## Acceptance Criteria

- **AC1:** CR0793's release verify lane table has an after row for the full form, holding the v6.8 cut release gate's verify wall-clock, criteria run, stories, count not run and count reused, with date, host and commit, and naming the committed evidence file that holds the lane's own printed line
  - **Verify:** grep "After, full .*2503 s.*3849 executable.*dbf3a216f" sdlc-studio/change-requests/CR0793-write-tests-that-are-cheap-to-run-at.md
  - **Verified:** yes (2026-12-26)
- **AC2:** The changed-only, solo retry and CI reuse rows say what the cut's gate could not show, as "not measured" with the reason, and no row still reads pending
  - **Verify:** manual read the three rows and the paragraph under the table, and check that none gives a figure the log does not hold
  - **Verified:** yes (2026-12-26, observed by the QA reviewer: every figure matches the raw gate log, and the unmeasured rows say so)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed: the cut's gate ran the full form, so the criterion asks for a full after row and for the other three to be marked not measured, as CR0793's correction of 2026-12-23 says |
