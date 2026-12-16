# BG2024: sprint batch add records no reason, so the signed report reads added - no reason recorded

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py, changelog.d/BG2024.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_goal.py
> **Origin:** pre-existing (before v6.6.2)
> **Evidence:** RV0032 PERSONA-4 (re-checked at 97b10571f: two rows became five after BG2012 to BG2014 were added)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:11Z

## Summary

sprint batch add takes an optional --reason (drop and swap require one). RPT0061, re-signed at 97b10571f, reads added - no reason recorded for five of its six added units (BG2003, BG2010, BG2012, BG2013, BG2014), though each has a stated cause in the record; only BG2002's row carries one. `sprint_report.py` line 4916 falls back to the text.

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py batch add
- .claude/skills/sdlc-studio/scripts/sprint.py batch add-epic
- `.claude/skills/sdlc-studio/scripts/sprint_report.py` delivered-to-plan rows

## Steps to Reproduce

1. grep -n "no reason recorded" sdlc-studio/reports/RPT0061-sprint-report-run-01m9t50k.md: five rows.
2. sprint.py batch --help: --reason is described as for drop and swap only.

## Proposed Fix

Require --reason on batch add as on drop and swap (or derive it from the added unit's Origin source), and pin it with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every unit added to an open run's batch is recorded with the reason it was added
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::test_batch_add_without_reason_is_refused
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** sprint batch add without --reason is refused and nothing is added
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_batch_add_affects_wording.py::test_batch_add_without_reason_is_refused
  - **Verified:** yes (2026-12-16)

## Impact

The signed report, meant as the evidence of the run, cannot say why most mid-run units were added.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
| 2026-12-16 | orchestrator | Affects widened at the builder's request: sprint.md, reference-sprint.md, critic.py, test_lean_goal.py |
