# BG2023: The signed report shows a unit passed on an all-pre-existing REJECT as delivered with no note

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG2023.md
> **Origin:** gap (US1442)
> **Evidence:** RV0032 PERSONA-3 (code read, not run)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:07Z

## Summary

Since US1442 and BG2010 a unit may move to Fixed when its seat's last verdict is a REJECT whose findings are all [pre-existing]. `sprint_report.py` has no reference to `only_pre_existing` or `seat_passed`, so the signed report the principal approves from shows such a unit as delivered with a round count but no note that it passed on a REJECT. Found by reading the code; no fixture was run.

## Reach

- `.claude/skills/sdlc-studio/scripts/sprint_report.py` review section
- .claude/skills/sdlc-studio/scripts/critic.py `only_pre_existing`

## Steps to Reproduce

1. grep -n -i -E "pre-existing|only_pre_existing|seat_passed" .claude/skills/sdlc-studio/scripts/sprint_report.py: only the origin docstring.
2. Build a run fixture whose unit is accepted on an all-pre-existing REJECT and render its report: no note.

## Proposed Fix

Name units passed on an all-pre-existing REJECT in the report's review section, reading `critic.only_pre_existing`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every unit a run moved on a REJECT verdict is named as such in the signed report
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_report_names_a_unit_passed_on_a_pre_existing_reject
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** A report for a run with a unit accepted on an all-pre-existing REJECT names that unit and the REJECT
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_report_names_a_unit_passed_on_a_pre_existing_reject
  - **Verified:** yes (2026-12-16)

## Impact

A signer cannot tell from the report that a unit was accepted on a REJECT.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
