# US1359: The sprint report shows what the review spend bought: rounds per unit, rejections by kind, regressions caught per 100 units and dollars per point beside the last five signed runs

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** RFC0070
> **Created:** 2026-11-29
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, sdlc-studio/prd.md, tools/check_budgets.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_cache_read_trend.py, sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_report_cache_writes.py, .claude/skills/sdlc-studio/scripts/tests/test_report_change_failure_rate.py, changelog.d/, changelog.d/US1359.md
> **Epic:** EP0387
> **Points:** 3
> **Depends on:** US1354
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who reads the committed record and signs the runs
**I want** the sprint report to show what the run's review spend bought
**So that** a project can see whether its review rounds catch defects or only cost tokens, run over run

## Acceptance Criteria

### AC1: the report has a review-yield section

- **Given** a sealed fixture run whose units carry verdict rows over two rounds, with REJECTs naming
  a `[regression]`, a blocking `[new]` and a `[gap]`, and five earlier signed reports carrying
  dollars per point
- **When** `sprint_report.py` writes the run's report
- **Then** a review-yield section shows rounds per unit, rejections by kind (regression, blocking
  new, gap), regressions caught per 100 units, and this run's dollars per point beside each of the
  five earlier runs', each figure naming its source
- **Fails on:** HEAD's report, which has no such section
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::ReviewYieldTests::test_the_report_shows_what_the_review_spend_bought
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py close`, which writes the report

### AC2: a figure with nothing to measure says so

- **Given** a run with two earlier signed reports, and another with no verdict rows
- **When** the report is written for each
- **Then** the first shows the two runs it has and says only two were found; the second says the
  yield was not measured rather than printing zeros
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::ReviewYieldTests::test_a_figure_with_nothing_to_measure_says_so
- **Verified:** yes (2026-11-30)
- **Caller:** `sprint.py close`

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-29 | sdlc-studio | Created via `new` (deterministic) |
| 2026-11-29 | sdlc-studio | Groomed: user story and acceptance criteria authored from RFC0070 |
