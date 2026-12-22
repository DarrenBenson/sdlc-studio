# US1392: sprint plan names each unit of external provenance and refuses it until the operator confirms it

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0763
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py, tools/test-noise-baseline.json, changelog.d/US1392.md
> **Epic:** EP0391
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** sprint plan names each unit of external provenance and refuses it until the operator confirms it
**So that** CR0763 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The plan names and refuses each unit of external provenance

- **Given** a batch of one unstamped story, one story stamped `Provenance: external`, and one whose `Delivers` names a CR so stamped
- **When** `sprint.py plan --worklist <file> --write` runs
- **Then** it exits non-zero, names both external units with their source and the `--confirm-external <id>` flag that admits each, does not name the third, and opens no run. Fails on: one of the two named alone, or a run opened
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_the_plan_names_and_refuses_each_external_unit
- **Verified:** yes (2026-12-22)

### AC2: Confirming admits only the units named, and the run records it

- **Given** the same batch
- **When** the plan runs with `--confirm-external` naming one unit, then with both
- **Then** the first still refuses, naming the other; the second opens the run, and its run state lists the confirmed ids. Fails on: one confirmation admitting every external unit, or a confirmation that leaves no record
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_a_confirmation_admits_only_its_unit_and_is_recorded
- **Verified:** yes (2026-12-22)

### AC3: A preview says it, and a batch with no external unit is unchanged

- **Given** the same batch previewed without `--write`, and a batch of unstamped stories
- **When** each is planned
- **Then** the preview prints the external units and the refusal `--write` would give and exits as a preview does, and the unstamped batch prints no line about provenance. Fails on: a silent preview, or noise on every plan
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_the_preview_says_it_and_an_ordinary_batch_is_silent
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (product seat, v6.8 run 4) | Groomed for run 4 (D0736): authored criteria with Verify lines, widened Affects |
