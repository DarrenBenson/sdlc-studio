# US1435: The goal-judged checklist row reads NOT RUN when the goal panel did not answer, so the readiness verdict counts it until it is waived

> **Status:** Done
> **Depends on:** US1433
> **Risk-class:** elevated
> **Delivers:** CR0779
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_readiness.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_signed_run_end_to_end.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_report_replaces_handoff.py, changelog.d/US1435.md
> **Epic:** EP0405
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** a goal the seats never answered to count against the run being ready to sign, even when the author judged it achieved
**So that** a 'Judged achieved' stamp beside a silent goal panel cannot reach me as a complete report (CR0779, D0704)

## Acceptance Criteria

### AC1: A silent goal panel holds readiness until it is answered or waived

- **Given** a run whose Sprint Goal the author judged achieved with `--goal-verdict`, and whose goal panel the close recorded as UNANSWERED with every seat silent; and a second run whose panel answered
- **When** the checklist is built (at close, on the filed report, and when `sprint sign` reads it) and `sprint_report.readiness` reads it (US1433)
- **Then** the first run's `goal-judged` row reads NOT RUN, its detail names the silent panel beside the author's verdict, and the verdict is not ready naming `goal-judged`; a checklist waiver recorded for `goal-judged` turns the row WAIVED and the verdict ready; the second run's row reads RAN with the author's verdict, as today. The row is answered in the close's own order, so a panel the close records after the checklist step is still read (`discharged_by: close` where needed). Fails on: a silent panel read as an answer; an author's verdict alone reading RAN when the panel is silent; a waiver not honoured.
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::GoalPanelReadinessTests::test_silent_goal_panel_holds_readiness_until_waived
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-07 | orchestrator | Groomed from CR0779 under D0704 |
| 2026-12-08 | builder | Repair after QA REJECT: Affects widened to `sprint.py` (the close re-reads readiness after the goal panel and clears the previous attempt's panel) and `test_sprint_sign_readiness.py` (the close-order test) |
| 2026-12-08 | builder | Affects widened to `test_lean_signed_run_end_to_end.py` and `test_lean_report_replaces_handoff.py`: their fixtures record the goal whole, so the close's goal panel is UNANSWERED and each waives `goal-judged` on the record, as they already waive the rows they cannot answer |
