# US1400: Each active build-lesson class records the paths or unit kind it applies to, filled from the Affects of the units it hit

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0767
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lessons.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_class_add.py, .claude/skills/sdlc-studio/help/lessons.md, sdlc-studio/lessons.jsonl, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/sprint_report.py, changelog.d/US1400.md
> **Epic:** EP0395
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** Each active build-lesson class records the paths or unit kind it applies to, filled from the Affects of the units it hit
**So that** CR0767 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: A class records where it struck

- **Given** a class hit by a unit's REJECT or by a retro item naming a unit
- **When** the hit is recorded
- **Then** the class's `files` gains the source files of that unit's Affects, tests and changelog fragments left out, each once. A class hit by a unit with no Affects, or by none, keeps what it had
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_class_add.py::HitFilesTests::test_a_hit_adds_the_units_files_to_the_class
- **Verified:** yes (2026-12-28)

### AC2: The classes already in the store are filled once

- **Given** a store whose active classes hold hits and no `files`
- **When** `lessons.py class-files --fill` is run twice
- **Then** each class gains the files of the units its hits name, a class whose hits name none is listed as general, and the second run changes nothing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lessons_class_add.py::HitFilesTests::test_the_store_is_filled_once_from_its_hits
- **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-27 | Claude (v6.9 run 2) | Groomed for v6.9 run 2 |
| 2026-12-27 | Claude (build) | Affects gained the generated verb table and `sprint_report.py`, which a new `lessons.py` verb must appear in |
| 2026-12-27 | Claude (build) | Repair before landing: gathered files scope a class only once two units back them, and a class can be marked general |
