# US1453: status.py start prints one digest of owed review items, the dashboard, the hint, recalled lessons, the doctrine pointer and the drift count

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0782
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/status.py, .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/SKILL.md, .claude/skills/sdlc-studio/scripts/tests/test_status.py, .claude/skills/sdlc-studio/scripts/tests/test_status_start.py, .claude/skills/sdlc-studio/help/start.md, .claude/skills/sdlc-studio/help/help.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, changelog.d/US1453.md, .claude/skills/sdlc-studio/scripts/command_audit.py, sdlc-studio/reviews/command-audit.md
> **Epic:** EP0413
> **Points:** 5
> **Depends on:** US1449
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** status.py start prints one digest of owed review items, the dashboard, the hint, recalled lessons, the doctrine pointer and the drift count
**So that** Abena Osei's End goal 2 is served: Every specification and every change names an accountable person, not 'the agent' (CR0782 delivers it)

## Acceptance Criteria

- **AC1:** Given a fixture tree with sdlc-studio/reviews/LATEST.md holding a `## What is owed` section, project and skill lessons, Ready stories and one index drift, when `status.py start` runs, then it exits 0 and prints, each under its own heading and in this order: the owed items (the bullets of LATEST.md's What is owed section, as written), the rendered dashboard (the text `status.py dashboard` prints), the hint line, the recalled lessons (the top five live lessons `lessons.py rank --dry-run --limit 5` orders), a one-line pointer to `<skill>/reference-doctrine.md`, and the drift count `reconcile.py detect` reports (1). Fails on: a section missing or out of order, or a figure that differs from its source command
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_prints_every_section_from_its_source
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the same tree, when `status.py start` runs twice, then the two outputs are byte-identical and no tracked file changed (detect is not applied, the lessons ranking is not written). Fails on: any difference between the runs, or a tracked file written
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_is_rerunnable_and_writes_no_tracked_file
  - **Verified:** yes (2026-12-16)
- **AC3:** Given a tree with no LATEST.md, no lessons, or no sdlc-studio directory, and separately a tree where reconcile detect fails, when `status.py start` runs, then each missing source is stated as absent by name (for example `no review digest at sdlc-studio/reviews/LATEST.md`), a failed detect is named as unreadable and never reported as 0 drift, and it exits 0. Fails on: a traceback, a section silently left out, or 0 drift printed for a detect that failed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartDigestTests::test_start_names_each_missing_or_failed_source
  - **Verified:** yes (2026-12-16)
- **AC4:** Given the skill, when `/sdlc-studio start` is looked up, then SKILL.md's Type Reference and help/help.md list it, help/start.md documents it with its script form `status.py start`, and `doc_coverage.check` reports no uncatalogued command and no missing help page. Fails on: a missing row or page, or a doc_coverage finding for `start`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_start.py::StartCommandSurfaceTests::test_start_is_catalogued_with_a_help_page
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to command_audit.py's spine map and the regenerated command-audit.md: a new `start` command reads unmapped until the spine names it |
