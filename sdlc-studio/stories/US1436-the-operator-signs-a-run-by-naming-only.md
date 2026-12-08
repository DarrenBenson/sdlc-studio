# US1436: The operator signs a run by naming only who signs, from one skill command

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0780
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/help/arguments.md, changelog.d/US1436.md, .claude/skills/sdlc-studio/scripts/tests/test_run_open_across_checkouts.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_close_output_vocabulary.py, .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_awaiting_signature_status.py
> **Epic:** EP0406
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The operator signs a run by naming only who signs, from one skill command
**So that** CR0780 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A positional name signs exactly as --principal does

- **Given** a run closed and awaiting signature, and a clone of it
- **When** the operator runs `sprint.py sign "<name>"` in one and `sprint.py sign --principal "<name>"` in the other, neither naming `--report`
- **Then** both sign the report the run names with the same signature block and exit 0; given both a positional name and a different `--principal`, the command is refused and nothing is signed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::PositionalPrincipalTests::test_a_positional_name_signs_as_the_principal_flag
- **Verified:** yes (2026-12-08)

### AC2: Every refusal the sign makes today holds for the short form

- **Given** a run whose unit was authored or reviewed by the named principal, and a run whose report page changed after the close
- **When** `sprint.py sign "<name>"` is run on each
- **Then** each is refused with the same message and exit code as `sprint.py sign --principal "<name>"` gives, and nothing is signed. Fails on: a short form that skips any check the flag form makes
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::PositionalPrincipalTests::test_the_short_form_keeps_every_refusal
- **Verified:** yes (2026-12-08)

### AC3: Every hint that tells the operator how to sign names the skill command

- **Given** the close's next-step line, the filed report's sign line, the run-awaiting-signature line and the handoff's sign line, which today print `sprint.py sign --report RPTxxxx --principal ...`
- **When** each is printed
- **Then** each names `/sdlc-studio sprint sign "<name>"` first and keeps the script form, `sprint.py sign "<name>"`, for a harness without the skill command; none tells the operator to type `--report` for the run's own report
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::SignHintTests::test_every_sign_hint_names_the_skill_command_and_keeps_the_script_form
- **Verified:** yes (2026-12-08)

### AC4: The sprint help documents the command

- **Given** `help/sprint.md` and `help/arguments.md`
- **When** an operator or agent reads how to sign a run
- **Then** both show `/sdlc-studio sprint sign "<name>"` and say it runs `sprint.py sign` with the report the run names; the optional `--strike` and `--delegated --decision` forms are shown passing through
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_sign_command.py::SignHelpTests::test_the_help_documents_the_one_command_sign
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Created via `new` (deterministic) |
