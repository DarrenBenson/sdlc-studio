# BG1867: the review-currency carve-out still excuses an AC edit when a binary or -diff attribute covers the file

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Evidence:** Independent review of BG1866 (RUN-01M9CSD6), [pre-existing], reproduced at base and head
> **Distinct-from:** BG1866
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T10:53:44Z

## Summary

After BG1866, gate.py `_close_owned_change_only` draws the diff without colour, external tool or textconv, but a binary or -diff attribute on *.md (in .git/info/attributes, core.attributesFile or a committed .gitattributes), or diff.<driver>.binary=true, makes git print only 'Binary files ... differ'. No changed line is read, the function returns True, and an edited acceptance criterion or a hand Draft-to-Done flip is excused as close bookkeeping. The BG1866 comment's claim that the diff is drawn plain whatever the repository configures is therefore untrue.

## Steps to Reproduce

In a fixture repo with a story whose AC was rewritten after the base commit, write '*.md -diff' to .git/info/attributes and call gate._close_owned_change_only: it returns True.

## Proposed Fix

Pass --text to the same git diff call and correct the comment; add a positive control that the close's own Review-to-Done stamp is still excused under each setting.

## Acceptance Criteria

- [ ] **AC1** Under a binary or -diff attribute on the file, a real AC edit is still reported as not close-owned, and the close's own Review-to-Done stamp is still excused under every git setting the tests cover
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_gate_close_owned_git_config.py::BinaryAttributeAndControlTests
  - **Verified:** yes (2026-12-09)

## Impact

A fail-open release gate on a repository whose attributes mark markdown binary.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
