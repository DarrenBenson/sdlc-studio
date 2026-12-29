# US1490: The sprint commands' own next steps and verdicts stand outside the fence

> **Status:** Done
> **Supersedes:** BG2277
> **Risk-class:** elevated
> **Delivers:** CR0800
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py, changelog.d/US1490.md, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/lib/outside_text.py
> **Epic:** EP0423
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The sprint commands' own next steps and verdicts stand outside the fence
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0800 delivers it)

## Acceptance Criteria

### AC1: The next step is the tool's own

- **Given** each `sprint`, `critic`, `transition`, `verify_ac` and `status` command that ends by naming the next command, its result or its refusal
- **When** its output is read through a pipe
- **Then** that line stands outside the fence with only ids, numbers and the tool's own words in it, and the project's text it speaks of stays inside
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::OwnWordsTests::test_next_steps_and_results_stand_outside
- **Verified:** yes (2026-12-29)

### AC2: No project text is said to be the tool's

- **Given** every call that marks a line as the tool's own
- **When** a test reads them from the code
- **Then** each passes a literal template, and a value that is not an id, a hash, a number, a date or a listed kind puts its line back in the fence
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::OwnWordsTests::test_a_template_is_a_literal_and_a_value_is_checked
- **Verified:** yes (2026-12-29)

### AC3: The commands that already fence do it once

- **Given** `lane land`, `lane accept`, `lane return`, `drive` and the brief commands
- **When** each is run through a pipe
- **Then** no fence stands inside another, `drive` still reads the answers it steps by, and a brief is printed byte for byte as it is saved
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_output_gateway.py::OwnWordsTests::test_output_already_marked_is_not_marked_again
- **Verified:** yes (2026-12-29)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
