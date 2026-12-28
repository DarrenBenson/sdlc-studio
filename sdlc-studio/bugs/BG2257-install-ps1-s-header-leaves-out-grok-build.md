# BG2257: install.ps1's header leaves out Grok Build

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** install.ps1, tools/tests/test_install_headers.py, changelog.d/BG2257.md
> **Origin:** gap (BG2248)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:38Z

## Summary

The Windows installer's header lists the supported agents without Grok Build, as install.sh's did.

## Reach

- install.ps1
- `tools/tests/test_install_headers.py`

## Steps to Reproduce

Read the comment header of install.ps1 beside its target list.

## Proposed Fix

Name every target the script installs to, checked by the test that checks install.sh.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The header of each installer names every agent that installer can install for
  - **Verify:** pytest tools/tests/test_install_headers.py

## Impact

Low: no work is lost and no check passes that should not.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
