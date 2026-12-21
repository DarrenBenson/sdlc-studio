# US1466: `verify_ac` lint warns on a new whole-suite Verify line, names the narrower form, and refuses it when armed unless an escape names why

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0793
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py, changelog.d/US1466.md, tools/test-noise-baseline.json
> **Epic:** EP0417
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** verify_ac lint warns on a new whole-suite Verify line, names the narrower form, and refuses it when armed unless an escape names why
**So that** CR0793 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: A whole-suite Verify line is warned, naming the narrower form

- **Given** a fixture story whose new Verify lines are `shell npm test`, `shell npx vitest run`, `shell npx playwright test` and a bare `pytest tests/test_x.py`, and the lint key unarmed
- **When** `verify_ac.py lint` reads the story
- **Then** each line gets a warning that names the form to use instead (a pytest node, vitest `-t`, Playwright `--grep`), and the exit code is unchanged. Fails on: a whole-suite line passing silently
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py::WholeSuiteLintTests::test_whole_suite_lines_warn_and_name_the_narrower_form
- **Verified:** yes (2026-12-21)

### AC2: A narrowed line is never flagged

- **Given** Verify lines `pytest tests/test_x.py::C::test_y`, `npx vitest run src/a.test.ts -t "name"` and `npx playwright test --grep @tag`
- **When** the lint reads them, armed and unarmed
- **Then** no warning or refusal is raised for any. Fails on: a false positive that punishes the narrow form
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py::WholeSuiteLintTests::test_narrowed_lines_are_not_flagged
- **Verified:** yes (2026-12-21)

### AC3: The config key arms a refusal

- **Given** the same fixture with the config key set to refuse
- **When** the lint reads the story
- **Then** each whole-suite line is refused with a non-zero exit, and the key and its default (off) are in config-defaults.yaml and reference-config.md. Fails on: an armed key that only warns
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py::WholeSuiteLintTests::test_armed_key_refuses_whole_suite_lines
- **Verified:** yes (2026-12-21)

### AC4: A recorded escape lets a genuine whole-suite line through

- **Given** a whole-suite Verify line followed by an escape that names why the subject is the whole suite, and one with an empty escape
- **When** the lint reads them armed
- **Then** the first passes and the empty escape is still refused. Fails on: an escape that is accepted without a reason
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py::WholeSuiteLintTests::test_a_named_escape_passes_and_an_empty_one_does_not
- **Verified:** yes (2026-12-21)

### AC5: Only new lines are judged (forward-only)

- **Given** a closed (Done) story holding a whole-suite line from before this ships
- **When** the lint runs armed
- **Then** the closed story is not flagged, per D0259 and D0265. Fails on: a rewrite or refusal of closed artefacts
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac_whole_suite_lint.py::WholeSuiteLintTests::test_closed_stories_are_not_judged
- **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Created via `new` (deterministic) |
