# BG2206: A review card that cannot be read is passed over, and its folder ends in a traceback

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the qa review of BG2205, sdlc-studio/reviews/verdicts/BG2205/468870afb276-a83ed321.txt
> **Distinct-from:** BG2205
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-24T12:03:23Z

## Summary

`persona_resolve.seat_card` asks `card_role` for each card's seat, and `card_role` answers nothing for a file it cannot read. A seat whose own card cannot be read, in a folder that can be listed, is briefed from the shipped card and nothing says so. Where the folder itself cannot be read, `persona_resolve.py resolve` and `sprint.py lane review` on a standing REJECT end in a traceback, where `critic.py brief` refuses in a line.

## Reach

- `.claude/skills/sdlc-studio/scripts/persona_resolve.py`

## Steps to Reproduce

1. Give the project a seat card with the role `qa` under `sdlc-studio/personas/seats/`.
2. Take the read permission off the card.
3. Run `persona_resolve.py resolve --seat qa`: it prints the shipped card and exits 0.
4. Take the read permission off the folder instead and run it again: it ends in a traceback.

## Proposed Fix

Raise one error the callers already refuse, naming the file, for a card or a folder that cannot be read.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A seat whose project card may be in a file or folder that cannot be read is refused in a line that names it, never briefed from the shipped card and never ended in a traceback
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py::ResolutionTests::test_a_card_that_cannot_be_read_is_refused_in_a_line_that_names_it
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test, one criterion in place of three |
| 2026-12-24 | Claude (v6.8 run 5) | Round 1 review: a legacy card, the `personas/` folder itself and a seat only the project declares are refused in the same line |
| 2026-12-24 | Claude (v6.8 run 5) | Round 2 review: the list of seats passes over a folder it cannot look at, so `sprint.py lane review` ends in no traceback, and two cards of one role are warned of once |
