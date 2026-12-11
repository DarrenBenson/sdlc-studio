# BG1888: The lane-run return and the run state's dollar total still token-price a Copilot reading on a shared model id under request billing

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1319 builder and review (RUN-01M9G9F2), gap
> **Distinct-from:** BG1319

## Summary

BG1319 makes `prices.cost` take a `harness` and drop token pricing for a Copilot reading under `pricing.copilot_billing: requests`, but two callers pass none. `sprint.py` `_lane_run_totals` (~10840) prices each lane run as `prices.cost(reading["model"], reading["components"], prices.load(root))`, and `lib/run_state.py` `usd` (~2177) prices `by_model` the same way, so a request-billed Copilot lane run on gpt-6-luna and the run's dollar total are still token-priced, and a mixed-harness run is priced by price block rather than by harness. The replay restore of `copilot_billing` is unpinned.

## Steps to Reproduce

1. Set `pricing.copilot_billing: requests`.
2. Return a Copilot lane run on gpt-6-luna through `sprint lane return`: its `lane_run_cost` carries a token price.

## Proposed Fix

Pass the reading's harness to `prices.cost` in both callers (carrying it per model through `usd`), and pin a Copilot and a Codex reading on a shared id through each, plus the replay restore.

## Acceptance Criteria

- [ ] **AC1** Given request billing and a Copilot lane run on gpt-6-luna, when sprint lane return prices it, then its `lane_run_cost` carries no token price
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::LaneRunCopilotBillingTests::test_a_copilot_lane_run_on_a_shared_id_is_not_token_priced
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given the same setting and a run holding a Copilot and a Codex reading on gpt-6-luna, when `run_state.usd` totals it, then only the Codex reading carries a token price
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_run_state.py::UsdHarnessBillingTests::test_mixed_harness_total_is_priced_by_harness
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given a replayed page, when `copilot_billing` is restored, then the replay prices as the original did
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_report_usd.py::ReportUsdTests::test_replay_restores_copilot_billing
  - **Verified:** yes (2026-12-11)

## Impact

A request-billed Copilot run is still double-billed on the lane return line and in the run total, after BG1319 fixed the page.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
