# US1396: The close, the report, the retro and sprint cost lead with price-table dollars per model and component, label the weighted figure as a comparison unit, and put a one-line cost under the verdict

> **Status:** Ready
> **Risk-class:** elevated
> **Delivers:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/templates/core/sprint-report.md, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-retro.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, changelog.d/US1396.md
> **Epic:** EP0394
> **Points:** 8
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** every place that states a run's cost to lead with US dollars priced from the price table, with the fixed-weight token figure labelled as a comparison unit
**So that** the cost I sign is what the run cost, not a figure about 45% high on cache-read-heavy models

## Acceptance Criteria

- **AC1:** Given a closed run whose meter carries a per-model split priced by the table, and an earlier signed run, when `sprint_report.py` writes its page, then a one-line Cost line sits directly under the Verdict stating the run's dollars and dollars per point beside the previous signed run's dollars and dollars per point, and in the Estimates table the Dollar cost row comes before the Priced cost row, whose measure and basis call it a fixed-weight comparison unit and no longer the run's headline cost. Fails on: no Cost line under the verdict, the weighted row above the dollars, or the weighted figure called cost or headline anywhere on the page
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_report_puts_a_dollar_cost_line_under_the_verdict_and_labels_the_weighted_row
- **AC2:** Given a run with a harness capture, when `retro.py` writes its cost paragraph, then the paragraph opens with the run's estimated US dollars and dollars per point from the price table and states the weighted figure after them as a fixed-weight comparison unit, and a retro written before the change, whose paragraph opens `**Priced cost:`, is still read and rewritten by the retro's own parser. Fails on: the paragraph opening with weighted tokens, or an earlier retro's priced paragraph no longer found
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_retro_cost_paragraph_leads_with_dollars_and_reads_an_earlier_retro
- **AC3:** Given a fixture session transcript on two models, when `sprint.py cost --anatomy` runs (text and `--format json`), then the head and the spend-by-role lines state each role's dollars from the price table first and name the weighted column as a fixed-weight comparison unit, and the `TOKEN_WEIGHTS` comment and `PRICED_LABEL` in `lib/run_state.py` no longer say the weights are what a token costs. Fails on: the anatomy head describing its figures as priced cost, or the comment still saying what one token of each component costs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_cost_anatomy_leads_with_dollars_and_the_weights_are_a_comparison_unit
- **AC4:** Given the page's new cost line and relabelled rows, when the evidence annex and the page's stamp are read, then the annex lists the new figure and rule mark with its minor version raised by one from what it held when the unit started, `EVIDENCE_SCHEMA_VERSION` equals it, and a page signed before the change still re-derives its signed fingerprint. Fails on: a new key the annex lacks, an unchanged version, or a signed page failing to re-derive
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py::DollarsLeadTests::test_annex_records_the_dollar_headline_and_old_pages_still_verify

## Summary

From CR0768 AC1, carrying US1323's one-line cost under the verdict (D0694). Today (probed 2026-12-16 on RPT0064 and `sprint.py cost --anatomy`) the page's Estimates table opens its cost rows with Priced cost, basis "the run's headline cost", and puts Dollar cost two rows below; the retro opens `**Priced cost: N priced input-equivalent tokens**`; the anatomy head says "priced in input-equivalent tokens (TOKEN_WEIGHTS)" and lists dollars last; nothing sits under the verdict. The close's own cost line is `close: cost per point:`, which US1397 moves to dollars. US1323's Estimates column reorder (Actual before Forecast) is not carried: the Cost line under the verdict states the actual first, which answers the same misreading.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: four criteria from CR0768 AC1 and US1323; Affects widened to the report templates, cost_anatomy.py, the annex and the docs; Points 5 to 8 for four surfaces and an annex version step |
