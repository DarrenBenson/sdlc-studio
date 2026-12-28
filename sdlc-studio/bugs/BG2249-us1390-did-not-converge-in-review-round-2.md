# BG2249: US1390 did not converge in review: round 2 REJECT findings

> **Status:** Superseded
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py, changelog.d/BG2249.md, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** gap (US1390)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:39:41Z

## Summary

US1390 was rejected at round 2, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] another session's subagent spend is counted twice in the anatomy, in dollars too, when that session's main transcript holds no record between the run's start and its last reading: the loop skips such a main transcript (.claude/skills/sdlc-studio/scripts/lib/cost\_anatomy.py:748) before it sets which session the following files belong to (768), so the subagents are booked to the session before it, and `_reconcile` (655) carries their spend forward again. Reproduced: session A works with one subagent and is stamped, its main transcript is compacted to later records with the subagent's file intact, and B takes over. The run's total stays 333,450 priced, but the subagent's 315,900 is in both `other` and `carried forward`, a `difference` row of -315,900 hides it, and the dollars go from $1.14 to $2.23. AC1 asks that each session's records are priced once; [new] in a run that another harness also stamped, that harness's spend is the `difference` row, and the line explaining the row names only other causes (cost\_anatomy.py:1060-1066). A made-up Codex session of 5,000 priced gives a difference of 5,000 with no word of Codex. The rows still sum to the total, so it is not blocking

## Reach

- `.claude/skills/sdlc-studio/scripts/lib/cost_anatomy.py`
- `.claude/skills/sdlc-studio/scripts/lib/run_state.py`
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`
- .claude/skills/sdlc-studio/scripts/sprint.py
- `.claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py`
- changelog.d/US1390.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1390 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1390 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1390 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] another session's subagent spend is counted twice in the anatomy, in dollars too, when that session's main transcript holds no record between the run's start and its last reading: the loop skips such a main transcript (.claude/skills/sdlc-studio/scripts/lib/cost\_anatomy.py:748) before it sets which session the following files belong to (768), so the subagents are booked to the session before it, and `_reconcile` (655) carries their spend forward again. Reproduced: session A works with one subagent and is stamped, its main transcript is compacted to later records with the subagent's file intact, and B takes over. The run's total stays 333,450 priced, but the subagent's 315,900 is in both `other` and `carried forward`, a `difference` row of -315,900 hides it, and the dollars go from $1.14 to $2.23. AC1 asks that each session's records are priced once
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] in a run that another harness also stamped, that harness's spend is the `difference` row, and the line explaining the row names only other causes (cost\_anatomy.py:1060-1066). A made-up Codex session of 5,000 priced gives a difference of 5,000 with no word of Codex. The rows still sum to the total, so it is not blocking
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** US1390 AC1 still passes: Every session of a run is priced by role
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_cost_anatomy.py::HandedOverRunTests::test_every_session_the_run_names_is_priced_once

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Superseded by BG2254, which carries the one finding left, the wording for another harness's spend. US1390 was approved at round 3 and is Done |
