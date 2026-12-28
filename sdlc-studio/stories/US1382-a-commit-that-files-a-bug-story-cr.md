# US1382: A commit that files a bug, story, CR or RFC selects the shell-hazard corpus scan

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0762
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_shell_hazard_rate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py, changelog.d/US1382.md
> **Epic:** EP0390
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A commit that files a bug, story, CR or RFC selects the shell-hazard corpus scan
**So that** CR0762 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Filing an artefact selects the scan that reads it

- **Given** a staged change to a file under bugs, stories, change-requests or rfcs, one to an epic, and one to a script
- **When** `gate.py --suite-decision --staged` is run
- **Then** the first selects the test module that scans artefact prose for shell hazards, beside what is selected today, and the other two select what they did. In a project with no such module nothing changes. Fails on: a filing that does not select the scan
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_selection_reaches_loaders.py::ArtefactScanTests::test_a_filed_artefact_selects_the_scan_that_reads_it
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
