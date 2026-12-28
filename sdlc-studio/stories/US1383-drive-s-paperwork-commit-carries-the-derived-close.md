# US1383: Drive's paperwork commit carries the derived close of the story's epic and request, and reconcile settle settles a request-derivable close

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py, changelog.d/US1383.md
> **Epic:** EP0390
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Drive's paperwork commit carries the derived close of the story's epic and request, and reconcile settle settles a request-derivable close
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The derived closes land with the story that caused them

- **Given** a story whose close finishes its epic, and an epic whose close finishes its request
- **When** drive's paperwork commit is made, and `reconcile.py settle` is run over the same staged story
- **Then** both close the epic and the request through `transition.py` and commit or stage their files and indexes, and `reconcile.py detect` finds no drift after either. A request with a child still open stays open, and a close its gates refuse is named and left. Fails on: a second commit needed, or a request closed early
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_drive_paperwork_light_rereview.py::DerivedCloseTests::test_the_epic_and_the_request_close_in_the_same_commit
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
