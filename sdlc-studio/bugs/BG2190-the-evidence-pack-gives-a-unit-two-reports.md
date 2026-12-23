# BG2190: The evidence pack gives a unit two reports delivered the same heading twice

> **Status:** Fixed
> **Small-change:** c0e1a1906c2027cb7ea345341b12b8654e977ff3
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, CHANGELOG.md, docs/release-notes-v6.8.0.md
> **Origin:** pre-existing (v6.7.0)
> **Evidence:** writing the v6.8.0 evidence pack after RPT0074 was signed
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T07:49:17Z

## Summary

`release_cut.py evidence-pack` writes one entry per unit per report. A unit that two of the named reports delivered gets the same `### <id>: <title>` heading twice under one section, so markdownlint refuses the page (MD024) and the commit gate stops the release evidence. v6.8.0's pack does this with US1467, which RPT0070 and RPT0072 both delivered.

## Reach

- `.claude/skills/sdlc-studio/scripts/evidence_pack.py`

## Steps to Reproduce

1. Run `release_cut.py evidence-pack --version 6.8.0 --reports RPT0069,RPT0070,RPT0071,RPT0072,RPT0073,RPT0074`.
2. Run markdownlint on `sdlc-studio/reports/evidence-pack-6.8.0.md`: MD024 on the second US1467 heading.

## Proposed Fix

Name the report in the heading of a unit that more than one of the named reports delivered.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No two entries of one pack section share a heading
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::RepeatedUnitHeadingTests::test_a_unit_two_reports_delivered_names_its_report_in_each_heading
  - **Verified:** yes (2026-12-23)
- [ ] **AC2** The behaviour described is corrected: `release_cut.py evidence-pack` writes one entry per unit per report.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::RepeatedUnitHeadingTests::test_a_unit_two_reports_delivered_names_its_report_in_each_heading
  - **Verified:** yes (2026-12-23)
- [ ] **AC3** The proposed fix lands, pinned by a test: Name the report in the heading of a unit that more than one of the named reports delivered.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::RepeatedUnitHeadingTests::test_a_unit_one_report_delivered_keeps_its_plain_heading
  - **Verified:** yes (2026-12-23)
- [ ] **AC4** A pack stamped before annex version 1.15 is rebuilt with the headings it had, so it still passes the tag check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_build.py::RepeatedUnitHeadingTests::test_a_pack_stamped_before_1_15_is_rebuilt_with_the_headings_it_had
  - **Verified:** yes (2026-12-23)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
