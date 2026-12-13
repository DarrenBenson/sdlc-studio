# BG1941: The report's run Dollar cost prices a mixed-harness run by one harness's price block, and the BG1888 changelog over-claims

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/
> **Severity:** Medium
> **Points:** 2

## Summary

Found by the BG1888 builder and review. `run_state.usd` now takes a per-harness split (`by_harness`), but `sprint_report._run_usd` still prices the run's total through `prices.for_harness(table, usd.get("harness"))`, one harness for the whole run, so a run that two harnesses read (a pre-existing gap) is priced by price block. `changelog.d/BG1888.md` over-claims mixed-run pricing, and the `by_harness` lower-bound "not in split" mutant survives.

## Steps to Reproduce

1. Close a run read by two harnesses that price one model id differently. 2. The Dollar cost row prices all tokens at one harness's rate.

## Proposed Fix

Build the per-harness split from the page's own readings and pass it to `run_state.usd(by_harness=...)`, reword the changelog before it ships, and pin the lower-bound case.

## Acceptance Criteria

- [ ] **AC1** The Dollar cost row of a run two harnesses read prices each harness's tokens at its own prices
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarTests::test_each_harness_is_priced_at_its_own_rates
  - **Verified:** yes (2026-12-13)
- [ ] **AC2** The `by_harness` lower-bound path has a test that fails when a model missing from the split is dropped
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::MixedHarnessDollarTests::test_the_lower_bound_names_a_model_not_in_the_split
  - **Verified:** yes (2026-12-13)
- [ ] **AC3** The BG1888 changelog states only what is wired
  - **Verify:** manual read changelog.d/BG1888.md and confirm it claims no mixed-run pricing the report does not do

## Impact

A signed page's dollar figure is wrong for a mixed run.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-13 | orchestrator | Affects widened to reference-evidence-schema.md, so the mixed-harness pricing change carries its own envelope rule mark and a filed page re-derives unchanged (D0318/D0320, as BG1919 round one ruled) |
