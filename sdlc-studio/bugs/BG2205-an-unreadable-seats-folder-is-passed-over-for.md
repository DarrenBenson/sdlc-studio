# BG2205: An unreadable seats folder is passed over for the shipped card

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/persona_resolve.py, .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py
> **Origin:** pre-existing (before 2026-12)
> **Evidence:** the qa review of BG2189, sdlc-studio/reviews/verdicts/BG2189/bce9601fe293-303eabd7.txt
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-24T11:39:19Z

## Summary

`persona_resolve.seat_card` lists `sdlc-studio/personas/seats/` with a call that returns nothing when the folder cannot be read. A seat the project gave its own card is then briefed from the shipped card, and nothing says so. The legacy `personas/amigos/` lookup beside it stops with the error.

## Reach

- `.claude/skills/sdlc-studio/scripts/persona_resolve.py`

## Steps to Reproduce

1. Give the project a seat card with the role `qa` under `sdlc-studio/personas/seats/`.
2. Take the read permission off that folder.
3. Run `persona_resolve.py resolve --seat qa`: it prints the shipped card and exits 0.

## Proposed Fix

List the folder with a call that raises when it cannot be read, as the legacy lookup does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A seat is never briefed from the shipped card while the project's `personas/seats/` folder cannot be listed: the lookup stops with the error, as it does for the legacy folder
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_persona_resolve.py::ResolutionTests::test_an_unreadable_seats_folder_is_an_error_not_the_shipped_card
  - **Verified:** yes (2026-12-24)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
| 2026-12-24 | Claude (v6.8 run 5) | Criteria given their test, one criterion in place of three |
