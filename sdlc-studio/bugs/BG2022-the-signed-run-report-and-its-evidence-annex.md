# BG2022: The signed run report and its evidence annex carry no count of filed bugs by origin

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG2022.md, sdlc-studio/prd.md, sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py
> **Origin:** gap (US1441)
> **Evidence:** RV0032 PERSONA-2
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:03Z

## Summary

US1441's title and AC3 say the run report counts filed bugs by origin, but `sprint_report.findings_by_origin` feeds only `operator_summary` and `render_operator_summary`, the on-demand command. RPT0061 (re-signed at 97b10571f) and RPT0061.json carry no origin count, though every bug it hands over records an Origin, so the run-over-run trend CR0787 aimed at is not in the committed record. The changelog fragment accurately says operator summary.

## Reach

- `.claude/skills/sdlc-studio/scripts/sprint_report.py` page render
- `.claude/skills/sdlc-studio/scripts/sprint_report.py` evidence annex
- `.claude/skills/sdlc-studio/scripts/sprint_report.py` `operator_summary`

## Steps to Reproduce

1. grep -i origin sdlc-studio/reports/RPT0061-sprint-report-run-01m9t50k.md: only bug titles and the verdict line.
2. grep -c by_origin sdlc-studio/reports/RPT0061.json: 0.
3. grep -n findings_by_origin .claude/skills/sdlc-studio/scripts/sprint_report.py: called only from the operator summary.

## Proposed Fix

Put the origin counts on the report page and in the annex (a new annex key, so a minor annex bump with reference-evidence-schema.md, the PRD and TRD annex rows), or reword US1441's AC3 to name the operator summary.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every report of record that counts a run's filed bugs counts them by origin as the operator summary does
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_signed_report_counts_filed_bugs_by_origin
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** A signed report page and its annex carry the filed bugs' origin counts, unrecorded included
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::test_signed_report_counts_filed_bugs_by_origin
  - **Verified:** yes (2026-12-16)

## Impact

The signed record a principal approves from and the board reads shows no origin trend.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
| 2026-12-16 | Claude | Affects widened at repair: the annex version bump reaches the PRD, TRD and the review-yield test |
