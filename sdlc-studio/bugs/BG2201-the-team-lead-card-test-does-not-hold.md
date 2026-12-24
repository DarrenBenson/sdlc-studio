# BG2201: The team lead card test does not hold what its Evidence section says

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/tests/test_persona_coherence.py
> **Origin:** regression (BG2155)
> **Evidence:** second review of BG2155, 2026-12-24; `tools/tests/test_persona_coherence.py`:605
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T08:07:42Z

## Summary

US1146 AC7's test lets the team lead's card differ by one Evidence section (D0749). It asks only that the section mentions D0436, so a section that says the card is drawn from a recorded interview passes, as does one with an extra line. A second heading put inside the section passes when it is underlined or indented, because the test looks for a heading that starts with a hash in the first column. The card holds none of these today.

## Reach

- `tools/tests/test_persona_coherence.py`

## Steps to Reproduce

1. Change the card's Evidence section to say it is drawn from a recorded interview.
2. Run the test US1146 AC7 names: it passes.

## Proposed Fix

Hold the section word for word in the test, as the End goals are held.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A change to what the team lead's Evidence section says, or a second section put inside it, fails US1146 AC7's test
- [ ] **AC2** The behaviour described is corrected: US1146 AC7's test lets the team lead's card differ by one Evidence section (D0749).
- [ ] **AC3** The proposed fix lands, pinned by a test: Hold the section word for word in the test, as the End goals are held.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
