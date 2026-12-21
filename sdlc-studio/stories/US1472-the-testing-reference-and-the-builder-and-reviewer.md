# US1472: The testing reference and the builder and reviewer checklists state load tolerance and no live identifiers, and an armed lint refuses a test naming a forbidden identifier

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/reference-test-best-practices.md, .claude/agents/sdlc-builder.md, .claude/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_live_identifier_lint.py, changelog.d/US1472.md
> **Epic:** EP0417
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The testing reference and the builder and reviewer checklists state load tolerance and no live identifiers, and an armed lint refuses a test naming a forbidden identifier
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: The testing reference states the load-tolerance and no-live-identifier rules

- **Given** `reference-test-best-practices.md`
- **When** it is read
- **Then** it forbids fixed sleeps and wall-clock assertions (fake timers or generous polling), asks for timeouts scaled by one environment factor, and says tests name fixture identifiers only. Fails on: any of the three missing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_live_identifier_lint.py::LiveIdentifierLintTests::test_reference_states_the_load_and_identifier_rules
- **Verified:** yes (2026-12-21)

### AC2: The builder and reviewer checklists carry the same rules

- **Given** `.claude/agents/sdlc-builder.md` and `sdlc-reviewer.md`
- **When** each is read
- **Then** each checklist names the load-tolerance and live-identifier rules. Fails on: one agent file silent
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_live_identifier_lint.py::LiveIdentifierLintTests::test_agent_checklists_carry_the_rules
- **Verified:** yes (2026-12-21)

### AC3: An armed lint refuses a test file matching a forbidden live-identifier pattern

- **Given** config holding a pattern list and the arming key, and a fixture test file naming a matching device id
- **When** the lint runs
- **Then** it is refused naming the file, line and pattern. Fails on: a matching file passing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_live_identifier_lint.py::LiveIdentifierLintTests::test_armed_lint_refuses_a_forbidden_identifier
- **Verified:** yes (2026-12-21)

### AC4: The lint is off by default and passes clean files

- **Given** default config with the same file, and an armed run over a file naming only fixtures
- **When** the lint runs
- **Then** the first is not refused and the second passes. Fails on: a default-on lint or a false positive
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_live_identifier_lint.py::LiveIdentifierLintTests::test_lint_is_off_by_default_and_clean_files_pass
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
