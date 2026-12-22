# BG2130: US1240 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py, changelog.d/BG2130.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py
> **Origin:** regression (US1240)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:22:26Z

## Summary

US1240 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the repair lets two same-family reviews clear a high-risk unit under `review.cross_family: block`: `lane accept` now records `--author-model` from `builder_of` (lib/lanes.py:2293), which falls back to the latest lane run when no run staged anything (lib/lanes.py:2740). Executed on the `BlockAcceptTests` fixture with one codex record on gpt-5.4 holding `staged: []`, the state left when a headless lane builds nothing and the unit is then built in a Claude session: both seats' claude-opus-5-5 APPROVEs were recorded `author-model:gpt-5.4`, unmarked, and `lane accept` moved the unit to Done. Without that flag the author reads unknown and both are blocked. Repair: a run whose record says `staged: []` names no builder, and a record with no `staged` key can still be read as now, with a test through `lane accept`; [regression] a misspelt family setting makes `lane accept` raise an uncaught ValueError out of `sprint.main`, where `critic.py record`'s refusal used to be reported as exit 2: `critic._family_settings` is called outside the `LandError` handling (lib/lanes.py:2290). Not blocking: nothing is recorded and the message names the key

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- .claude/skills/sdlc-studio/reference-config.md
- `.claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_lean_config_keys_read.py`
- changelog.d/US1240.md
- tools/test-noise-baseline.json

## Steps to Reproduce

1. Read the round 2 REJECT of US1240 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1240 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1240 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] the repair lets two same-family reviews clear a high-risk unit under `review.cross_family: block`: `lane accept` now records `--author-model` from `builder_of` (lib/lanes.py:2293), which falls back to the latest lane run when no run staged anything (lib/lanes.py:2740). Executed on the `BlockAcceptTests` fixture with one codex record on gpt-5.4 holding `staged: []`, the state left when a headless lane builds nothing and the unit is then built in a Claude session: both seats' claude-opus-5-5 APPROVEs were recorded `author-model:gpt-5.4`, unmarked, and `lane accept` moved the unit to Done. Without that flag the author reads unknown and both are blocked. Repair: a run whose record says `staged: []` names no builder, and a record with no `staged` key can still be read as now, with a test through `lane accept`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::BlockAcceptTests::test_a_run_that_staged_nothing_names_no_builder_to_the_record
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [regression] a misspelt family setting makes `lane accept` raise an uncaught ValueError out of `sprint.main`, where `critic.py record`'s refusal used to be reported as exit 2: `critic._family_settings` is called outside the `LandError` handling (lib/lanes.py:2290). Not blocking: nothing is recorded and the message names the key
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::BlockAcceptTests::test_a_misspelt_family_setting_is_a_refusal_naming_the_key
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** US1240 AC1 still passes: Both defaults change nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_the_defaults_change_nothing_and_a_same_family_verdict_records
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1240 AC2 still passes: With `reviewer_family` different, a same-family verdict is refused, naming both models
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_a_same_family_verdict_is_refused_naming_both
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1240 AC3 still passes: An unknown family is accepted only with a recorded waiver
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unknown_family_needs_a_recorded_waiver
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1240 AC4 still passes: A value that is not in a setting's vocabulary is refused
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unrecognised_value_is_refused_not_read_as_off
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** US1240 AC5 still passes: `cross_family` block and warn act on high-risk units only
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::BlockTests::test_block_and_warn_act_on_high_risk_units_only
  - **Verified:** yes (2026-12-22)
- [ ] **AC9** US1240 AC6 still passes: Single-model harness (D0694): `cross_family` warn on a model the table does not list
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_cross_family_gate.py::WarnTests::test_an_unlisted_single_model_id_warns_unknown_and_is_not_refused
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
