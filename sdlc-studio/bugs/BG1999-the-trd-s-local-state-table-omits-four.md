# BG1999: The TRD's .local state table omits four files shipped code writes, and no test checks writer to row

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py
> **Evidence:** RV0031 TRD-3
> **Created:** 2026-12-14
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-14T22:25:33Z

## Summary

The `.local` JSON state table (trd.md:662-688) does not list `seat-parallel.jsonl` (`critic.mark_parallel`, BG1665), `review-runs/<unit>/<session>.json` (`lanes.record_review`, written by `sprint drive`, BG1696, BG1943), the repair briefs `briefs/<unit>-<seat>-seat.txt` (`lanes.REPAIR_BRIEF`, BG1753; the briefs row names only `-qa.txt` and `-qa.none`), or `seat-holds.jsonl` (critic.py, missing before the delta). `test_lean_v61_review_residue.py` checks row to writer only, so nothing caught the gap.

## Steps to Reproduce

1. `grep -n "seat-parallel\|review-runs\|seat-holds\|-seat.txt" sdlc-studio/trd.md` returns nothing.
2. Find each writer: `critic.mark_parallel`, `lanes.record_review`, `lanes.REPAIR_BRIEF` and the seat-holds writer in .claude/skills/sdlc-studio/scripts/critic.py.

## Proposed Fix

Add the four rows, widen the briefs row to name the seat repair briefs, and add a reverse check that each `.local` path constant in shipped code has a table row.

## Acceptance Criteria

- [ ] **AC1** Given the TRD's .local state table, when read, then it lists seat-parallel.jsonl, review-runs/<unit>/<session>.json, the seat repair briefs and seat-holds.jsonl
  - **Verify:** manual read the .local state table in sdlc-studio/trd.md: the four files are listed
- [ ] **AC2** Given a .local path a shipped script writes with no table row, when the residue test runs, then it fails naming the path
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py::LocalStateTableTests::test_every_local_writer_has_a_table_row
  - **Verified:** yes (2026-12-16)

## Impact

A maintainer auditing what the skill writes under .local gets an incomplete list.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-14 | sdlc-studio | Filed |
| 2026-12-16 | Claude | Affects widened at repair: the builder found the fix needs a file the grooming missed |
