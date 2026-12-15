# US1441: Every filed finding records its origin and the run report counts them by origin

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/templates/core/bug.md, .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/US1441.md, .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/triage.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py
> **Epic:** EP0409
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Every filed finding records its origin and the run report counts them by origin
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A filed bug records its origin; an unknown origin is refused and a missing one is derived and marked

- **Given** `file_finding.py file --type bug` by flags and by fields file, and `templates/core/bug.md`
- **When** a bug is filed with `--origin regression|gap|pre-existing` and a source (the unit id it came from, or a rough date for pre-existing)
- **Then** the bug carries `> **Origin:** <value> (<source>)`; a value outside the three, or a value with no source, is refused before any id is reserved, naming the allowed values; a filing that names no origin is written with a derived origin marked as derived (`derived: its filer named no origin`) and a warning on stderr, as a missing reach is, so existing callers keep working and the derived value is never counted as a recorded origin
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::FilingOriginTests::test_a_bug_records_its_origin_and_an_unknown_one_is_refused
- **Verified:** yes (2026-12-15)

### AC2: Invariant: Every path that writes a bug writes a valid origin

- **Given** every bug writer US1446's AC2 lists (artifact new and batch, file_finding by flags and fields file, triage, critic's carry, and any other the builder finds)
- **When** each writes a bug in a throwaway project
- **Then** each bug carries an Origin from the three values: a writer with no filer to ask derives it (critic's carry maps a `[regression]` finding to regression, `[new]` and `[gap]` to gap, `[pre-existing]` to pre-existing; triage records pre-existing with the Issue's date), and `validate.py check` reports an Open bug under US1440's rule whose Origin is missing or outside the vocabulary. Fails on: any writer producing a bug with no Origin line, or validate passing one
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::EveryWriterOriginTests::test_every_bug_writer_records_a_valid_origin_and_validate_checks_it
- **Verified:** yes (2026-12-15)

### AC3: The run report counts the run's findings by origin

- **Given** a run that raised bugs with each of the three origins and one legacy bug with none
- **When** `sprint_report.py` builds the report
- **Then** the report shows the count of findings raised in the run by origin (regression, gap, pre-existing, and unrecorded for any without one), so the trend can be read run over run
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_finding_origin.py::ReportOriginTests::test_the_report_counts_findings_raised_in_the_run_by_origin
- **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
