# BG1869: the review-currency carve-out excuses an added line that merely mentions a close-owned field name

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py, changelog.d/BG1869.md
> **Evidence:** Independent engineering review of BG1868 (RUN-01M9CSD6), [pre-existing], reproduced at f735ea723^ and head
> **Distinct-from:** BG1866, BG1867, BG1868
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T11:35:02Z

## Summary

gate.py `_close_owned_change_only` treats a changed line as close bookkeeping when any close-owned field name (`_CLOSE_OWNED_FIELDS`, gate.py:1329) appears anywhere in it (any(f in body ...)). So an added acceptance criterion such as '### AC2: Signed-off by legal before launch' or a line containing 'Verified:' is excused, at base and head. BG0336 fixed only the Status direction. Narrow: the line must contain the field label verbatim.

## Steps to Reproduce

Add the line '### AC2: Signed-off by legal before launch' to a story after the anchor and call gate._close_owned_change_only: it returns True.

## Proposed Fix

Match a close-owned field only as the line's field key (the blockquote '> **Field:**' form or the AC-line Verified stamp), not as a substring anywhere in the line; add a two-hunk test while there (the BG1868 review's gap).

## Acceptance Criteria

- [ ] **AC1** An added line that mentions a close-owned field name but is not that field's own line is read as review content
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::FieldKeyMatchTests
  - **Verified:** yes (2026-12-10)

## Impact

A content change phrased with a field label reaches a close unreviewed.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
