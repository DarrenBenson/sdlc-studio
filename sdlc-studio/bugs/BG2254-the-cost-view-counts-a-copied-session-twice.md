# BG2254: The cost view counts a copied session twice and calls another tool's spend a difference

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
> **Origin:** gap (BG2236)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:28Z

## Summary

A session copied into a second transcript is counted in both, and the coverage line does not mention it. Spend from another harness is reported as a `difference` with an explanation that does not fit.

The total a run signs has the same fault. The goal review at the close of v6.9 run 2 forked one session from another, and the run's meter read 550 tokens where 350 were spent, without calling the figure a floor or naming the copies.

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py`

## Steps to Reproduce

Copy a session's transcript under a new name in the project's folder and run sprint.py cost --anatomy: the total includes the calls twice.

## Proposed Fix

Count each call once by its message id across transcripts, say when copies were found, and name another harness's spend as such.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: Low: no work is lost and no check passes that should not.
- [ ] **AC2** A call that appears in two transcripts is counted once in the total, and the coverage line says how many copies were left out
- [ ] **AC3** The total a run's close records counts a forked session's copied calls once

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | Claude (orchestrator) | Paths corrected, and the run's own total added from the goal review |
