# BG1878: `test_census.py`'s docstring gives its attribution order as marker, affects, name, reference, but the code checks the name before the declaring unit

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/test_census.py, tools/tests/test_test_census.py, sdlc-studio/tsd.md
> **Evidence:** BG1874 QA review (RUN-01M9FYJY), pre-existing finding
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9FYJY - raised during the run, 2026-12-10T12:33:49Z

## Summary

`tools/test_census.py`'s module docstring says attribution runs in four passes, declared first and derived after: marker, then affects (a unit's Affects naming the file beside one script), then name, then reference. The code in its attribution function checks the marker, then the file-name match, then the declaring unit's Affects, then the mention count. A module whose name matches one script and whose declaring unit names another is attributed by name, against what the docstring promises. Found by the BG1874 QA review, which caught the TSD copying the docstring's order.

## Steps to Reproduce

Read tools/test_census.py's docstring (the 'Attribution is in FOUR passes' list) and then its attribution function: `by_name` is returned before `_declared_by_affects` is consulted.

## Proposed Fix

Decide which order is intended. If declared-before-derived is the rule, move the Affects pass ahead of the name match and pin it with a test where the two disagree. Otherwise correct the docstring and the TSD paragraph that quotes it.

## Acceptance Criteria

- [ ] **AC1** `test_census.py`'s docstring, its attribution code and the TSD give the same attribution order, and a test pins the order where the name match and the declaring unit disagree
  - **Verify:** pytest tools/tests/test_test_census.py
  - **Verified:** yes (2026-12-11)

## Impact

A reader, or the TSD, is told the wrong precedence. A test module's owner can differ from the one the documented rule gives.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
