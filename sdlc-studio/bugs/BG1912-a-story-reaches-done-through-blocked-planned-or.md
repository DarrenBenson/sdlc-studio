# BG1912: A story reaches Done through Blocked, Planned or In Progress without ever being asked the Definition of Ready

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sign_respects_carried_units.py, .claude/skills/sdlc-studio/scripts/tests/test_sign_names_its_trailers.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_sign_seals_once.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_two_role.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_signoff_verbs.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_coverage_opt_in.py, .claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_sign.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_report_operator_interventions.py, .claude/skills/sdlc-studio/scripts/tests/test_close_cost_regression.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_depth_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_no_test_plan_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_decision.py, changelog.d/
> **Severity:** Medium
> **Points:** 2

## Summary

Found by the BG1679 review as a pre-existing gap. `transition._never_ready_gate` asks the Definition of Ready (an `Affects` that is not a typo, and `Points` on the scale) only when the story leaves Draft or Proposed (`_NEVER_READY`). A story that goes Draft to Blocked to Ready, Draft to Planned to Done, or Draft to In Progress to Done is never asked, so it reaches Done with no `Affects` and no `Points`. The `_unready_items` docstring also says a story already Ready is not asked again at Done because it met the items on the way in, which is false for the Blocked route.

## Steps to Reproduce

1. Create a story with no Affects and no Points, status Draft. 2. `transition.py set <story> Blocked`, then `Ready`, then `Done`, or Draft to In Progress to Done. 3. The Ready or Done step is accepted and the story is Done with neither field.

## Proposed Fix

Ask the Definition of Ready on any move into Ready or Done from a status that has not yet met it, not only from Draft or Proposed (for example by remembering that the story was asked on the way in, or by asking at Done whenever the fields are absent). Correct the `_unready_items` docstring to say what is actually asked and when.

## Acceptance Criteria

- [ ] **AC1** A story moved Draft to Blocked to Ready, Draft to Planned to Done, or Draft to In Progress to Done with no Affects or no Points is refused (or warned under the judgement mode) exactly as Draft to Done is
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::NeverReadyRouteTests::test_a_story_cannot_reach_done_through_blocked_planned_or_in_progress_unready
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** A story that met the Definition of Ready on its way to Ready is not refused again at Done
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::NeverReadyRouteTests::test_a_story_that_met_the_bar_at_ready_is_not_asked_again_at_done
  - **Verified:** yes (2026-12-12)
- [ ] **AC3** The `_unready_items` docstring states when the Definition of Ready is asked, with no claim that contradicts the Blocked route
  - **Verify:** manual read the `_unready_items` docstring in transition.py and confirm it states where the Definition of Ready is asked and makes no claim the Blocked route contradicts

## Impact

A story can be marked Done with no declared files and no size, so velocity, the grooming gate and the Affects check judge a unit that never met the bar the plan applies.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
| 2026-12-12 | orchestrator | Affects widened to the eight test modules whose fixtures move an unready story to Done (found at build) |
| 2026-12-12 | orchestrator | Affects widened to test_lean_sign.py (the shared sign fixture) and test_lean_report_operator_interventions.py, whose Points-without-Affects stories the fix makes un-Done-able (found at build) |
| 2026-12-12 | orchestrator | Affects widened to test_close_cost_regression.py and test_lean_no_depth_gate.py, whose Review-status fixtures the Done gate now refuses (round-one REJECT) |
| 2026-12-12 | orchestrator | Affects widened to test_lean_no_test_plan_gate.py and test_sprint_decision.py, whose fixture stories without Affects or Points the Done and Ready gates now refuse (whole-suite run at round two) |
