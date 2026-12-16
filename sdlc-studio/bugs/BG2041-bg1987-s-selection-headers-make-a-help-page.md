# BG2041: BG1987's selection headers make a help page that no test reads select a test module, so `test_precommit_selection` is red

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_bug_reach.py, .claude/skills/sdlc-studio/scripts/tests/test_command_examples.py, .claude/skills/sdlc-studio/scripts/tests/test_cr0787_docs.py, tools/tests/test_precommit_selection.py
> **Origin:** regression (BG1987)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T07:28:28Z

## Summary

BG1987 (294865a10) added `# test-selection: reaches` headers to `test_bug_reach.py`, `test_command_examples.py` and `test_cr0787_docs.py`. Since then `tools/tests/test_precommit_selection.py`::SkipTests::`test_a_help_doc_no_test_reads_skips` fails: `_selects('.claude/skills/sdlc-studio/help/cr.md')` is now True, so a commit touching a help page no test reads no longer skips the unit suites.

## Reach

- the reaches headers in `test_bug_reach.py`, `test_command_examples.py` and `test_cr0787_docs.py`
- `tools/tests/test_precommit_selection.py` SkipTests

## Steps to Reproduce

pytest tools/tests/test_precommit_selection.py::SkipTests::test_a_help_doc_no_test_reads_skips on main after 294865a10

## Proposed Fix

Narrow the headers BG1987 added so help/cr.md selects nothing, or move the skip test's example to a page that truly has no reader, whichever matches what the modules actually read

## Acceptance Criteria

- [ ] **AC1 (invariant)** A help page no test reads selects no test module
  - **Verify:** pytest tools/tests/test_precommit_selection.py
  - **Verified:** yes (2026-12-16)
- [ ] **AC2** The named test passes on main
  - **Verify:** pytest tools/tests/test_precommit_selection.py
  - **Verified:** yes (2026-12-16)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
