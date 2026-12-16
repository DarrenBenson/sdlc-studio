# US1398: `loop_guard`'s spend appetite can be declared in US dollars, and an appetite declared in weighted tokens is still read and named as such

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0768
> **Created:** 2026-12-06
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/loop_guard.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py, changelog.d/US1398.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml
> **Epic:** EP0394
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** to declare a run's spend appetite in US dollars and have the breaker measure it in price-table dollars
**So that** the ceiling I set is the money I am willing to spend

## Acceptance Criteria

- **AC1:** Given a run whose dollar spend appetite is declared by `loop_guard.py budget --appetite-spend-usd N`, by `sprint plan --appetite-spend-usd N` stamped on the run, or by config `appetite.spend_usd`, and a meter reading priced from the table, when `loop_guard.py budget` runs, then spend is judged in price-table dollars: it warns at 75 and 95 per cent, exits the budget code at or over the ceiling, and names the figure in US dollars. Fails on: a dollar ceiling compared with weighted tokens, or the flag, stamp or key ignored
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_a_dollar_appetite_is_judged_in_price_table_dollars
  - **Verified:** yes (2026-12-16)
- **AC2:** Given a run whose appetite is declared only in weighted tokens (`--appetite-spend`, the run's `appetite.spend`, or config `appetite.spend` or `capacity.spend`), when budget runs, then it is judged as before and every line that reports it names its unit as weighted input-equivalent tokens, a fixed-weight comparison unit, not dollars. Fails on: a token appetite no longer read, or reported as dollars or as cost
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_a_token_appetite_is_still_read_and_named_as_weighted_tokens
  - **Verified:** yes (2026-12-16)
- **AC3:** Given a dollar appetite and a reading with a model the price table does not price, or a table that cannot be read, when budget runs, then spend is NOT JUDGED at that boundary naming why, never counted as $0, and minutes and units still judge; a negative `appetite.spend_usd` or flag is refused at plan. Fails on: an unpriced model read as $0, or the breaker stopping on an unreadable price
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_loop_guard_spend_usd.py::SpendUsdTests::test_an_unpriced_reading_leaves_a_dollar_appetite_unjudged
  - **Verified:** yes (2026-12-16)

## Summary

From CR0768 AC3. Probed 2026-12-16: `loop_guard._resolve_spend_appetite` reads `--appetite-spend`, the run's `appetite.spend` and config `appetite.spend`/`capacity.spend` as whole priced input-equivalent tokens, and `run_state.spend_now` returns only a priced total, so a dollar reading must be added there (from the reading's per-model split, `run_state.usd`) and the plan must stamp a dollar appetite. The flag and key names above are the proposed spelling; the builder may choose others if the criteria's tests name them.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-06 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: three criteria from CR0768 AC3; Affects widened to run_state.py, sprint.py and reference-sprint.md, which hold the spend read and the plan's stamp; Points 3 to 5 |
| 2026-12-16 | Claude Opus 5.5 (run 2 of D0732) | Affects widened to templates/config-defaults.yaml, where the new `appetite.spend_usd` key must be declared (test_lean_config_keys_read) |
