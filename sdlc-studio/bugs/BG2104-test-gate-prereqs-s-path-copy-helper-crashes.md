# BG2104: `test_gate_prereqs`'s PATH-copy helper crashes on a PATH entry it cannot stat, so the push gate is red on a host with one

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/tests/test_gate_prereqs.py, changelog.d/BG2104.md
> **Origin:** pre-existing (BG1138)
> **Distinct-from:** BG1844, BG1900
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-20T23:09:24Z

## Summary

`HostScopeTests._path_without` walks every PATH directory and calls `entry.is_file()` on each entry. On a host whose PATH holds a symlink into a directory the user cannot traverse (agentbox01: /usr/local/bin/with-secrets -> /home/openclaw/...), `is_file()` raises PermissionError instead of returning False, so HostScope and ReleaseScope error before reaching what they test. The shipped checker (`tools/gate_prereqs.py` check, with and without --host) runs clean on the same host, so the defect is in the test fixture only.

## Reach

- `tools/tests/test_gate_prereqs.py`

## Steps to Reproduce

1. On a host whose PATH holds a symlink to a file in an untraversable directory, run `python3 -m pytest tools/tests/test_gate_prereqs.py -k 'HostScope or ReleaseScope'`.
2. Both error with PermissionError at entry.is_file().

## Proposed Fix

Skip a PATH entry whose stat raises OSError in `_path_without` (it cannot be executed by this user anyway), and add a test that builds a PATH directory holding an unreadable symlink and shows the helper skips it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The gate-prerequisite tests reach their assertions on any host whose PATH holds an entry the running user cannot stat.
  - **Verify:** pytest tools/tests/test_gate_prereqs.py
  - **Verified:** yes (2026-12-20)
- [ ] **AC2** AC2: with a PATH directory holding a symlink into a mode-000 directory, `_path_without` returns without raising and leaves that entry out; HostScope and ReleaseScope pass on agentbox01.
  - **Verify:** pytest tools/tests/test_gate_prereqs.py
  - **Verified:** yes (2026-12-20)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
