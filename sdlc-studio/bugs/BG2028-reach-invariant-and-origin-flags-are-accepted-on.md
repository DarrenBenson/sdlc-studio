# BG2028: Reach, invariant and origin flags are accepted on a CR and silently dropped

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/artifact.py, .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, changelog.d/BG2028.md, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_artifact.py
> **Origin:** gap (US1446)
> **Evidence:** RV0032 CODE-1 (`file_finding.py` and artifact.py unchanged since 7b6f98cf1)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:26:25Z

## Summary

`file_finding.py` file --type cr with --reach, --invariant, --origin and --origin-source files the CR with none of the four. artifact.py new --type cr with the same flags writes a ## Reach section on the CR but drops the invariant and origin. The codebase refuses unread keys elsewhere (`BATCH_ITEM_KEYS`, `_MUST_LAND`).

## Reach

- `.claude/skills/sdlc-studio/scripts/file_finding.py` `cmd_file`
- .claude/skills/sdlc-studio/scripts/artifact.py `cmd_new`
- .claude/skills/sdlc-studio/scripts/artifact.py batch

## Steps to Reproduce

1. In a scratch project, file_finding.py file --type cr --title x --summary y --reach src/a.py --invariant "x rule" --origin gap --origin-source US1: the CR has no Reach, Origin or rule.
2. artifact.py new --type cr --title x --reach src/b.py --invariant "rule here" --origin gap --origin-source US1: a Reach section is written, the rest dropped.

## Proposed Fix

Refuse the four bug-only fields on any type but bug in both creators, before any id is reserved, as an unknown key is refused.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every creator either writes a field it is given or refuses it; none drops a bug-only field silently
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_bug_only_fields_are_refused_on_other_types
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** `file_finding.py` file and artifact.py new refuse --reach, --invariant, --origin and --origin-source on a non-bug type and write nothing
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py::test_bug_only_fields_are_refused_on_other_types
  - **Verified:** yes (2026-12-16)

## Impact

A filer who passes them believes they were recorded; a CR may carry a stray Reach section.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
| 2026-12-15 | Claude | Groomed for D0732's run 1: each criterion carries an executable Verify line naming the test the fix adds |
