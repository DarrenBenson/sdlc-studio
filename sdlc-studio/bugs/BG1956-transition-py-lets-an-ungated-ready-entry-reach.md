# BG1956: transition.py lets an ungated Ready entry reach Done without Affects or Points, and accepts Done to Ready unasked

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py,.claude/skills/sdlc-studio/scripts/tests/test_transition.py,changelog.d/,.claude/skills/sdlc-studio/scripts/tests/test_gitutil_fixture_template.py
> **Created:** 2026-12-13
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9N1TC - raised during the run, 2026-12-13T09:21:52Z

## Summary

Two defects in transition.py found by the BG1912 reviews. (1) A story filed or forced at Ready skips the Ready entry gate, so it reaches Done with no `Affects` or `Points` (pre-existing). (2) `_MET_READY = ("Ready", "Done")` (transition.py ~470, used at ~522) exempts Done for a Ready target, so Done to Ready is accepted without being asked for, although the code comment and the BG1912 changelog fragment say otherwise; no test pins it.

## Steps to Reproduce

1. File a story directly at Ready, with no Affects or Points.
2. Transition it to Done: it is accepted.
3. Transition a Done unit to Ready without asking for it: it is accepted via `_MET_READY`.

## Proposed Fix

Check Affects and Points on the way to Done for a unit that entered at Ready ungated, and drop Done from the set that satisfies a Ready target unless the caller asks for a reopen. Pin both.

## Acceptance Criteria

- [ ] **AC1** A story that entered Ready ungated is refused at Done while it lacks Affects or Points; a story that met the Definition of Ready at Ready is not asked again at Done (BG1912, D0718).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_ungated_ready_entry_needs_affects_and_points_for_done
  - **Verified:** yes (2026-12-14)
- [ ] **AC2** Done to Ready is refused without `--force`, and `--force` reopens it (D0718).
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_transition.py::UngatedReadyTests::test_done_to_ready_needs_an_explicit_ask
  - **Verified:** yes (2026-12-14)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-13 | sdlc-studio | Filed |
| 2026-12-14 | orchestrator | AC1 and AC2 worded to D0718: `--force` is the reopen ask; BG1912's met-at-Ready rule stands |
| 2026-12-14 | orchestrator | Affects widened to test_gitutil_fixture_template.py, which pins the count of test_transition.py test methods |
