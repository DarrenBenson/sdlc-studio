# BG2134: A decorated external stamp such as external (github #12) reads as not external

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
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

- [ ] **AC1 (invariant)** A Provenance value that says external is treated as external by every reader, whatever follows the word
- [ ] **AC2** The behaviour described is corrected: Only the exact value `external` counts.
- [ ] **AC3** The proposed fix lands, pinned by a test: Read the stamp in one place, by its first word with any backticks removed, and refuse a value the vocabulary does not hold.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
