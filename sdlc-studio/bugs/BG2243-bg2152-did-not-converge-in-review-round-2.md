# BG2243: BG2152 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_reach.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, .claude/skills/sdlc-studio/help/arguments.md, changelog.d/BG2243.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** regression (BG2152)
> **Created:** 2026-12-26
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAR010 - raised during the run, 2026-12-26T05:44:35Z

## Summary

BG2152 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] AC1 is not met where a string loads a module by a bare name and that module's own reach is unknown. `_reach` follows such a module but drops its unknown (lib/story\_reach.py:1451, `if not loose`), so the story is left out as known. Driven with real uvicorn: the test calls `uvicorn.Config('app_main:app').load()`, app\_main.py loads its plug-ins by a glob, and plugs/users.py, which another test imports, changes. `gate.py --release` leaves the story out and passes, `--release --full` is red. A standard library `EntryPoint(value='app_main').load()` does the same, while `import app_main` runs the story, and the parent commit d3a815721 ran both; BLOCKING: [regression] AC1 is not met for what postcss.config.js imports. vitest loads that file for any style it processes, but `_JS_CONFIG` (lib/story\_reach.py:41) does not list it, so its imports are in no test's reach, while its import of the changed file stops the run-everything rule. Driven with vitest 5 and `css: true`: the test imports `../src/a.css?inline`, postcss.config.js imports ./colours.js, and colours.js changes. `--release` leaves the story out and passes, `--release --full` is red, and the parent commit ran it

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/story_reach.py`
- .claude/skills/sdlc-studio/scripts/gate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_story_reach.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py`
- .claude/skills/sdlc-studio/help/arguments.md
- changelog.d/BG2152.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2152 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2152 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2152 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] AC1 is not met where a string loads a module by a bare name and that module's own reach is unknown. `_reach` follows such a module but drops its unknown (lib/story\_reach.py:1451, `if not loose`), so the story is left out as known. Driven with real uvicorn: the test calls `uvicorn.Config('app_main:app').load()`, app\_main.py loads its plug-ins by a glob, and plugs/users.py, which another test imports, changes. `gate.py --release` leaves the story out and passes, `--release --full` is red. A standard library `EntryPoint(value='app_main').load()` does the same, while `import app_main` runs the story, and the parent commit d3a815721 ran both
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: BLOCKING: [regression] AC1 is not met for what postcss.config.js imports. vitest loads that file for any style it processes, but `_JS_CONFIG` (lib/story\_reach.py:41) does not list it, so its imports are in no test's reach, while its import of the changed file stops the run-everything rule. Driven with vitest 5 and `css: true`: the test imports `../src/a.css?inline`, postcss.config.js imports ./colours.js, and colours.js changes. `--release` leaves the story out and passes, `--release --full` is red, and the parent commit ran it
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** BG2152 AC1 still passes: A story the changed-only verify leaves out cannot have been reached by the change: imports are followed through project modules to any depth, and a story whose reach cannot be known runs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::ReachTests::test_a_change_behind_an_intermediate_module_is_reached
- [ ] **AC5** BG2152 AC2 still passes: A changed `conftest.py` reaches every test beneath it, and what a `conftest.py` imports reaches them too
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::ReachTests::test_a_conftest_reaches_every_test_beneath_it
- [ ] **AC6** BG2152 AC3 still passes: Five rules each have a test that fails without them: a red or unbuilt full run never becomes the base, a test file that cannot be placed keeps its story in scope, an unanswerable selection forces a full run, and CI reuse needs every test file covered
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::LaneRuleTests::test_each_rule_of_the_lane_is_pinned

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-26 | sdlc-studio | Filed |
