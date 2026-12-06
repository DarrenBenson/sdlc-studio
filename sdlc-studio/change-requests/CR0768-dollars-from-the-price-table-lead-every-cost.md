# CR-0768: Dollars from the price table lead every cost figure, and the fixed-weight token figure is kept only as a labelled comparison unit

> **Status:** In Progress
> **Decomposed-into:** EP0394
> **Priority:** Medium
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/loop_guard.py, .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, .claude/skills/sdlc-studio/scripts/tests/test_loop_guard.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py
> **Evidence:** D0390 (the weight table: cache read 0.1, output 5, cache write 1.25 and 2.0); `TOKEN_WEIGHTS` in `lib/run_state.py`, whose comment calls it what one token of each component costs; templates/model-prices.json prices claude-opus-5-5 cache reads at $0.20 against $4.00 input (0.05) and claude-fable-5-2 at $0.20 against $8.00 (0.025). `sprint.py cost --anatomy` on RUN-01M8XZ1C, 2026-12-04: the orchestrator's 5,863,223 priced tokens are $23.45 at the input price and $15.92 from the price table, and the builder's 2,483,809 are $4.97 and $3.37. An agent running sdlc-studio in another project summed the recorded `priced` field at $4 a million and got $3.31 a point against about $2.42 recomputed from the raw components. CR0703 fixes one consumer, the plan's dollar forecast.
> **Date:** 2026-12-04
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-04T16:12:46Z

## Summary

D0390 made the run's priced cost in input-equivalent tokens the headline, weighting each component from one fixed table. The table matched the models of its day, whose cache reads cost a tenth of input. Claude Opus 5.5 and Sonnet 5.5 bill cache reads at 0.05 of input and Fable 5.2 at 0.025, and cache reads are most of an agent's tokens, so the weighted figure now runs about 45% above real cost on this repo's runs. The dollar figures priced per model and component from the price table are right, but the weighted figure is still what a close, a report and a retro lead with, what cost per point is formed from, what the plan's dollar forecast multiplies by an input price (CR0703), and what `loop_guard`'s spend appetite is declared and measured in. The operator ruled that dollars lead (D0687): every cost figure is priced from the price table, and the weighted figure stays only as a labelled unit for comparing runs.

## Impact

Every project that plans or judges a run on cost: the cost per point it reads, the dollar forecast it plans from and the spend ceiling it sets all run high by the share of cache reads, by about 45% on Claude 5.5-era models. A reader converting the recorded figure to dollars at the input price, as another project's agent did, overstates its sprint's cost the same way.

## Acceptance Criteria

- [ ] The close, the sprint report, the retro and `sprint.py cost` state a run's cost first in US dollars priced per model and component from the price table; where the weighted figure is shown it is labelled as a fixed-weight comparison unit, never as cost, and the `TOKEN_WEIGHTS` comment no longer says it is what a token costs
- [ ] Cost per point in the plan, the report and the retro is dollars per point from the price table, and no dollar figure anywhere is formed by multiplying weighted tokens by an input price
- [ ] `loop_guard`'s spend appetite can be declared in US dollars and is measured in price-table dollars; an appetite already declared in weighted tokens is still read, and is named as such where it is reported
- [ ] A fixture run on claude-opus-5-5 whose tokens are mostly cache reads reports the price table's per-component dollar sum as its cost and dollars per point, and the same fixture on claude-opus-5 still reports its own table price

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-04 | sdlc-studio | Raised |
| 2026-12-06 | audit ruling | Refined under D0694: the measured-dollar forecast in AC2 is delivered by US1250 (CR0703), landing in S2 beside these stories. |
