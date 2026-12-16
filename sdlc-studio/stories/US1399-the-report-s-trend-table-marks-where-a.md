# US1399: The report's trend table marks where a run's cost figure changed basis

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, changelog.d/US1399.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, tools/tests/test_lean_specs_v64.py, tools/tests/test_lean_specs_v65.py, sdlc-studio/prd.md, sdlc-studio/trd.md
> **Epic:** EP0394
> **Depends on:** US1396
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** the report's run-over-run cost table to mark where a run's figure was formed on a different basis from the run before it
**So that** I do not read a change of measurement as a change of cost

## Acceptance Criteria

- **AC1:** Given earlier signed pages in the Review yield's dollars per point table, some filed under the fixed-weight cost headline and some under the dollar headline US1396 stamps, or under different cost rule marks (`usd_cost`, `lane_run_dollars`, `mixed_harness_dollars`), when the report is written, then each row whose cost rule marks differ from the row above it carries a basis-change mark naming the marks that changed, and a row on the same basis carries none. Fails on: no mark where the basis changed, or a mark on a row whose basis did not
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_row_on_a_new_cost_basis_is_marked_and_names_the_change
  - **Verified:** yes (2026-12-16)
- **AC2:** Given an earlier page filed before any cost rule mark existed, when the table is written, then its row is marked as on an unrecorded basis rather than assumed to match, and its figure is shown as filed, never re-priced. Fails on: an unstamped page read as the current basis, or its figure re-priced
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_a_page_with_no_cost_rule_mark_is_marked_unrecorded
  - **Verified:** yes (2026-12-16)
- **AC3:** Given the new mark cell, when the evidence annex is read against a written page, then the annex lists the row key with what it means, its minor version is raised by one from what it held when the unit started, and `EVIDENCE_SCHEMA_VERSION` equals it. Fails on: a page row key the annex lacks, or an unchanged version
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py::TrendBasisTests::test_annex_lists_the_basis_mark_under_a_raised_version
  - **Verified:** yes (2026-12-16)

## Summary

From CR0768, so the switch to dollars (US1396, US1397) does not read as a cost change in the trend. The report's run-over-run cost table is the Review yield's dollars per point table (`dollars_per_point_baseline`, five earlier signed runs plus this one, each "shown as its page filed it ... never re-priced"); today it shows each run's qualifiers (price table date, lower bound) but nothing when the page's cost rule marks (`token_headline`, `usd_cost` and the rest of the envelope) differ. Depends on US1396 for the dollar headline mark. Triage: `reconcile detect` flags US1399 as possibly delivered by US1323; it is not (US1323 is Superseded with no criteria and no commit, `git log -S US1323` shows only planning docs, and no code marks a basis change in a trend table).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: three criteria; triaged against US1323 (not delivered); Affects widened to the report templates and the annex; Points 2 to 3 for the annex step |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to the annex version pins (three test modules, the two lean-spec tests, the PRD and TRD rows) that the 1.9 to 1.10 raise moves (LC-063) |
