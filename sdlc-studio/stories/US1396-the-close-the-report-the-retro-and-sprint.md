# US1396: The close and the report lead with price-table dollars per model and component, label the weighted figure as a comparison unit, and put a one-line cost under the verdict

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, changelog.d/US1396.md, .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, tools/tests/test_lean_specs_v65.py, tools/tests/test_lean_specs_v64.py, sdlc-studio/prd.md, sdlc-studio/trd.md
> **Epic:** EP0394
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** every place that states a run's cost to lead with US dollars priced from the price table, with the fixed-weight token figure labelled as a comparison unit
**So that** the cost I sign is what the run cost, not a figure about 45% high on cache-read-heavy models

## Acceptance Criteria

- **AC1:** Given a closed run whose meter carries a per-model split priced by the table, and an earlier signed run, when `sprint_report.py` writes its page, then a one-line Cost line sits directly under the Verdict stating the run's dollars and dollars per point beside the previous signed run's dollars and dollars per point, and in the Estimates table the Dollar cost row comes before the Priced cost row, whose measure and basis call it a fixed-weight comparison unit and no longer the run's headline cost. Fails on: no Cost line under the verdict, the weighted row above the dollars, or the weighted figure called cost or headline anywhere on the page
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_report_puts_a_dollar_cost_line_under_the_verdict_and_labels_the_weighted_row
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the page's new cost line and relabelled rows, when the evidence annex and the page's stamp are read, then the annex lists the new figure and rule mark with its minor version raised by one from what it held when the unit started, `EVIDENCE_SCHEMA_VERSION` equals it, and a page signed before the change still re-derives its signed fingerprint. Fails on: a new key the annex lacks, an unchanged version, or a signed page failing to re-derive
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_annex_records_the_dollar_headline_and_old_pages_still_verify
  - **Verified:** yes (2026-12-16)

## Summary

From CR0768 AC1, carrying US1323's one-line cost under the verdict (D0694). Today (probed 2026-12-16 on RPT0064 and `sprint.py cost --anatomy`) the page's Estimates table opens its cost rows with Priced cost, basis "the run's headline cost", and puts Dollar cost two rows below; the retro opens `**Priced cost: N priced input-equivalent tokens**`; the anatomy head says "priced in input-equivalent tokens (TOKEN_WEIGHTS)" and lists dollars last; nothing sits under the verdict. The close's own cost line is `close: cost per point:`, which US1397 moves to dollars. US1323's Estimates column reorder (Actual before Forecast) is not carried: the Cost line under the verdict states the actual first, which answers the same misreading.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: four criteria from CR0768 AC1 and US1323; Affects widened to the report templates, cost_anatomy.py, the annex and the docs; Points 5 to 8 for four surfaces and an annex version step |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Split at the 8-point ceiling US0854 AC1 refuses: former AC2 (retro) and AC3 (cost --anatomy) move to US1462 with retro.py, sprint.py, cost_anatomy.py and reference-retro.md; former AC4 is now AC2; Points 8 to 5 |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to the five tests that pin the old row order, basis wording and annex 1.7, and to the PRD and TRD rows that state the annex version (LC-063) |
