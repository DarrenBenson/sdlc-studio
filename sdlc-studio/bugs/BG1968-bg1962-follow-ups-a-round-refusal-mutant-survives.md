# BG1968: BG1962 follow-ups: a `round_refusal` mutant survives, seven triple blank lines were added, and AC18 and Affects name the wrong places

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_engagement_floor.py, .claude/skills/sdlc-studio/scripts/tests/test_lessons_close_ordered_item.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sdlc_md.py, sdlc-studio/bugs/BG1962-unpinned-mutants-found-by-the-sweep-s-reviews.md, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9RZ6R - raised during the run, 2026-12-14T06:57:54Z

## Summary

From BG1962's reviews, confirmed on current main. (1) In `critic.round_refusal` (.claude/skills/sdlc-studio/scripts/critic.py ~2499) replacing `for r in ([last] if last_rejects else standing)` with `for r in standing`, and `named = last if last_rejects else standing[-1]` with a standing-first choice, both survive every test module that names `round_refusal` or `fresh_admits` (546 passed); BG1962 AC13 pinned only the standing-REJECT `fresh_admits` branch. (2) BG1962's commit added seven runs of three blank lines: `test_gate.py` ~6252, `test_artifact.py` ~4209, `test_engagement_floor.py` ~2169, `test_lessons_close_ordered_item.py` ~369, `test_reconcile.py` ~6624, `test_run_state.py` ~1958, `test_sdlc_md.py` ~2011. (3) BG1962 AC18 names `_CODE_SPAN_RE` in lessons.py ~254, which no longer exists (the code now has `_FENCE_OPEN_RE` and `_INLINE_SPAN_RE`). (4) BG1918 AC2's check is pinned by `test_retitle_refs.py`, which BG1962's Affects omits.

## Steps to Reproduce

1. Apply either mutant above to .claude/skills/sdlc-studio/scripts/critic.py and run every test module that names `round_refusal` or `fresh_admits`: all pass.
2. Search the seven named test files for three consecutive blank lines.
3. `grep -n _CODE_SPAN_RE .claude/skills/sdlc-studio/scripts/lessons.py` finds nothing.
4. Compare BG1962's Affects with the file that pins BG1918 AC2.

## Proposed Fix

Add a `test_second_seat.py` (or critic test) case where the last row is a REJECT and an older standing REJECT exists from a different reviewer, asserting who is named and which reviewer a fresh admit is read for. Collapse the seven runs to two blank lines. Reword BG1962 AC18 to the current site, and add `test_retitle_refs.py` to BG1962's Affects (or record the reason it is outside).

## Acceptance Criteria

- [ ] **AC1** Given a unit whose last row is a REJECT and an older standing REJECT from another reviewer, when a third reviewer records the next round, then the refusal names the last rejecter and a fresh admit is read for that row only, and both mutants above fail the test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RoundRefusalNamingTests::test_a_last_round_reject_is_named_over_an_older_standing_one
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** Given the seven test files BG1962 touched, when scanned, then none holds three consecutive blank lines
  - **Verify:** manual search the seven named test files for three consecutive blank lines: none remain
- [ ] **AC3** Given BG1962, when AC18 and Affects are read, then AC18 names an existing code site and Affects covers the module that pins BG1918 AC2
  - **Verify:** manual read BG1962 AC18 and Affects: AC18 names a site that exists, and Affects covers test_retitle_refs.py or says why not

## Impact

A refusal naming the wrong reviewer could ship unseen, and the records point readers at code that is gone. Low.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
