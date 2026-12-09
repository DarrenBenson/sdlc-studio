# BG1845: US1429's unconverged `repo_records` change sits on main and would ship in v6.6.1, with its and BG1829's changelog fragments

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** conftest.py, pytest.ini, .github/workflows/lint.yml, tools/tests/test_repo_records_marker.py, .claude/skills/sdlc-studio/scripts/gate.py, .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py, sdlc-studio/tsd.md, changelog.d/US1429.md, changelog.d/BG1829.md
> **Distinct-from:** BG1834, BG1835
> **Created:** 2026-12-08
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-08T23:26:42Z

## Summary

US1429 (mark this repository's own backlog-record tests `repo_records`, run them weekly and leave them off the push) was carried at the review cap after two REJECTs (BG1834), yet its two commits 16eefe9ba and c66fa65e0 are on main. The QA goal seat noted that the change takes about 142 tests off push CI. Its fragment changelog.d/US1429.md, and BG1829's changelog.d/BG1829.md (BG1829 also carried at the cap, BG1835), would put both into the v6.6.1 notes as shipped work. Operator ruling 2026-12-08: revert US1429's change on main and drop both fragments, so v6.6.1 ships neither; BG1834 and BG1835 keep tracking the work.

## Steps to Reproduce

1. On main, `git log --oneline -- conftest.py pytest.ini` shows 16eefe9ba and c66fa65e0 (US1429).
2. `ls changelog.d/US1429.md changelog.d/BG1829.md` lists both fragments.
3. A release cut from main would ship the repo_records marker and both fragments.

## Proposed Fix

Revert 16eefe9ba and c66fa65e0 (conftest.py, pytest.ini, gate.py `run_tests_plan`, lint.yml, `tools/tests/test_repo_records_marker.py`, `test_lean_test_selection.py`, tsd.md) and delete changelog.d/BG1829.md. BG1829's code stays; only its fragment goes. No later commit touches those files, so the revert is clean.

## Acceptance Criteria

- [ ] **AC1** US1429's `repo_records` marker, its sweep test and its push exclusion are gone from main, restoring the plan's pre-US1429 commands
  - **Verify:** shell test ! -e tools/tests/test_repo_records_marker.py && ! grep -q repo_records conftest.py pytest.ini .github/workflows/lint.yml .claude/skills/sdlc-studio/scripts/gate.py
  - **Verified:** yes (2026-12-09)
- [ ] **AC2** Neither US1429 nor BG1829 has a changelog.d fragment, so v6.6.1's notes claim neither
  - **Verify:** shell test ! -e changelog.d/US1429.md && test ! -e changelog.d/BG1829.md
  - **Verified:** yes (2026-12-09)

## Impact

Without it v6.6.1 ships a change no reviewer approved, and release notes that claim two units the run carried undelivered.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-08 | sdlc-studio | Filed |
