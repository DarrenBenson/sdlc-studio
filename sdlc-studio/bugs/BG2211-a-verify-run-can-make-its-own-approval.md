# BG2211: A verify run can make its own approval stale where a Unicode line separator stands before a heading mark

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/verify_ac.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_verify_ac.py
> **Origin:** regression (BG2210)
> **Evidence:** the second qa review of BG2210, sdlc-studio/reviews/verdicts/BG2210/77f7003df2f6-15aa41c9.txt
> **Distinct-from:** BG2210
> **Created:** 2026-12-24
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-24T14:31:01Z

## Summary

`verify_ac.py run` writes a page back with a Unicode line separator turned into a newline. Where the separator stands just before `##` text inside the criteria, that text becomes a real heading, the criteria section then ends there, and a small change's close is refused although nobody changed the criteria. It fails safe: approving again clears it, and no page here has the shape. The same review found two unpinned halves of the section reader: that a later plain criteria heading is shown, and that the reading of a page whose fence never closes keeps its first line's indentation.

## Reach

- `.claude/skills/sdlc-studio/scripts/verify_ac.py`

## Steps to Reproduce

1. Give a small change a criterion holding a Unicode line separator (U+2028) directly before `##` and more text.
2. Record an approving review, then run `verify_ac.py run --id <id>`.
3. Close the unit: the close is refused as a change of criteria.

## Proposed Fix

Write the page back with its own line ends, and add the two missing tests.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: `verify_ac.py run` writes a page back with a Unicode line separator turned into a newline.
- [ ] **AC2** The behaviour described is corrected: `verify_ac.py run` writes a page back with a Unicode line separator turned into a newline.
- [ ] **AC3** The proposed fix lands, pinned by a test: Write the page back with its own line ends, and add the two missing tests.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-24 | sdlc-studio | Filed |
