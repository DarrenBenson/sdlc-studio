# US1240: With review.reviewer_family set to different, a same-family verdict is refused and an unknown needs a waiver

> **Status:** Done
> **Risk-class:** high
> **Delivers:** CR0698
> **Depends on:** --
> **Supersedes:** US1301
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py, changelog.d/US1240.md, tools/test-noise-baseline.json
> **Epic:** EP0341
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** With review.reviewer_family set to different, a same-family verdict is refused and an unknown needs a waiver
**So that** CR0698 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: Both defaults change nothing

- **Given** a project that sets neither `review.reviewer_family` nor `review.cross_family`, with `templates/config-defaults.yaml` and `reference-config.md` stating the defaults `any` and `off`
- **When** `critic.py record` records a verdict whose reviewer ran on the builder's own model family, on a high-risk unit
- **Then** the row is recorded as it is today, with no family message and counted as the unit's independent review. Fails on: a default that behaves as `different`, warn or block, or a default the reference states differently from the shipped file
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_the_defaults_change_nothing_and_a_same_family_verdict_records
- **Verified:** yes (2026-12-22)

### AC2: With reviewer_family different, a same-family verdict is refused, naming both models

- **Given** `review.reviewer_family: different`, a unit whose builder's recorded model and whose reviewer's recorded model are two different ids of one family (two `claude-` models), and beside it a unit whose reviewer ran on a model of another family
- **When** `critic.py record` is run for each
- **Then** the first exits non-zero, writes no row and names the builder's model, the reviewer's model and the family they share; the second is recorded. Fails on: a refusal only when the two model ids are identical, a row written and then warned about, or the other-family verdict refused too
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_a_same_family_verdict_is_refused_naming_both
- **Verified:** yes (2026-12-22)

### AC3: An unknown family is accepted only with a recorded waiver

- **Given** `review.reviewer_family: different` and a verdict whose reviewer model, or whose builder model, is `unknown`
- **When** `critic.py record` is run without a waiver, then again with one
- **Then** the first run refuses and names the waiver that would admit it; the second records the row, and the row carries the waiver so `critic.py show` prints it. Fails on: an unknown family read as different, or a waiver that admits the row and leaves no record of itself
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unknown_family_needs_a_recorded_waiver
- **Verified:** yes (2026-12-22)

### AC4: A value that is not in a setting's vocabulary is refused

- **Given** `review.reviewer_family: diferent`, and separately `review.cross_family: strict`, in the project's configuration
- **When** `critic.py record` reads each setting
- **Then** it refuses, naming the key, the value and the values allowed (any and different; off, warn and block), and records nothing. Fails on: a misspelt value read as `any` or `off`, which turns the gate off without a word
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unrecognised_value_is_refused_not_read_as_off
- **Verified:** yes (2026-12-22)

### AC5: cross_family block and warn act on high-risk units only

- **Given** `review.cross_family: block`, then `warn`, with a same-family APPROVE on a high-risk unit, one with a model `unknown` on another high-risk unit, a same-family APPROVE on a standard unit, and a high-risk record naming neither model
- **When** each verdict is recorded
- **Then** under block both high-risk verdicts are written but `independence` reads neither as the unit's independent review, each naming the models (or the unknown side) and the setting, and the standard unit's verdict counts; under warn the same-family verdict counts, prints one warning naming both models and is marked so a report can count it, and the no-model high-risk record is refused with nothing written, naming `--author-model` and `--reviewer-model`. Fails on: a same-family or unknown-family review clearing a high-risk unit under block, block or warn reaching a standard or elevated unit, or a high-risk record with no models written under warn
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::BlockTests::test_block_and_warn_act_on_high_risk_units_only
- **Verified:** yes (2026-12-22)

### AC6: Single-model harness (D0694): cross_family warn on a model the table does not list

- **Given** a harness with one model and no tier map (Copilot on grok-4.7) whose model id is not in `lib/model_family.py`, and `review.cross_family: warn`
- **When** `critic.py record` binds a high-risk verdict from it
- **Then** the row is written and counted, the warning says the family is `unknown` and never names a vendor model as a fallback, and nothing is refused. Fails on: a guessed family, a refusal as a vendor model, or a fallback to another model
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::WarnTests::test_an_unlisted_single_model_id_warns_unknown_and_is_not_refused
- **Verified:** yes (2026-12-22)

## Notes

- Merged per D0736: US1301 (CR0732) is superseded by this story; its ACs 1 to 3 are AC1, AC4 and AC5 here, and D0694 keeps `cross_family` off by default.
- Needs US1239's model cells and `lib/model_family.py`. Where both settings are set, one table and the stricter setting holding is US1483, not here.
- `scripts/tests/test_lean_config_keys_read.py` (BG0831) holds every documented key to a reader: `critic.py` must read both keys.
- Risk class comes from the story's `Risk-class` field (`lib/risk_class.py`). This repo declares no component map, so the setting does nothing here until one is declared.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed for run 3 (D0736): folded US1301 (CR0732) in as AC1, AC4 and AC5, added D0694 single-model AC6; both-settings reconciliation left to US1483 |
