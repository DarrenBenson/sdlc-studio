# BG2168: BG2158 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_review_cap.py, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/reference-config.md, .claude/skills/sdlc-studio/reference-review.md, .claude/skills/sdlc-studio/templates/config-defaults.yaml, changelog.d/BG2168.md, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, changelog.d/BG2158.md
> **Origin:** regression (BG2158)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T16:58:55Z

## Summary

BG2158 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] AC2 is not met: one APPROVE by a reviewer who names no seat hands a seat that used its cap two fresh rounds, without limit. `_seat_rounds` (critic.py:1342-1360) now mixes the seatless rows into the seat's own, and its `closed` test lets any APPROVE in that mixed list, the seat's own followed by a seatless one included, end the seat's count. Executed with `critic.py record`, no run open, default cap: `sam (qa)` REJECT, `sam (qa)` APPROVE, `lee (product)` APPROVE, `alex` APPROVE, and that same four again and again: all twelve verdicts of three passes were recorded, so qa rejected three times and approved three times. A unit that is not high-risk does the same over two passes. At c7d48b1b2 the second qa REJECT is refused as past the seat's cap, and at 2489cb68d so is everything after the first two verdicts. Without `alex` in the sequence the cap holds. Close a seat's count only when the next row is that seat's own, and add this sequence as a test; [gap] a seat refused for a seatless reviewer's rounds is told something false: after `alex` REJECT and APPROVE, qa's first review is refused with "2 review round(s) recorded by the qa seat" though qa recorded none (critic.py:2875). The test `test_rounds_with_no_seat_count_against_every_seat` pins that wording

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_critic.py`
- .claude/skills/sdlc-studio/scripts/transition.py
- `.claude/skills/sdlc-studio/scripts/tests/test_second_seat.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_lean_review_cap.py`
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_record_past_the_cap.py`
- .claude/skills/sdlc-studio/reference-sprint.md
- .claude/skills/sdlc-studio/reference-config.md
- .claude/skills/sdlc-studio/reference-review.md
- .claude/skills/sdlc-studio/templates/config-defaults.yaml
- changelog.d/BG2158.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2158 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2158 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2158 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_verdict_with_no_seat_hands_no_seat_fresh_rounds
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] AC2 is not met: one APPROVE by a reviewer who names no seat hands a seat that used its cap two fresh rounds, without limit. `_seat_rounds` (critic.py:1342-1360) now mixes the seatless rows into the seat's own, and its `closed` test lets any APPROVE in that mixed list, the seat's own followed by a seatless one included, end the seat's count. Executed with `critic.py record`, no run open, default cap: `sam (qa)` REJECT, `sam (qa)` APPROVE, `lee (product)` APPROVE, `alex` APPROVE, and that same four again and again: all twelve verdicts of three passes were recorded, so qa rejected three times and approved three times. A unit that is not high-risk does the same over two passes. At c7d48b1b2 the second qa REJECT is refused as past the seat's cap, and at 2489cb68d so is everything after the first two verdicts. Without `alex` in the sequence the cap holds. Close a seat's count only when the next row is that seat's own, and add this sequence as a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_verdict_with_no_seat_hands_no_seat_fresh_rounds
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] a seat refused for a seatless reviewer's rounds is told something false: after `alex` REJECT and APPROVE, qa's first review is refused with "2 review round(s) recorded by the qa seat" though qa recorded none (critic.py:2875). The test `test_rounds_with_no_seat_count_against_every_seat` pins that wording
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_rounds_with_no_seat_count_against_every_seat
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** BG2158 AC1 still passes: Outside a run, a second seat's first review is never refused because of another seat's rounds: with the default `review.max_rounds`, a high-risk small fix rejected once, repaired and approved by that seat closes once the second seat approves
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_a_second_seat_records_after_the_first_used_both_rounds
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** BG2158 AC2 still passes: Each seat is still held to the cap on its own rounds, and a unit in a run is counted as before
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_each_seat_keeps_its_own_cap_and_a_run_counts_as_before
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** BG2158 AC3 still passes: A two-seat approval whose rows hold no record of the code is refused for that reason, never as one seat's approval
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py::SecondSeatRoundTests::test_two_seats_with_no_recorded_code_are_named_for_that
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed in the same run: each finding names the test that holds it |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: a review finished by reviewers who name no seat counts against no seat |
