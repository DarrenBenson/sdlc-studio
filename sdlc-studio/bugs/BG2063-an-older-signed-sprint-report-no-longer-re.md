# BG2063: An older signed sprint report no longer re-renders to its twin after the Cost by role lede rewording

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, changelog.d/BG2063.md
> **Origin:** regression (c6a66fccb, US1396's repair)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T18:11:54Z

## Summary

c6a66fccb (US1396's repair) changed the Cost by role lede in both report templates unconditionally, from "share of the role's priced cost" to "share of the role's weighted comparison figure". A page signed before the change carries no `dollar_cost_lead` rule mark, yet `render_markdown` now prints the new lede for it, so its re-render no longer equals the twin it was signed over. Four tests that pin an older page rendering unchanged fail on main: `test_solution_review_report`, `test_report_cache_writes`, `test_report_cache_read_trend` and `test_report_change_failure_rate`.

## Reach

- .claude/skills/sdlc-studio/templates/core/sprint-report.md

## Steps to Reproduce

python -m pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py -k older

## Proposed Fix

Print the new lede only on a page carrying the `dollar_cost_lead` rule mark, the old wording otherwise, in both templates, and pin both branches.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A page signed before the rewording re-renders byte-identical to its twin. Given each older-page fixture the four report tests sign (solution review, cache writes, cache-read trend, change failure rate), when `render_markdown` re-renders it under today's templates, then it equals the twin it was signed over. Fails on: the re-render carrying the new lede for a page with no `dollar_cost_lead` rule mark
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py::CacheWritesReportTests::test_no_split_reads_not_measured_and_an_older_page_renders
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The lede follows the rule mark, both branches pinned. Given a page carrying the `dollar_cost_lead` mark and one without it, when both are rendered to Markdown and HTML, then the marked page says "weighted comparison figure" and never "priced cost", and the unmarked page keeps "the role's priced cost". Fails on: either branch printing the other's wording
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_the_cost_by_role_lede_follows_the_rule_mark
  - **Verified:** yes (2026-12-16)
- [ ] **AC3** The other three older-page tests pass again. Fails on: any of them red
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_solution_review_report.py .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
