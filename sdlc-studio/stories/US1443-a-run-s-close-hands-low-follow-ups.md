# US1443: A run's close hands Low follow-ups to the backlog and plans only Medium and higher next

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0787
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/US1443.md, .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html
> **Epic:** EP0409
> **Points:** 2
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** A run's close hands Low follow-ups to the backlog and plans only Medium and higher next
**So that** CR0787 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The signed report hands over Medium and higher to the next run and Low to the backlog

- **Given** a closed run whose open findings raised in the run include Low and Medium bugs
- **When** `sprint_report.py` builds the report's Known issues handed over section
- **Then** the section separates the items for the next run (Medium and higher) from the Low ones left in the backlog for the next planned sweep, each listed under its own heading with its severity
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::HandoverSplitTests::test_the_report_separates_next_run_items_from_low_backlog_items
- **Verified:** yes (2026-12-14)

### AC2: Invariant: Planning from a signed report never pulls a Low follow-up in by default

- **Given** that report signed, handing over Low and Medium items
- **When** `sprint.py plan --worklist RPT<n>` runs, and again with `--include-low`
- **Then** the default plans only the Medium and higher items and prints the Low ones it left with the line that they wait for the next planned sweep; `--include-low` plans all of them; a report handing over only Low items is planned as nothing still open by default and says why. Fails on: a Low item in the default batch
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_the_default_plan_leaves_low_items_and_include_low_takes_them
- **Verified:** yes (2026-12-14)

### AC3: The release bar is unchanged

- **Given** open Low bugs left by the stop rule
- **When** `tools/known_issues.py bar` runs
- **Then** its verdict is unchanged by this story: no open Critical, High or Medium at a tag, Low allowed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_stop_rule.py::WorklistStopRuleTests::test_the_release_bar_still_admits_low_and_refuses_medium
- **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Created via `new` (deterministic) |
