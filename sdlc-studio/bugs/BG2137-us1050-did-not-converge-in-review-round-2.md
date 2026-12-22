# BG2137: US1050 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, changelog.d/BG2137.md, tools/test-noise-baseline.json, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py, changelog.d/US1050.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_runbook.py
> **Origin:** gap (US1050)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T09:12:22Z

## Summary

US1050 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] a unit that outgrew the path and was delivered through a run as the refusal advises is stuck at Fixed once that run closes: the open-run exemption ends and `closed=already` drops only `outgrew-declaration`, so Verified and Closed are refused again (transition.py:1363, transition.py:1215). Executed in the unit's own fixture: a second declared production file, run holds BG0001, full-tier independent APPROVE, Fixed exits 0, set the run outcome to goal-reached, then `transition.py set BG0001 Verified` or `Closed` exits 1 with `production-files` and the same `sprint plan` advice, leaving only `--force`

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py
- `.claude/skills/sdlc-studio/scripts/close_owed.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py`
- changelog.d/US1050.md
- tools/test-noise-baseline.json

## Steps to Reproduce

1. Read the round 2 REJECT of US1050 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1050 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1050 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] a unit that outgrew the path and was delivered through a run as the refusal advises is stuck at Fixed once that run closes: the open-run exemption ends and `closed=already` drops only `outgrew-declaration`, so Verified and Closed are refused again (transition.py:1363, transition.py:1215). Executed in the unit's own fixture: a second declared production file, run holds BG0001, full-tier independent APPROVE, Fixed exits 0, set the run outcome to goal-reached, then `transition.py set BG0001 Verified` or `Closed` exits 1 with `production-files` and the same `sprint plan` advice, leaving only `--force`
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_a_unit_delivered_through_a_run_moves_on_after_the_run_closes
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** US1050 AC1 still passes: Given a started small-change bug whose criteria pass and which has no delivery verdict, when `transition.py set --status Fixed` runs, then it exits non-zero naming `critic.py brief`, and the status is unchanged.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_an_unreviewed_small_change_is_refused_its_terminal_status
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** US1050 AC2 still passes: Given two started small-change bugs, one approved by its own author and one with an independent light-tier APPROVE whose risk band tiers full, when `transition.py set --status Fixed` runs on each, then each is refused, naming the self-review or the depth the band demands.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_an_approval_that_does_not_cover_the_unit_is_refused
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** US1050 AC3 still passes: Given a started small-change bug independently approved at its derived depth whose diff since its base now touches a second production file, when `transition.py set --status Fixed` runs, then it exits non-zero naming the check's reason and `sprint plan`, and the status is unchanged.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_a_change_that_no_longer_qualifies_is_refused_its_terminal_status
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1050 AC4 still passes: Given a started small-change bug that still qualifies and is independently approved at its derived depth, when it moves to Fixed and `close_owed.py detect` runs after a baseline, then detect exits 0 with nothing owed, and `status.py` prints no close-owed advisory for it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_a_reviewed_small_change_owes_no_sprint_close
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1050 AC5 still passes: Given a bug moved to Fixed outside any run without starting the small path, when `close_owed.py detect` runs after a baseline, then the bug is still owed.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SmallChangeTerminalTests::test_a_runless_fix_off_the_path_still_owes_a_close
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
