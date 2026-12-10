# US1363: An APPROVE whose only findings are [gap]s moves the unit by default, listing the gaps as owed; the gap hold is an opt-in setting

> **Status:** Done
> **Parent:** CR0759
> **Delivers:** CR0759
> **Created:** 2026-11-30
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_gap_hold_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_lane_accept_gaps_owed.py, changelog.d/, changelog.d/US1363.md
> **Depends on:** US1364
> **Epic:** EP0387
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** an APPROVE whose only findings are test or wording gaps to move the unit, with the gaps recorded as owed
**So that** I do not pay a builder round trip for every such APPROVE unless I choose to

## Acceptance Criteria

### AC1: by default a gap-only APPROVE moves the unit

- **Given** a project whose config sets no `review.gap_hold`
- **When** `sprint.py lane accept --unit <id> --verdict <file>` records an APPROVE whose only findings are `[gap]`s and the unit's criteria pass
- **Then** the unit moves to Done (a bug to Fixed), no `Gap hold` field is written, and the output lists each gap as owed
- **Fails on:** HEAD, which writes `Gap hold: open since <sha>` and moves nothing
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gap_hold_opt_in.py::GapHoldOptInTests::test_by_default_a_gap_only_approve_moves_the_unit
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane accept`, and `sprint.py drive step`, which calls it

### AC2: the hold is an opt-in setting

- **Given** a project whose config sets `review.gap_hold: on`
- **When** the same APPROVE is accepted
- **Then** the unit is held as at HEAD, and `sprint.py lane accept --unit <id>` closes the hold once a commit naming the unit lands
- **Fails on:** a change that drops the hold altogether rather than making it a setting
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gap_hold_opt_in.py::GapHoldOptInTests::test_with_gap_hold_on_the_unit_is_held
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane accept`

### AC3: the close and the sign pass a unit moved under the default

- **Given** a run holding a unit moved on a gap-only APPROVE under the default
- **When** `sprint.py close` checks review coverage and `sprint.py sign` runs
- **Then** neither stops at that unit or names it as owing gaps
- **Fails on:** a default that moves the unit while the close or the sign still treats its gaps as unclosed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gap_hold_opt_in.py::GapHoldOptInTests::test_close_and_sign_pass_a_unit_moved_by_default
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py close` and `sprint.py sign`

### AC4: the setting is documented with its default

- **Given** `templates/config-defaults.yaml`, `reference-config.md`, `help/sprint.md` and `reference-sprint.md`
- **When** a reader looks up how a gap-only APPROVE is treated
- **Then** the defaults carry `gap_hold: off` under `review`, `reference-config.md` names the setting, its default and what `on` does, and both sprint pages describe the default as moving the unit with its gaps owed and the hold as opt-in
- **Fails on:** HEAD's help, which describes the hold as unconditional
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gap_hold_opt_in.py::GapHoldOptInTests::test_the_setting_is_documented_with_its_default
- **Verified:** yes (2026-12-01)
- **Caller:** an operator reading the help before upgrading

## Summary

US1355 holds a unit whose APPROVE carries only [gap] findings until a commit naming it lands, with no setting, so on upgrade every project pays a builder round trip per such APPROVE. Under D0670 the default returns to v6.4's: the unit moves on its passing criteria and the gaps are listed as owed; `review.gap_hold: on` restores US1355's hold for a project that wants it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-30 | sdlc-studio | Created via `new` (deterministic) |
