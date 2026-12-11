# BG1887: The sprint report runs a full live checklist pass on every first derivation and unanchored render, and its waiver bounds are unpinned

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG1008.md, changelog.d/
> **Severity:** Low
> **Points:** 2
> **Evidence:** BG1008 review (RUN-01M9G9F2), new and gap
> **Distinct-from:** BG1008

## Summary

`sprint_report.py` `_waivers_answering_rows` (~6266) calls `checklist(root, retro_id)` to find the waivers behind WAIVED rows, so every first derivation and every unanchored render now pays a full live checklist pass (about 28 s on this repository). The timestamped-waiver replay and the after-window bound are unpinned (two mutants survive), nothing pins that an anchored page never reads the live checklist, and the `_waivers_in_force` docstring and the comment at ~5992 still say the section is bounded at both ends, which the answered-row exception no longer is. The BG1008 changelog overstates the case for after-window waivers.

## Steps to Reproduce

1. Time `sprint_report.py` rendering an unanchored page on this repository before and after BG1008.
2. Mutate the after-window bound in `_waivers_in_force`: the suite still passes.

## Proposed Fix

Take the answered waivers from the checklist the derivation already built (`rep["checklist"]`) instead of a second live pass; pin the replay, the after-window bound and the anchored-page rule; correct the docstring, the comment and the changelog fragment.

## Acceptance Criteria

- [ ] **AC1** Given a derivation that has built its checklist, when the waivers section is derived, then checklist() is not called a second time
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_the_waivers_section_reuses_the_derived_checklist
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given an anchored page, when it is rendered, then the live checklist is never read
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_an_anchored_page_never_reads_the_live_checklist
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given a waiver dated after the window that answered a row, then it is not listed, and a timestamped waiver on a filed page is replayed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::WaiverChecklistPassTests::test_after_window_bound_and_timestamped_replay
  - **Verified:** yes (2026-12-11)

## Impact

Rendering the report is slower by tens of seconds, and the waiver section's bounds can regress silently.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
