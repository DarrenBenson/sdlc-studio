# BG2012: The run report's Low handover section breaks the evidence annex and two report tests

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, changelog.d/BG2012.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, sdlc-studio/prd.md, sdlc-studio/trd.md, docs/evidence.md, sdlc-studio/reports/RPT0061.json, sdlc-studio/reports/RPT0061-sprint-report-run-01m9t50k.md, sdlc-studio/reports/_index.md
> **Origin:** regression (US1443)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T06:04:35Z

## Summary

The stop rule's page mark `handover_split` is an envelope key the evidence annex does not list, so `test_evidence_annex_report` fails, and the Known issues rows now place Low items after the carried and gap rows, so two `test_lean_report` tests that pin the old order fail. The commit gate's selection did not run them\; the push gate did.

## Reach

- `sprint_report.py` known-issues rows and envelope keys
- the evidence annex's envelope key table
- `test_lean_report` OnePageTests and KnownIssuesPriorityTests

## Steps to Reproduce

python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py

## Proposed Fix

List `handover_split` in the annex's envelope keys and update the two report tests to the stop rule's order, Low last

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every key the filed report's envelope carries is listed in the evidence annex, and every report test pins the stop rule's order for Low items
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The behaviour described is corrected: The stop rule's page mark `handover_split` is an envelope key the evidence annex does not list, so `test_evidence_annex_report` fails, and the Known issues...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: python3 -m pytest -q `.claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py` `.claude/skills/sdlc-studio/scripts/tests/test_lean_report.py`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py
  - **Verified:** yes (2026-12-15)
- [ ] **AC4** The proposed fix lands, pinned by a test: List `handover_split` in the annex's envelope keys and update the two report tests to the stop rule's order, Low last
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_report.py::KnownIssuesPriorityTests
  - **Verified:** yes (2026-12-15)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
