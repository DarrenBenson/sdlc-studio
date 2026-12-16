# EP0394: Every cost figure is in price-table dollars

> **Status:** In Progress
> **Derived Point Total:** 24
> **Parent:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Size:** L

## Summary

Decomposed from CR0768. Delivers the work CR0768 requested.

## Story Breakdown

- [x] [US1396: The close, the report, the retro and sprint cost lead with price-table dollars per model and component, label the weighted figure as a comparison unit, and put a one-line cost under the verdict](../stories/US1396-the-close-the-report-the-retro-and-sprint.md)
- [ ] [US1397: Cost per point in the plan, the report and the retro is dollars per point from the price table, never weighted tokens multiplied by an input price](../stories/US1397-cost-per-point-in-the-plan-the-report.md)
- [ ] [US1398: `loop_guard`'s spend appetite can be declared in US dollars, and an appetite declared in weighted tokens is still read and named as such](../stories/US1398-loop-guard-s-spend-appetite-can-be-declared.md)
- [ ] [US1399: The report's trend table marks where a run's cost figure changed basis](../stories/US1399-the-report-s-trend-table-marks-where-a.md)
- [x] [US1438: Record and show a corrected spend for a sealed run without touching its signed report](../stories/US1438-record-and-show-a-corrected-spend-for-a.md)
- [ ] [US1462: The retro's cost paragraph and sprint cost --anatomy lead with price-table dollars and label the weighted figure a comparison unit](../stories/US1462-the-retro-s-cost-paragraph-and-sprint-cost.md)

## Acceptance Criteria (Epic Level)

- [ ] The close, the sprint report, the retro and `sprint.py cost` state a run's cost first in US dollars priced per model and component from the price table; where the weighted figure is shown it is labelled as a fixed-weight comparison unit, never as cost, and the `TOKEN_WEIGHTS` comment no longer says it is what a token costs
- [ ] Cost per point in the plan, the report and the retro is dollars per point from the price table, and no dollar figure anywhere is formed by multiplying weighted tokens by an input price
- [ ] `loop_guard`'s spend appetite can be declared in US dollars and is measured in price-table dollars; an appetite already declared in weighted tokens is still read, and is named as such where it is reported
- [ ] A fixture run on claude-opus-5-5 whose tokens are mostly cache reads reports the price table's per-component dollar sum as its cost and dollars per point, and the same fixture on claude-opus-5 still reports its own table price

> Carried from the request. Author each story's own ACs against its
> slice while grooming - these are the epic's completion bar, not any
> single story's.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
