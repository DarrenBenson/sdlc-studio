# BG1858: `scripts/hooks/close_guard.py` is tracked 100644 and the executable-bit test skips hooks/

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/hooks/close_guard.py, .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py, .claude/skills/sdlc-studio/scripts/tests/test_close_guard.py
> **Evidence:** QA review of BG1064 (RUN-01M9CSD6), advisory [gap]
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9CSD6 - raised during the run, 2026-12-09T08:52:20Z

## Summary

BG1064's test checks only top-level scripts, so `scripts/hooks/close_guard.py`, which carries a shebang, is still tracked 100644.

## Steps to Reproduce

git ls-files -s .claude/skills/sdlc-studio/scripts/hooks/close_guard.py shows 100644.

## Proposed Fix

Track `close_guard.py` 100755 and extend `test_scripts_executable` to every script under hooks/ that carries a shebang.

## Acceptance Criteria

- [ ] **AC1** Every script under scripts/hooks/ that carries a shebang is tracked 100755, and a test fails when one is not
  - **Verify:** shell git ls-files -s .claude/skills/sdlc-studio/scripts/hooks/close_guard.py | grep -q ^100755 && python3 -m pytest -q .claude/skills/sdlc-studio/scripts/tests/test_scripts_executable.py
  - **Verified:** yes (2026-12-09)

## Impact

A consuming project that runs the hook directly gets a permission error.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
