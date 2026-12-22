# US1242: The sprint report states reviews, upheld rejections and traced escapes for each reviewer model family

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0698
> **Depends on:** --
> **Supersedes:** US1302
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, changelog.d/US1242.md, tools/test-noise-baseline.json, sdlc-studio/prd.md, sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py
> **Epic:** EP0341
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** The sprint report states reviews, upheld rejections and traced escapes for each reviewer model family
**So that** CR0698 is delivered by work that can be planned and checked

## Acceptance Criteria

### AC1: The report counts reviews, upheld rejections and escapes for each family

- **Given** a closed run whose delivery ledger holds verdicts by reviewers of two model families, one REJECT among them later superseded as recorded in error, and an escaped bug charged to one family's approval by the rule `retro.py seats` charges a missed bug
- **When** `sprint_report.py` builds the run's report
- **Then** its reviewer-family section has one row per family stating the reviews done, the rejections upheld (a REJECT not superseded as recorded in error) and the escapes traced to that family's approvals. Fails on: the superseded REJECT counted as upheld, the escape charged to the other family, or one total for all reviewers
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py::ReviewerFamilyReportTests::test_each_family_states_reviews_upheld_rejections_and_escapes
- **Verified:** yes (2026-12-22)

### AC2: Verdicts naming no model are a row of their own

- **Given** the same run with rows recorded before the reviewer's model was stated
- **When** the report is built
- **Then** those rows are counted under `unknown`, and the families' review counts sum to the run's delivery verdict rows. Fails on: rows with no model dropped from the table, or folded into a named family
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py::ReviewerFamilyReportTests::test_rows_with_no_model_are_counted_as_unknown
- **Verified:** yes (2026-12-22)

### AC3: The annex catalogues the section the builder emits

- **Given** the filed page and `reference-evidence-schema.md`
- **When** the page's sections and row keys are read against the annex tables
- **Then** the annex lists the section, its placement, when it is emitted and every row key it carries, and the annex's minor version is raised. Fails on: a section or row key the page carries and the annex does not, or an unchanged annex version
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py::ReviewerFamilyReportTests::test_the_annex_catalogues_the_reviewer_family_section
- **Verified:** yes (2026-12-22)

### AC4: The report counts the high-risk units reviewed by a different family, out of how many

- **Given** a closed run whose batch holds three high-risk units: one reviewed by a different family, one by the same family, one with a model recorded as unknown
- **When** the sprint report is built
- **Then** it states that 1 of 3 high-risk units was reviewed by a different model family, names the same-family unit and the unknown unit separately, counts only each unit's latest delivery verdict, and reads the family through `lib/model_family.py`; a run with no high-risk unit prints no figure. Fails on: an unknown family counted as different, a unit counted once per review round, or a `0 of 0` line read as a measured result
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py::ReviewerFamilyReportTests::test_the_report_counts_cross_family_reviews_of_high_risk_units_and_no_figure_without_any
- **Verified:** yes (2026-12-22)

### AC5: Single-model harness (D0694): its verdicts are unknown, never a guessed family

- **Given** a run on a harness with one model and no tier map (Copilot on grok-4.7) whose model id the table does not list
- **When** the report is built
- **Then** its verdicts are counted under `unknown` in the family table and as unknown in the high-risk line, with no refusal and no fallback to a vendor's family, said plainly in the section. Fails on: a guessed family, or the report refusing to build
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_reviewer_family.py::ReviewerFamilyReportTests::test_a_single_model_harness_reads_unknown_and_the_report_still_builds
- **Verified:** yes (2026-12-22)

## Notes

- Merged per D0736: US1302 (CR0732) is superseded by this story; its ACs 1 and 2 are AC4 here. Read the family through `lib/model_family.py` (US1239), never a second table.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-21 | Claude Opus 5.5 (product seat, v6.8 run 3) | Groomed for run 3 (D0736): folded US1302 (CR0732) in as AC4, added D0694 single-model AC5, 3 to 5 points |
