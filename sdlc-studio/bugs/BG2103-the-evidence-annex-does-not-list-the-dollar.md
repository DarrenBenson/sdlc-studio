# BG2103: The evidence annex does not list the `dollar_basis` envelope mark BG2094 added, so the push gate is red

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-evidence-schema.md, changelog.d/BG2103.md
> **Origin:** regression (BG2094)
> **Distinct-from:** BG1844, BG1900
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-20T23:09:21Z

## Summary

BG2094 (9ed0a4c0b) made `build_report` stamp a `dollar_basis` rule mark (every-dollar-figure-names-its-basis) on the report envelope. The Report envelope keys table in reference-evidence-schema.md has no row for it, so `test_evidence_annex_report`'s AC1 fails and the push-boundary suite is red. A consumer reading the published schema cannot interpret the key.

## Reach

- .claude/skills/sdlc-studio/reference-evidence-schema.md
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`

## Steps to Reproduce

1. Run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py -k annex`.
2. AC1 fails: 'dollar_basis' : envelope keys the annex lacks.

## Proposed Fix

Add a `dollar_basis` row (rule mark, `every-dollar-figure-names-its-basis`) to the Report envelope keys table, bump the annex minor version if the Versioning rule requires it for a new mark, and add the changelog fragment.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every top-level key `build_report` can put on a filed report has a row in the annex's Report envelope keys table.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** AC2: `test_evidence_annex_report` passes with a full fixture that carries `dollar_basis`, and fails again if the `dollar_basis` row is removed from the annex.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
