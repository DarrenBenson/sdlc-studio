# US1397: Cost per point in the plan, the report and the retro is dollars per point from the price table, never weighted tokens multiplied by an input price

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-retro.md, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py, changelog.d/US1397.md, .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py, sdlc-studio/stories/US1095-the-close-compares-the-run-s-priced-cost.md
> **Epic:** EP0394
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** cost per point stated in dollars per point from the price table wherever a run is planned or judged
**So that** the cost check and the trend I read compare what runs cost, not weighted tokens

## Acceptance Criteria

- **AC1:** Given three or more earlier signed runs whose pages state Dollars per point, and a run whose gate-cleared units carry Points, when `sprint.py close` runs its cost check, then the `close: cost per point:` line states the run's dollars per gate-cleared point from the price table against the median of those runs' dollars per point, naming them, and the regression issue is raised on that dollar ratio. Fails on: the line stated in priced input-equivalent tokens, or a baseline formed from weighted tokens
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_close_cost_check_is_in_dollars_per_point
  - **Verified:** yes (2026-12-16)
- **AC2:** Given the same earlier runs, when `sprint.py plan` prints its cost budget, then the budget and its per-point rate are in US dollars from the same baseline the close reads, and with fewer runs than the baseline needs it says UNMEASURED and why. Fails on: the plan and the close reading two different baselines, or the budget in weighted tokens
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_plan_cost_budget_is_in_dollars_from_the_close_baseline
  - **Verified:** yes (2026-12-16)
- **AC3:** Given a fixture run on claude-opus-5-5 whose tokens are mostly cache reads, and the same fixture on claude-opus-5, when the report and the retro state the run's cost per point, then each states the price table's per-component dollar sum over the delivered points for its own model, ahead of any weighted per-point figure, and no dollar figure on either is the weighted total times an input price. Fails on: the two models reporting the same dollars, or a dollar figure equal to weighted tokens at the input price
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_per_point.py::DollarsPerPointTests::test_report_and_retro_dollars_per_point_follow_each_models_table_price
  - **Verified:** yes (2026-12-16)

## Summary

From CR0768 AC2 and AC4. Probed 2026-12-16: `close_cost_regression` in sprint.py states `N priced input-equivalent tokens per gate-cleared point` against `retro.cost_baseline`, a median of VELOCITY's priced per point, which the plan's cost budget also reads; the report already has a Dollars per point row and `sprint_report.dollars_per_point_baseline` reads earlier signed pages' dollars per point, so the dollar baseline can be read from there. The plan's dollar forecast (weighted forecast times an input price, `_cost_rates`) is US1250's, not this story's (D0694).

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: three criteria from CR0768 AC2 and AC4; Affects reset to the close check, plan budget, report and retro; Points 3 to 5 because the close and plan baseline moves to dollars |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to test_close_cost_regression.py, which pins the token-based close and plan this story moves to dollars per point |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to US1095, whose AC5 (the configured token baseline stands in under three runs) this story's AC2 supersedes; its Verify is repointed at the renamed test |
