# BG2183: A small change closes on criteria that were changed after its review approved it

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/transition.py, .claude/skills/sdlc-studio/scripts/small_change.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_transition.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** pre-existing (2026-12, US1049)
> **Evidence:** BG2143's APPROVE (91a8fe91c5e7), recorded as pre-existing and not filed at the time
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-23T02:33:37Z

## Summary

A unit on the small-change path closes only on the code its approving review read. Its criteria are not compared: one weakened after the APPROVE and run again still closes the unit, so the review approved a promise the unit no longer makes. `transition.small_change_standing` reads the code, the seats and the limits, and never the criteria. An ordinary unit has a run's report and a signature after its review, and this path has neither.

## Reach

- .claude/skills/sdlc-studio/scripts/transition.py
- `.claude/skills/sdlc-studio/scripts/small_change.py`
- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Take a bug on the small-change path to an independent APPROVE.
2. Reword a criterion to ask for less and point its `Verify:` line at a test that passes, then run `verify_ac.py run`.
3. Set it Fixed: it closes, and nothing names the change.

## Proposed Fix

Keep a digest of the criteria on the verdict row, as the code is kept, and refuse a close whose criteria differ, less the stamps a run writes.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A small change closes only on the criteria its approving review read
- [ ] **AC2** The behaviour described is corrected: A unit on the small-change path closes only on the code its approving review read.
- [ ] **AC3** The proposed fix lands, pinned by a test: Keep a digest of the criteria on the verdict row, as the code is kept, and refuse a close whose criteria differ, less the stamps a run writes.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
