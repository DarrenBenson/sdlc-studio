# BG1797: An approach-first builder in a harness worktree loses its note when the harness removes the unchanged worktree

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_approach_note_survives_worktree.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_lane_brief.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_panel_relay.py, .claude/skills/sdlc-studio/scripts/tests/test_solution_review_land.py, changelog.d/BG1797.md
> **Evidence:** RUN-01M8P5VR, unit US1354, 2026-11-30: worktree .claude/worktrees/agent-a17ad20c72e724c0a absent from `git worktree list` after the approach hand-back; `critic.py approach panel` refused 'the note ... names no file'.
> **Created:** 2026-11-30
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8P5VR - raised during the run, 2026-11-30T12:21:10Z

## Summary

The lane brief tells a unit that takes a solution review to write its approach note under sdlc-studio/.local/lane/ in its worktree, stage nothing and hand back. On Claude Code an sdlc-builder spawned with worktree isolation runs in .claude/worktrees/agent-<id>, and the harness removes that worktree, with its branch, when the agent ends with no tracked change. sdlc-studio/.local/ is ignored, so the note and HANDOFF.md go with it, and `critic.py approach panel --note <that path>` is refused with 'the note ... names no file'. The builder cannot be resumed in place either, since its working directory is gone.

## Steps to Reproduce

1. Open a run whose batch holds a unit `review.solution_review` names (3 points or more, or a high risk class).
2. `sprint.py lane brief --units <id>` and spawn the brief as an sdlc-builder with worktree isolation.
3. The builder writes sdlc-studio/.local/lane/<id>-approach.md and HANDOFF.md in its worktree, stages nothing and returns.
4. `git worktree list` no longer lists .claude/worktrees/agent-<id>, and `critic.py approach panel --unit <id> --note <worktree>/sdlc-studio/.local/lane/<id>-approach.md` exits non-zero: 'names no file'.

## Proposed Fix

Keep the approach hand-in where the harness does not clean it: have the approach-first brief write the note to the main checkout's sdlc-studio/.local/lane/ (or have `lane brief` create the lane's worktree under sdlc-studio/.local/worktrees/lane-<unit> and tell the builder to work there), and have `lane land` and `drive step` read it from that place.

## Acceptance Criteria

### AC1: the approach-first brief names a hand-in place that outlives the builder's worktree

- **Given** an open run whose batch holds a unit `review.solution_review` names
- **When** `sprint.py lane brief --units <id>` prints its brief
- **Then** the approach section names a place inside the builder's worktree for the note and
  HANDOFF.md that git reports as an untracked change, so the harness keeps a worktree that
  holds no other change, and never names the old ignored note path for a worktree lane; a unit
  the setting does not name gets no such section
- **Fails on:** HEAD, whose brief names `sdlc-studio/.local/lane/<id>-approach.md` inside the
  builder's worktree only, which the harness removes with the note when nothing tracked changed
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_approach_note_survives_worktree.py::ApproachNoteSurvivesTests::test_the_brief_names_a_hand_in_place_that_keeps_the_worktree
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane brief`, the builder's whole brief

### AC2: the landing finds the note where the brief put it

- **Given** a builder worktree holding the unit's approach note in the place AC1's brief named
  and none under its `sdlc-studio/.local/lane/`
- **When** `sprint.py lane land --worktree <path> --units <id>` looks for the note
- **Then** the landing's approach check passes on it once every panel seat's GO is recorded against its digest, and with no note present the
  refusal names the place the brief gave
- **Fails on:** HEAD, which reads the note only from the worktree's hand-in and refuses
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_approach_note_survives_worktree.py::ApproachNoteSurvivesTests::test_the_landing_reads_the_note_from_the_hand_in_place
- **Verified:** yes (2026-12-01)
- **Caller:** `sprint.py lane land`, and `sprint.py drive step`, which lands through it

## Impact

Every approach-first unit on Claude Code loses its note at hand-back. In RUN-01M8P5VR the orchestrator recovered US1354's note verbatim from the builder's transcript and recreated the worktree at the same path, a manual step with no command.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-30 | sdlc-studio | Filed |
