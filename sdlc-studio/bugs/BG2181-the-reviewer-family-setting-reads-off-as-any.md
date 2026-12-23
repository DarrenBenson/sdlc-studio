# BG2181: The reviewer family setting reads off as any, though the page says such a value is refused

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py, changelog.d/BG2181.md
> **Origin:** gap (US1240)
> **Evidence:** US1240's last APPROVE (86942e3ffba7), recorded and not filed at the time
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:32Z

## Summary

`review.reviewer_family` takes `any` or `different`, and `reference-config.md` says a value outside that is refused. YAML reads an unquoted `off` as False, and `_family_setting` takes False as the default for both family settings, so `reviewer_family: off` is read as `any` without a word. Only `cross_family` has an `off`.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Set `review.reviewer_family: off` in `.config.yaml`.
2. Record a verdict whose reviewer and author models share a family: exit 0, and nothing says the value is not one the setting takes.

## Proposed Fix

Take False as `off` and let each setting judge that word: `cross_family` takes it and `reviewer_family` refuses it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A family setting holding a word outside its own list is refused, however YAML reads the word
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unrecognised_value_is_refused_not_read_as_off
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `review.reviewer_family` takes `any` or `different`, and `reference-config.md` says a value outside that is refused.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_a_bare_off_turns_the_cross_family_check_off
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Take False as `off` and let each setting judge that word: `cross_family` takes it and `reviewer_family` refuses it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_reviewer_family_setting.py::ReviewerFamilyTests::test_an_unrecognised_value_is_refused_not_read_as_off
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
