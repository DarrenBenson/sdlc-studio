# BG2204: A brief stops with a traceback when the run state file is cut short

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the third hunt on BG2142's repair, 2026-12-24; critic.py:8004
> **Distinct-from:** BG1125
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T10:51:49Z

## Summary

`critic.py brief` prints a Python traceback when `sdlc-studio/.local/run-state.json` is not valid JSON, as after a full disk or an interrupted write. The last line names the file and the repair; the lines above it read as a fault in the tool. Every other command that reads the run prints that last line alone.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. In a project with one bug, write `{"run":` as sdlc-studio/.local/run-state.json.
2. Run `critic.py brief --unit BG0001 --seat qa`.
3. A traceback ending in RunStateError is printed; `handoff.py show` prints one error line.

## Proposed Fix

Catch `RunStateError` where critic.py runs a verb, and print its message as one line.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No critic.py verb prints a traceback for a run state that is not valid JSON: it exits 2 with one line naming the file and the repair
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py::UnreadableRunTests::test_no_verb_prints_a_traceback_over_a_run_state_cut_short
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | One criterion with its test; caught for every verb in one place |
