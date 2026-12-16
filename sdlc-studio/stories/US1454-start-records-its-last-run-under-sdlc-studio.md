# US1454: start records its last run under sdlc-studio/.local and the dashboard names it as not run this session

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0782
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/scripts/tests/test_status_start.py, changelog.d/US1454.md
> **Epic:** EP0413
> **Points:** 3
> **Depends on:** US1453
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** start records its last run under sdlc-studio/.local and the dashboard names it as not run this session
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0782 delivers it)

## Acceptance Criteria

- **AC1:** Given a fixture tree and session id S, when `status.py start` runs, then it writes `sdlc-studio/.local/start-last-run.json` holding S and the UTC time, and writes no other file. The session id is `SDLC_STUDIO_SESSION_ID` when set, else `CLAUDE_CODE_SESSION_ID`. Fails on: no record, a record outside `sdlc-studio/.local`, or any other file written
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_start_records_its_session_and_time_under_local
  - **Verified:** yes (2026-12-16)
- **AC2:** Given no record, or a record for another session id, when `status.py dashboard` renders under session S, then NEXT STEPS names `/sdlc-studio start` (script form `status.py start`) as not run this session; after `status.py start` runs under S the line is gone; and the `--brief` line is unchanged either way. Fails on: the line absent before the run, present after it, or added to the brief line
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_dashboard_names_start_until_it_runs_this_session
  - **Verified:** yes (2026-12-16)
- **AC3:** Given neither session variable is set, when the dashboard renders, then a record younger than 12 hours counts as this session and an older one shows the not-run line; and `status.py start` writes its record before it renders its own dashboard, so its output never carries the not-run line and two runs print the same. Fails on: a fresh record treated as not run, a stale one treated as run, or the not-run line inside start's own output
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_without_a_session_id_a_twelve_hour_window_defines_the_session
  - **Verified:** yes (2026-12-16)
- **AC4:** Given a record that is not valid JSON, when the dashboard renders, then it names start as not run and says the record could not be read, and exits 0. Fails on: a traceback, or a corrupt record read as a run this session
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartSessionRecordTests::test_an_unreadable_record_reads_as_not_run_and_is_named
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
