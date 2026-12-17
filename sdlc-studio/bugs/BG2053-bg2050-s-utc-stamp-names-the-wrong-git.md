# BG2053: BG2050's `_utc_stamp` names the wrong git version and leaves two branches unpinned

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py, changelog.d/BG2053.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** regression (BG2050)
> **Evidence:** RUN-01M9Y2N9, BG2050 verdicts 2e5c95dc9302 and de462b96f54e
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T12:44:11Z

## Summary

gate.py `_utc_stamp` says git before 2.44 prints a UTC date as +00:00; the change is git 2.45's (RelNotes 2.45.0, iso-strict UTC as Z), so the docstring is FALSE for 2.44. Its local datetime import carries the comment 'as elsewhere in this module', also false (gate.py imports both names at module level). The unparseable-text and naive-datetime branches survive mutation. Raised by BG2050's QA and product reviews.

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py

## Steps to Reproduce

Read gate.py `_utc_stamp`; mutate `return when` to return an empty string: all stamp tests stay green.

## Proposed Fix

Name git 2.45 in the docstring and changelog, drop the redundant local import, pin the unparseable branch and delete or pin the naive branch.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every sentence in `_utc_stamp`'s docstring is true and every branch it describes is pinned.
  - **Verify:** manual read gate.py _utc_stamp and confirm its docstring names git 2.45 and its datetime import is not repeated locally
- [ ] **AC2** The behaviour described is corrected: gate.py `_utc_stamp` says git before 2.44 prints a UTC date as +00:00; the change is git 2.45's (RelNotes 2.45.0, iso-strict UTC as Z), so the docstring is...
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_an_unparseable_stamp_text_is_returned_unchanged
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read gate.py `_utc_stamp`; mutate `return when` to return an empty string: all stamp tests stay green.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_an_unparseable_stamp_text_is_returned_unchanged
- [ ] **AC4** The proposed fix lands, pinned by a test: Name git 2.45 in the docstring and changelog, drop the redundant local import, pin the unparseable branch and delete or pin the naive branch.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_review_current_sign_stamp.py::ReviewCurrentSignStampTests::test_an_unparseable_stamp_text_is_returned_unchanged

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
