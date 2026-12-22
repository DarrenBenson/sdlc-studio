# BG2138: US1391 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/agents/sdlc-builder.md, .claude/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, tools/test-noise-baseline.json, changelog.d/BG2138.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py
> **Origin:** gap (US1391)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T09:14:19Z

## Summary

US1391 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the review brief's UNIT DIFF still prints an external unit's criteria outside the fence when Affects names a directory holding its own artefact (critic.py:6280-6287, `_holds_outside_text` compares the declared path for equality only, and critic.py:6387 then diffs the directory). With a stamped US0001, a run base, a commit touching the story and Affects `src/widget.py, sdlc-studio/stories` (likewise `sdlc-studio/` or `./sdlc-studio/stories/`), `critic.py brief --unit US0001 --seat qa --tier light` (and full) prints `diff --git a/sdlc-studio/stories/US0001-x.md` with the `### AC1:` line, its Verify line and the added line unfenced, against AC2, and the claim at changelog.d/US1391.md that the unit diff leaves out the unit's own artefact and its request's is false for this case; no test declares a directory

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/lib/sdlc_md.py`
- .claude/agents/sdlc-builder.md
- .claude/agents/sdlc-reviewer.md
- .claude/skills/sdlc-studio/templates/agents/sdlc-builder.md
- .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md
- `.claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py`
- tools/test-noise-baseline.json
- changelog.d/US1391.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1391 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1391 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1391 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] the review brief's UNIT DIFF still prints an external unit's criteria outside the fence when Affects names a directory holding its own artefact (critic.py:6280-6287, `_holds_outside_text` compares the declared path for equality only, and critic.py:6387 then diffs the directory). With a stamped US0001, a run base, a commit touching the story and Affects `src/widget.py, sdlc-studio/stories` (likewise `sdlc-studio/` or `./sdlc-studio/stories/`), `critic.py brief --unit US0001 --seat qa --tier light` (and full) prints `diff --git a/sdlc-studio/stories/US0001-x.md` with the `### AC1:` line, its Verify line and the added line unfenced, against AC2, and the claim at changelog.d/US1391.md that the unit diff leaves out the unit's own artefact and its request's is false for this case; no test declares a directory
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::ExternalTextFenceTests::test_a_declared_directory_holding_the_artefact_prints_no_outside_text
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** US1391 AC1 still passes: The builder's brief prints external text only inside a fence that names its source
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::ExternalTextFenceTests::test_the_lane_brief_prints_external_text_only_inside_the_fence
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** US1391 AC2 still passes: The reviewer's brief does the same
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::ExternalTextFenceTests::test_the_review_brief_prints_external_text_only_inside_the_fence
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1391 AC3 still passes: Text that closes the fence cannot escape it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::ExternalTextFenceTests::test_text_holding_a_fence_cannot_close_the_block
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1391 AC4 still passes: A unit refined from an external request is fenced, and an unstamped unit is unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py::ExternalTextFenceTests::test_a_unit_of_an_external_request_is_fenced_and_an_unstamped_unit_is_unchanged
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
