# BG2202: A unit written by hand under an outside request runs its shell checks

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** engineering's third review of BG2142, sdlc-studio/reviews/verdicts/BG2142/9cd7b57228ef-47f14c5d.txt; `verify_ac.py`:3399
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T08:20:02Z

## Summary

`verify_ac.py run` refuses the `shell` criteria of a unit stamped `Provenance: external`, and reads the unit's own stamp only. A unit written by hand that delivers a stamped request, and has no stamp itself, is fenced as outside text in a brief, yet its `shell` lines run. Refining a request hands its stamp down, so this takes a unit written by hand. The answer was the same before BG2142.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Stamp CR0001 `Provenance: external`.
2. Write US0003 by hand with `Delivers: CR0001`, no stamp and a `shell` Verify line.
3. Run `verify_ac.py run --id US0003 --dry-run`: the shell line runs.

## Proposed Fix

Let `shell_allowed_for` ask the same question the brief's fence asks: is the unit, or a request it delivers, stamped external.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A shell criterion of a unit that delivers a stamped request does not run without `--allow-external`
- [ ] **AC2** The behaviour described is corrected: `verify_ac.py run` refuses the `shell` criteria of a unit stamped `Provenance: external`, and reads the unit's own stamp only.
- [ ] **AC3** The proposed fix lands, pinned by a test: Let `shell_allowed_for` ask the same question the brief's fence asks: is the unit, or a request it delivers, stamped external.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
