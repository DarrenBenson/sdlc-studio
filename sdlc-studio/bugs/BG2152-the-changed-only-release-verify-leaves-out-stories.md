# BG2152: The changed-only release verify leaves out stories that a change does reach

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/story_reach.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py, .claude/skills/sdlc-studio/help/arguments.md, changelog.d/BG2152.md
> **Origin:** gap (US1468)
> **Evidence:** five-leg review before v6.8.0, CODE-4, TRD-2 and TSD-2
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T13:04:33Z

## Summary

`gate.verify_scope` says a story runs when its reach cannot be known. A test that imports a module which imports the changed file is left out, and so is every test under a changed `conftest.py`. Five rules of the lane have no test that fails without them: a red or unbuilt full run never becomes the base, a test outside the two known suites stays in scope, an unresolved selection forces a full run, and CI reuse needs every test file covered. The verdict names the count not run and `tag-check` refuses a changed-only green, so no tag passes on it.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

1. Give a story a test that imports `front`, where `front` imports `core`.
2. Break `core` after a green full verify.
3. The changed-only verify passes with the story not in scope; `--full` is red.

## Proposed Fix

Treat a changed `conftest.py` as reaching every test beneath it, follow imports through project modules, and pin the five rules.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A story the changed-only verify leaves out cannot have been reached by the change: imports are followed through project modules to any depth, and a story whose reach cannot be known runs
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::ReachTests::test_a_change_behind_an_intermediate_module_is_reached
- [ ] **AC2** A changed `conftest.py` reaches every test beneath it, and what a `conftest.py` imports reaches them too
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_story_reach.py::ReachTests::test_a_conftest_reaches_every_test_beneath_it
- [ ] **AC3** Five rules each have a test that fails without them: a red or unbuilt full run never becomes the base, a test file that cannot be placed keeps its story in scope, an unanswerable selection forces a full run, and CI reuse needs every test file covered
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_changed_only_release.py::LaneRuleTests::test_each_rule_of_the_lane_is_pinned

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
