# US1464: The run report states the bugs its reviews filed per unit judged and the gaps left recorded

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0792
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, changelog.d/US1464.md, sdlc-studio/prd.md, sdlc-studio/trd.md
> **Epic:** EP0415
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** head of engineering in an audited organisation
**I want** The run report states the bugs its reviews filed per unit judged and the gaps left recorded
**So that** Abena Osei's End goal 1 is served: Every release passes the change board on the evidence the run produced, with no separate write-up (CR0792 delivers it)

## Acceptance Criteria

### AC1: The Review yield section states the bugs the run filed per unit judged

- **Given** a closed run whose delivery review judged 4 units, and whose window holds 2 bugs filed in the run (one still open, one Fixed) and 1 change request
- **When** `sprint_report.py` builds the report
- **Then** the `review_yield` section carries `yield_bugs_filed` 2 and `yield_bugs_per_unit` `0.50` (bugs over judged units, two places), the change request not counted, and both the markdown and the HTML page print them on one line beside the other yield figures; with no judged unit both read NOT MEASURED, never 0. Fails on: a filed bug that was fixed in the run dropping out of the count
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_the_yield_states_bugs_filed_per_judged_unit
- **Verified:** yes (2026-12-17)

### AC2: The Review yield section states the gaps left recorded rather than filed

- **Given** the same run, whose verdict rows record three `[gap]` findings (two on one APPROVE, one on a REJECT beside a `[new]`)
- **When** the report is built
- **Then** `yield_gaps_recorded` is 3, printed on the same line as the bugs filed, so a reader sees the gaps the reviews raised against the bugs the run filed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_the_yield_states_the_gaps_recorded
- **Verified:** yes (2026-12-17)

### AC3: Invariant: a signed page filed before the figures re-derives as signed

- **Given** a report signed under annex 1.10, with no `yield_bugs_filed`, `yield_bugs_per_unit` or `yield_gaps_recorded`
- **When** it is re-derived
- **Then** it re-derives without the three figures and verifies; `reference-evidence-schema.md` documents the three under `review_yield` at annex 1.11, and `EVIDENCE_SCHEMA_VERSION` is `1.11`. Fails on: a page signed before the change reading INVALIDATED
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py::BugsFiledPerUnitTests::test_a_page_signed_before_the_figures_re_derives_as_signed
- **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-17 | Claude (orchestrator) | Groomed: acceptance criteria and Verify lines (CR0792) |
