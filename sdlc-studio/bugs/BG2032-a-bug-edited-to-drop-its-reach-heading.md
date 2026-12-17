# BG2032: A bug edited to drop its Reach heading and invariant label escapes all three bug rules with no record

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py, changelog.d/BG2032.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py
> **Origin:** gap (BG2013)
> **Evidence:** RV0032 DELTA-1 (delta review of BG2013, validate.py `written_under_reach_rule` and `_under_reach_rule`)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9WQJZ - raised during the run, 2026-12-15T11:34:38Z

## Summary

Since BG2013 the bug reach, invariant and origin rules in validate.py judge a bug by its shape (a `## Reach` heading or an `(invariant)` criterion). A bug filed with the current writer and then hand-edited to remove both markers and its Origin line validates clean, so the edit that removes the record also removes the check.

## Reach

- .claude/skills/sdlc-studio/scripts/validate.py `written_under_reach_rule`
- .claude/skills/sdlc-studio/scripts/validate.py `_under_reach_rule`
- .claude/skills/sdlc-studio/reference-upgrade.md bug reach rule paragraph

## Steps to Reproduce

1. In a scratch project file a bug with file_finding.py file.
2. Delete its `## Reach` heading and section, the `(invariant)` label on AC1 and the Origin line.
3. Run validate.py check: checked=2 errors=0.

## Proposed Fix

Mark a bug written by the current writer with a field the rules key on (or record the writer version), so removing the markers is reported; keep pre-upgrade bugs exempt as BG2013 does.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A bug written by the current writer stays judged by the reach, invariant and origin rules whatever is later removed from its body
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged
- [ ] **AC2** A current-writer bug with its Reach heading, invariant label and Origin line removed is reported by validate.py check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged

## Impact

A bug can lose its reach, invariant and origin by hand edit with no validate error, so the whole-defect record is not enforced once a bug exists.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
