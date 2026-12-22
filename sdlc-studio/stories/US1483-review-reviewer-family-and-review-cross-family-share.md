# US1483: `review.reviewer_family` and `review.cross_family` share one family table and the stricter setting holds when both are set

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0698
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/model_family.py, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_merge.py, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/templates/config-defaults.yaml, changelog.d/US1483.md
> **Epic:** EP0341
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** review.reviewer_family and review.cross_family share one family table and the stricter setting holds when both are set
**So that** CR0698 serves Abena Osei's End goal named while grooming (none could be picked from a persona card)

## Acceptance Criteria

### AC1: Both settings read one family table

- **Given** `review.reviewer_family: different` and `review.cross_family: block`
- **When** a verdict is checked under each
- **Then** both resolve families through `lib/model_family.py` and nothing else, so one id never reads as two families. Fails on: a second table in `critic.py`
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_merge.py::MergeTests::test_both_settings_use_the_one_family_table
- **Verified:** yes (2026-12-22)

### AC2: When both are set the stricter holds, and the refusal names both settings

- **Given** a same-family verdict on a high-risk unit with `reviewer_family: different` and `cross_family: warn`
- **When** `critic.py record` runs
- **Then** it is refused once, naming both settings and the models, not refused and then warned. Fails on: the looser setting winning
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_merge.py::MergeTests::test_the_stricter_setting_holds_and_names_both
- **Verified:** yes (2026-12-22)

### AC3: Single-model harness (D0694): an unknown family on a single-model harness

- **Given** a harness with one model and no tier map (Copilot on grok-4.7) whose model id the table does not list
- **When** a verdict is recorded under `different`
- **Then** it reads unknown, needs the recorded waiver, and is never guessed into a family or refused as a vendor model, said plainly in the message. Fails on: a guessed family
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_merge.py::MergeTests::test_an_unlisted_single_model_id_reads_unknown_and_takes_a_waiver
- **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed: authored criteria with Verify lines |
