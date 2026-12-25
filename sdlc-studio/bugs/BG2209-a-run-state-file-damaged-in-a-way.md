# BG2209: A run state file damaged in a way JSON allows still stops a brief with a traceback

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_brief_verdict_path.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the qa review of BG2204, sdlc-studio/reviews/verdicts/BG2204/18c855164d9e-74181b73.txt
> **Distinct-from:** BG2204
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T13:29:16Z

## Summary

BG2204 answers for a run state file that is cut short. Three other kinds of damage are not answered as it is. A file that is valid JSON of the wrong shape, such as a batch that is a number, ends `critic.py brief` in a TypeError traceback. A file holding bytes that are not UTF-8 gets one line that names neither the file nor the repair, because `run_state.read` catches OSError alone. `critic.py approach spend` over a file cut short exits 1 where the other verbs exit 2. The answers were the same before BG2204. `sprint.py handoff` also ends in a traceback on a file that is not valid JSON, where `critic.py brief` gives one line (`lib/resume_brief.py`).

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/lib/resume_brief.py`

## Steps to Reproduce

1. Write `{"batch": 5, "outcome": "running"}` to `sdlc-studio/.local/run-state.json`.
2. Run `critic.py brief --unit <id> --seat qa`: it ends in a traceback.
3. Write a byte that is not UTF-8 to the file instead and run it again: the one line names no file.

## Proposed Fix

Raise `RunStateError`, naming the file and the repair, for bytes that are not text and for a field of the wrong type, and let `approach spend` pass it on.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No critic.py verb prints a traceback for a run state file it cannot use, and each names the file and the repair
- [ ] **AC2** The behaviour described is corrected: BG2204 answers for a run state file that is cut short.
- [ ] **AC3** The proposed fix lands, pinned by a test: Raise `RunStateError`, naming the file and the repair, for bytes that are not text and for a field of the wrong type, and let `approach spend` pass it on.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | A repair was rejected in both its review rounds, so this stays open. The second found that `critic.py record`, for a unit outside the open run's batch, could still end in a traceback or write one field before it refused. Both are repaired in a lane, tested and not reviewed |
| 2026-12-25 | Claude (v6.8 run 5) | `sprint.py handoff` added, from BG2142's last QA review |
