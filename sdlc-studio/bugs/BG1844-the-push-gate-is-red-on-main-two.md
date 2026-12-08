# BG1844: The push gate is red on main: two landed units added report envelope marks the evidence annex lacks, and the fresh-project loop now signs over a silent goal panel

> **Status:** Fixed
> **Severity:** High
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_fresh_project_loop.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, sdlc-studio/prd.md, sdlc-studio/trd.md, tools/check_budgets.py, changelog.d/BG1844.md
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-08T19:51:59Z

## Summary

The push-boundary full suite on devserver1 refused 88561b1ae with two red tests, both caused by units landed in RUN-01M96Y8T whose Affects did not reach the test that pins them. (1) `test_evidence_annex_report.py`::ReportAnnexTests::`test_a_filed_report_conforms_to_the_annex`: BG1830 added the envelope rule mark `unit_id_spelling` and BG1829 added `harness_wording` to `build_report`, and reference-evidence-schema.md's Report envelope keys table has no row for either, so a filed page carries keys the annex does not document. (2) `test_lean_fresh_project_loop.py`::FreshLoopTests::`test_the_lean_loop_runs_on_shipped_defaults`: since US1435 a close whose goal panel is UNANSWERED reads goal-judged NOT RUN, and the fresh-project fixture records no per-clause seat answer, so `sprint sign` now refuses with `goal-judged is not-run - not ready to sign`. The selected unit suites at each land did not include either module.

## Steps to Reproduce

1. On main at 88561b1ae run `python3 -m pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py .claude/skills/sdlc-studio/scripts/tests/test_lean_fresh_project_loop.py`.
2. The annex test fails naming `unit_id_spelling` and `harness_wording` as envelope keys the annex lacks.
3. The fresh-loop test fails because `sprint.py sign` exits 2 on goal-judged.

## Proposed Fix

Add rows for `unit_id_spelling` (rule mark, `as-the-file-spells-it`) and `harness_wording` (rule mark, `per-metering-harness`) to the Report envelope keys table in reference-evidence-schema.md, raising the annex's minor version as its Versioning section requires. In the fresh-project loop fixture, record a per-clause goal-seat answer (or a named goal-judged waiver, as the two end-to-end sign fixtures do), so the loop signs on shipped defaults without weakening the sign's readiness refusal.

## Acceptance Criteria

- [ ] **AC1** A report filed on main conforms to the evidence annex, with a catalogue row for every envelope mark `build_report` writes
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py::ReportAnnexTests::test_a_filed_report_conforms_to_the_annex
  - **Verified:** yes (2026-12-08)
- [ ] **AC2** The fresh-project lean loop closes and signs on shipped defaults with its goal-judged row answered or waived, and sign still refuses a silent panel elsewhere
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_fresh_project_loop.py::FreshLoopTests::test_the_lean_loop_runs_on_shipped_defaults
  - **Verified:** yes (2026-12-08)

## Impact

Every push of main is refused at the boundary, so no work from RUN-01M96Y8T reaches origin and CI. The annex half also means a consumer reading the published evidence schema cannot interpret two marks every new page carries.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
