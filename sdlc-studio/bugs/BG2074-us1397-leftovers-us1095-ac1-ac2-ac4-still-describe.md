# BG2074: US1397 leftovers: US1095 AC1/AC2/AC4 still describe tokens, `cost.baseline_per_point` is a dead key, `run_dollars`' delegated branch is untested

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** sdlc-studio/stories/US1095-the-close-compares-the-run-s-priced-cost.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/reference-retro.md, .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, changelog.d/BG2074.md
> **Origin:** gap (US1397)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:38Z

## Summary

US1095 AC1, AC2 and AC4 (sdlc-studio/stories/US1095-*.md:22,25,31) still describe the priced-token baseline and 'priced tokens' budget while their tests assert dollars (only AC5 got a Superseded note). reference-config.md:332 and templates/config-defaults.yaml:463 still say `cost.baseline_per_point` stands in for the close, but the close reads `sprint_report.dollar_cost_baseline`, which uses no configured figure; `retro.cost_baseline` (retro.py:3607) has no caller. `sprint_report.run_dollars` (:5807) has no direct test of its delegated (lane-run) branch. reference-retro.md:37-38 puts 'led by one line of dollars per point' in a sentence about the priced cost's components, which misplaces it.

## Reach

- sdlc-studio/stories/US1095-the-close-compares-the-run-s-priced-cost.md
- .claude/skills/sdlc-studio/reference-config.md
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- .claude/skills/sdlc-studio/scripts/retro.py::`cost_baseline`
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`::`run_dollars`
- .claude/skills/sdlc-studio/reference-retro.md

## Steps to Reproduce

1. grep -rn 'cost_baseline(' scripts: only the definition.
2. Read US1095 AC1/AC2/AC4 against the dollar tests.
3. grep run_dollars tests: no hit.

## Proposed Fix

Restate AC1, AC2 and AC4 in dollars, retire or re-document `cost.baseline_per_point` and `retro.cost_baseline`, test `run_dollars` with a delegated lane run, and move the dollars-per-point wording in reference-retro.md.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The cost docs, config and story criteria state the baseline in dollars the close reads, and no key or function remains for a baseline nothing reads.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given US1095 AC1, AC2 and AC4, when read, then each states dollars per point as its test asserts
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_us1095_criteria_state_dollars
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given reference-config.md and config-defaults.yaml, when read, then neither names `cost.baseline_per_point` as standing in for the close
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_the_docs_and_config_state_the_dollar_baseline
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given a run with delegated lane runs, when `run_dollars` prices it, then the delegated dollars are folded in
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py::DollarDocsTests::test_run_dollars_folds_in_delegated_lane_runs
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
