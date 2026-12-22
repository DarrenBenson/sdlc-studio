# US1444: `command_audit` runs every shipped command example in a scratch project and reports each that fails

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/command_audit.py, .claude/skills/sdlc-studio/scripts/tests/test_command_audit.py, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/help/, .claude/skills/sdlc-studio/templates/, changelog.d/US1444.md, .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py, .claude/skills/sdlc-studio/reference-scripts-surface.md
> **Epic:** EP0409
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** command_audit runs every shipped command example in a scratch project and reports each that fails
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: command_audit runs every shipped script example and names each that fails

- **Given** the fenced shell examples in `SKILL.md`, `help/*.md` and `templates/**/*.md` that invoke a skill script (`python3 <skill>/scripts/<name>.py ...` in any of its written prefixes)
- **When** `command_audit.py examples` runs
- **Then** it creates a scratch project with `init.py`, runs each example there with a fixed substitution for placeholders (`<skill>`, `...`, `<id>`-style ids seeded into the scratch project), and reports each that fails with its file and line; an example fails when the tool exits with a usage error, a traceback, or a refusal naming a required field or flag the example omits. An example that cannot run without real project history carries a `<!-- example: no-run (<reason>) -->` marker on the line before its fence and is reported as skipped with the reason, never silently
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleRunTests::test_a_broken_example_is_reported_and_a_marked_one_is_skipped_with_its_reason
- **Verified:** yes (2026-12-14)

### AC2: Invariant: Every shipped example runs or is marked with a reason

- **Given** this repository's skill tree
- **When** `command_audit.py examples` runs over it
- **Then** it reports no failing example and every skip carries a reason; examples it found broken are corrected in this story, not marked
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleParseCheckTests::test_every_shipped_example_names_a_real_script_whose_parser_accepts_it
- **Verified:** yes (2026-12-14)

### AC3: The check fails the gate it runs in

- **Given** a skill tree with one broken example
- **When** `command_audit.py examples` runs
- **Then** it exits non-zero, and exits 0 on a tree with none
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py::ExampleRunTests::test_the_exit_code_reflects_a_broken_example
- **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
