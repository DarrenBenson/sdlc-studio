# BG2134: A decorated external stamp such as external (github #12) reads as not external

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2134.md
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** qa reviews of US1392 and US1391, 2026-12-22
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:59:38Z

## Summary

Only the exact value `external` counts. A unit or request stamped by hand as `Provenance: external (github #12)`, or with the word in backticks, is read as the project's own: its shell Verify lines are allowed, its briefs are not fenced and `sprint plan` does not name it. The skill's own commands write the exact value, so only a hand-edited stamp is affected.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

1. Stamp a story `> **Provenance:** external (github #12)`.
2. Run `sprint plan` or `critic.py brief` on it: it is treated as unstamped.

## Proposed Fix

Read the stamp in one place, by its first word with any backticks removed, and refuse a value the vocabulary does not hold.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A Provenance value whose first word is external, in any case and with or without backticks or emphasis, is treated as external by every reader (shell verifiers, both briefs, `sprint plan`), whatever follows the word
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::DecoratedStampTests::test_a_decorated_external_stamp_is_external_to_every_reader
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** A value that is not external (absent, `internal`, `externalised docs`) reads as it did before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py::ProvenanceStampTests::test_a_value_that_does_not_say_external_reads_as_before
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed for run 5: each criterion names its test |
