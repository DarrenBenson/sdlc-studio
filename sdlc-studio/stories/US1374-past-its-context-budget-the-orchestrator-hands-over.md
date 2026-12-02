# US1374: Past its context budget the orchestrator hands over to a fresh context at the next wave boundary, and a harness that cannot restart it records the skip

> **Status:** Done
> **Depends on:** US1371
> **Risk-class:** elevated
> **Delivers:** CR0761
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/resume_brief.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/tests/test_sprint_handoff.py, .claude/skills/sdlc-studio/scripts/tests/test_resume_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_wave_boundary_docs.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/help/sprint.md, changelog.d/, .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py, changelog.d/US1374.md
> **Epic:** EP0389
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation whose teams use different coding agents
**I want** the orchestrator to hand over to a fresh context at the next wave boundary once its context passes a budget, from a handover file `sprint` writes
**So that** a long run stops paying for a 240k-token context on every orchestrator call, and a harness that cannot restart keeps going and says so

## Acceptance Criteria

### AC1: past the budget at a wave boundary the run writes the handover and says to restart

- **Given** an orchestrator session whose context, as the cost meter reads it, exceeds `sprint.orchestrator_context_budget` (default 150000 tokens)
- **When** the run reaches a wave boundary, every lane of the wave accepted and none in flight
- **Then** `sprint` writes the resume brief and tells the orchestrator to continue in a fresh context with `sprint.py resume`
- **Fails on:** HEAD, where the budget is only a flag in the report
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_past_the_budget_at_a_wave_boundary_the_run_writes_the_handover
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py drive step`, and `sprint.py handoff`

### AC2: below the budget nothing is asked

- **Given** the same session with its context below the budget
- **When** the wave boundary is reached
- **Then** no handover is asked for
- **Fails on:** a handover at every boundary, which pays a fresh context's start-up for nothing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_below_the_budget_no_handover_is_asked
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py drive step`

### AC3: an unreadable context or a harness that cannot restart is recorded and the run continues

- **Given** a harness whose context size the meter cannot read, or an orchestrator that reports it cannot restart
- **When** the wave boundary is reached
- **Then** the run continues, and the run's record and `sprint.py report` say the handover was skipped and why
- **Fails on:** a run that stops, or a skip nobody can see
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_orchestrator_handover.py::OrchestratorHandoverTests::test_a_skipped_handover_is_recorded_and_the_run_continues
- **Verified:** yes (2026-12-02)
- **Caller:** `sprint.py drive step` and `sprint.py report`

## Summary

Run twenty-nine's orchestrator took 26.5% of the spend over 923 calls averaging 242k tokens of context (CR0761). The size check, the resume brief and the wave-boundary test all exist; what is missing is acting on them. Past a configured budget the run hands over at the next wave boundary, and where that cannot happen it continues and records the skip.

## Scope notes

- Guard tests on retired handoff surfaces (`test_lean_retired_handoff_surface.py`) may object to a new record; reuse the resume brief rather than adding a surface.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-01 | orchestrator | Groomed for run thirty: criteria authored from CR0761 and the run-twenty-nine evidence |
