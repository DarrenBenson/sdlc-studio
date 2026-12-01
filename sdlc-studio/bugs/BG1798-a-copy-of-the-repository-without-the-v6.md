# BG1798: A copy of the repository without the v6.5.0 tag reads the cut's annex version from the working tree, so the frozen-notes test reddens once 6.5.1 moves the version

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** tools/tests/test_lean_release_notes_v65.py, tools/tests/test_lean_release_notes_at_cut.py, changelog.d/
> **Evidence:** Push boundary gate on devserver1, 2026-12-01, commit bc6535e8e: full-suite 1 red, `tools/tests/test_lean_release_notes.py`::FrozenNotesTests::`test_filing_a_finding_reddens_no_test`; reproduced locally in 561 s
> **Created:** 2026-12-01
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8P5VR - raised during the run, 2026-12-01T01:56:42Z

## Summary

`tools/tests/test_lean_release_notes_v65.py`'s `at_cut()` reads a file at the v6.5.0 tag and, when the clone holds no such tag, falls back to the working tree as 'what the cut will tag'. That fallback was right before the cut and is wrong after it: US1359 (b3fde1200) moved `sprint_report.py`'s `EVIDENCE_SCHEMA_VERSION` to 1.2 for 6.5.1, so a tag-less copy reads 1.2 while the frozen 6.5.0 notes name version 1.1, and `test_the_widened_release_names_its_new_refusals` fails ('mutant anchor not unique: version 1.2.'). FrozenNotesTests::`test_filing_a_finding_reddens_no_test` in `tools/tests/test_lean_release_notes.py` runs that module in a plain file copy with no .git, so the full suite is red at the push boundary (devserver1, commit bc6535e8e). In this clone, and in CI (fetch-depth 0), the tag is present and the test passes.

## Steps to Reproduce

1. On main at bc6535e8e run: python3 -m pytest -q tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test
2. It fails after about 9 minutes: test_lean_release_notes_v65 ReleaseNotesTests.test_the_widened_release_names_its_new_refusals, `AssertionError: 1 != 0`, with the message "mutant anchor not unique: 'version 1.2.'"

## Proposed Fix

After the cut, `at_cut()` must not read the working tree as the cut's tree: when the tag is absent and CHANGELOG.md already carries the ## [6.5.0] section, raise unittest.SkipTest naming the missing tag; before the cut the working-tree fallback stays.

## Acceptance Criteria

### AC1: a copy without the tag, after the cut, skips rather than reads the working tree

- **Given** a plain file copy of the repository with no `.git`, whose `CHANGELOG.md` carries the `## [6.5.0]` section, and whose `sprint_report.py` names an `EVIDENCE_SCHEMA_VERSION` other than the frozen notes' version
- **When** `at_cut()` in `tools/tests/test_lean_release_notes_v65.py` is asked for a file there
- **Then** it raises `unittest.SkipTest` naming the missing `v6.5.0` tag, so `python3 -m unittest test_lean_release_notes_v65` exits 0 in that copy; and before the cut (no `## [6.5.0]` section) it still returns the working tree's file
- **Fails on:** HEAD, whose `at_cut()` returns the working tree's file after the cut, so `test_the_widened_release_names_its_new_refusals` fails with "mutant anchor not unique: 'version 1.2.'"
- **Verify:** pytest tools/tests/test_lean_release_notes_at_cut.py::AtCutTests::test_a_copy_without_the_tag_after_the_cut_skips
- **Verified:** yes (2026-12-01)
- **Caller:** `tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test`, which runs the module in such a copy at the push boundary

### AC2: with the tag, the cut's own tree is read

- **Given** this clone, which holds the `v6.5.0` tag, and a working tree whose `sprint_report.py` names version 1.2
- **When** `at_cut(".claude/skills/sdlc-studio/scripts/sprint_report.py")` runs
- **Then** it returns the tagged file, naming version 1.1, not the working tree's
- **Fails on:** a fix that skips whenever the working tree differs, or that always reads the working tree
- **Verify:** pytest tools/tests/test_lean_release_notes_at_cut.py::AtCutTests::test_with_the_tag_the_cut_tree_is_read
- **Verified:** yes (2026-12-01)
- **Caller:** every test in `test_lean_release_notes_v65.py` that reads the cut's tree

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-01 | sdlc-studio | Filed |
