# BG2284: The scanner lane's log folder is on neither list of what the scripts write

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/trd.md, .claude/skills/sdlc-studio/scripts/tests/test_confinement.py
> **Origin:** regression (US1409)
> **Evidence:** the push gate on 32afaefc2, 2026-12-30
> **Created:** 2026-12-30
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MB1EKV - raised during the run, 2026-12-30T15:42:19Z

## Summary

US1409 added `lib/scanners.py`, which keeps scanner output under `sdlc-studio/.local/scanners/` with a `.gitignore` of its own. The TRD's `.local` section does not name that folder, and the sweep of truncating writes does not list the `.gitignore` one, so five tests of the full suite fail at the push gate. The lane itself behaves as specified.

## Reach

- sdlc-studio/trd.md
- `.claude/skills/sdlc-studio/scripts/tests/test_confinement.py`

## Steps to Reproduce

Run `tools/remote-gate.sh push --commit 32afaefc2 --boundary push`, or the two test files below. Five tests fail, each naming `scanners.py`.

## Proposed Fix

Name the folder's files in the TRD's list of what the row checks cannot read, and list the `.gitignore` write with its kind.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every file the scanner lane writes under `.local` is named in the TRD's `.local` section, and each truncating write it makes is listed with its kind
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py::LocalStateTableTests
  - **Verified:** yes (2026-12-30)
- [ ] **AC2** The TRD's `.local` section names every path the scanner lane writes or spells, and the row checks still pass
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_v61_review_residue.py::LocalStateTableTests::test_every_local_writer_has_a_table_row
  - **Verified:** yes (2026-12-30)
- [ ] **AC3** The sweep of truncating writes lists the scanner folder's `.gitignore` write with its kind, and every other listed site still stands
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_confinement.py::SharedFileWriteSweepTests::test_no_tracked_workspace_file_is_rewritten_with_write_text
  - **Verified:** yes (2026-12-30)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-30 | sdlc-studio | Filed |
