# US1370: `sprint drive step` commits a light re-review's paperwork answering a full REJECT without a refusal from the conformance lane

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0760
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/conformance.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step_guards.py, .claude/skills/sdlc-studio/scripts/tests/test_conformance.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py, changelog.d/US1370.md
> **Epic:** EP0388
> **Points:** 5
> **Persona:** Jonah Reyes

## User Story

**As** Jonah Reyes, team lead of a three-developer team running the skill's sprints on an inherited codebase
**I want** `sprint drive step` to commit a light re-review's paperwork, answering a full REJECT recorded in the same run, without a refusal from the pre-commit conformance lane
**So that** drive's own paperwork order goes through without a hand-made commit to work round it

## Acceptance Criteria

### AC1: drive commits a light re-review answering a full REJECT

- **Given** a run in which a unit's full-tier REJECT and the light re-review APPROVE that answers it are both recorded and not yet committed, the order `drive step` produces
- **When** `sprint.py drive step` commits the paperwork
- **Then** the commit hooks accept it with no conformance refusal, and the REJECT row reaches history no later than the APPROVE that answers it
- **Fails on:** HEAD, where the conformance lane refuses drive's single paperwork commit (US1360; worked round by hand in 5161ffebd)
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py::DrivePaperworkLightRereviewTests::test_drive_commits_a_light_rereview_answering_a_full_reject
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py drive step`

### AC2: a light re-review answering no recorded REJECT is still refused

- **Given** a light re-review APPROVE whose full REJECT is recorded neither in history nor in the same commit
- **When** it is committed
- **Then** the conformance lane refuses it, as today
- **Fails on:** a fix that relaxes the rule instead of ordering the paperwork
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py::DrivePaperworkLightRereviewTests::test_a_light_rereview_answering_no_recorded_reject_is_still_refused
- **Verified:** yes (2026-12-02)
- **Caller:** the pre-commit conformance lane, through `conformance.py`

## Summary

`drive step` commits a REJECT's row only together with the APPROVE that answers it. The pre-commit conformance lane counts a light re-review of a full REJECT only once the REJECT's row is already in history, so drive's own order was refused in run twenty-nine (CR0760, item 7). Drive's paperwork must go through on its own, and the rule must still refuse a light re-review that answers nothing.

## Scope notes

- Two commits from drive (the REJECT row and its verdict file first) is the shape the hand fix used; a conformance rule that also accepts a REJECT row in the same commit is the alternative. Keep the refusal in AC2 either way.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0760 and the run-twenty-nine evidence |
