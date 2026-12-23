# BG2157: The unknown reviewer model warning names a remedy that cannot correct the row

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py, .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py, changelog.d/BG2157.md
> **Origin:** gap (BG2144)
> **Evidence:** review of BG2144 at ac5014f9f
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:34:41Z

## Summary

The warning prints after the verdict row is written and says to name the model with `critic.py record --reviewer-model <id>`. Following it does not correct that row: a bound verdict file is recorded once, so the second record exits 2, and re-recording a typed REJECT is written as a second round and escalates.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/verdict_provenance.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Record a bound verdict file whose model cannot be read; the warning prints.
2. Record the same file again with `--reviewer-model`: exit 2, `a verdict file is recorded once`.
3. Do the same with a typed REJECT: it is written as round 2.

## Proposed Fix

Say that the flag belongs on the next record, or give a route that corrects the row without a new round.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A warning never names a remedy that is refused or that spends a review round
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_the_warning_names_no_step_the_ledger_refuses
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: The warning prints after the verdict row is written and says to name the model with `critic.py record --reviewer-model <id>`.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_the_warning_names_no_step_the_ledger_refuses
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Say that the flag belongs on the next record, or give a route that corrects the row without a new round.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_verdict_reviewer_model.py::UnknownModelWarningTests::test_the_warning_names_no_step_the_ledger_refuses
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 cut run) | Groomed: each criterion given its test |
