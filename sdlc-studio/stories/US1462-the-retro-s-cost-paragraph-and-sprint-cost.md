# US1462: The retro's cost paragraph and sprint cost --anatomy lead with price-table dollars and label the weighted figure a comparison unit

> **Status:** Done
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/reference-retro.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py, changelog.d/US1462.md
> **Epic:** EP0394
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** the retro's cost paragraph and `sprint.py cost --anatomy` to lead with US dollars priced from the price table, with the fixed-weight token figure labelled as a comparison unit
**So that** the cost I read after a run is what it cost, not a weighted figure about 45% high on cache-read-heavy models

## Acceptance Criteria

- **AC1:** Given a run with a harness capture, when `retro.py` writes its cost paragraph, then the paragraph opens with the run's estimated US dollars and dollars per point from the price table and states the weighted figure after them as a fixed-weight comparison unit, and a retro written before the change, whose paragraph opens `**Priced cost:`, is still read and rewritten by the retro's own parser. Fails on: the paragraph opening with weighted tokens, or an earlier retro's priced paragraph no longer found
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py::DollarsLeadTests::test_retro_cost_paragraph_leads_with_dollars_and_reads_an_earlier_retro
  - **Verified:** yes (2026-12-16)
- **AC2:** Given a fixture session transcript on two models, when `sprint.py cost --anatomy` runs (text and `--format json`), then the head and the spend-by-role lines state each role's dollars from the price table first and name the weighted column as a fixed-weight comparison unit, and the `TOKEN_WEIGHTS` comment and `PRICED_LABEL` in `lib/run_state.py` no longer say the weights are what a token costs. Fails on: the anatomy head describing its figures as priced cost, or the comment still saying what one token of each component costs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead_retro.py::DollarsLeadTests::test_cost_anatomy_leads_with_dollars_and_the_weights_are_a_comparison_unit
  - **Verified:** yes (2026-12-16)

## Summary

Split from US1396 (8 points, at the ceiling US0854 AC1 refuses) on 2026-12-16: this story carries US1396's former AC2 (the retro paragraph) and AC3 (cost --anatomy and the `TOKEN_WEIGHTS` wording); US1396 keeps the report and the annex. From CR0768 AC1.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Created via `new` (deterministic) |
