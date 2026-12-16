# US1455: The agent-instructions start-here list names the one start command in skill and script form

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0782
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/templates/agent-instructions.md, .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py, .claude/skills/sdlc-studio/scripts/tests/test_init.py, changelog.d/US1455.md
> **Epic:** EP0413
> **Points:** 1
> **Depends on:** US1453
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The agent-instructions start-here list names the one start command in skill and script form
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0782 delivers it)

## Acceptance Criteria

- **AC1:** Given templates/agent-instructions.md, when its Operating doctrine section is read, then the start-here list is one step naming `/sdlc-studio start` and its script form `python3 <skill>/scripts/status.py start`, run before substantive work and again after any compaction or reset, the four separate steps are gone, and the template stays within its 5,000-character cap. Fails on: either form missing, the old four-step list still present, or the cap exceeded
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_agent_instructions_budget.py::AgentInstructionsBudgetTests::test_the_start_here_list_names_the_one_start_command
  - **Verified:** yes (2026-12-16)
- **AC2:** Given a fresh project, when `init` writes its AGENTS.md, then the file carries that one step in both forms and `validate.py instructions` reports 0 errors, 0 warnings and 0 info (the doctrine, LATEST.md and compaction markers still present). Fails on: the step missing from the written file, or any validate finding
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_init.py::AgentInstructionsStartCommandTests::test_init_writes_the_start_command_and_still_validates
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
