# BG2123: US1482 renamed Cursor to Grok Build in README's 6.3 cost paragraph, which names the meters the report reads

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** README.md,changelog.d/BG2123.md
> **Origin:** regression (US1482 (3400202b5))
> **Evidence:** devserver1 push gate on 4a227e009, 2026-12-22: full-suite 2 red.
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-22T03:35:04Z

## Summary

3400202b5 replaced Cursor with Grok Build in two README places. The harness sentence was the intended change; the 6.3 cost paragraph lists the harness stores the token meter reads (`token_meters.HARNESSES`: claude, cursor, copilot, opencode, codex), and the meter reads no Grok Build store, so the paragraph now names a meter that does not exist and drops one that does. `test_lean_docs_v63` fails on it, and `test_lean_release_notes` fails with it, so the push gate refused 4a227e009.

## Reach

- README.md

## Steps to Reproduce

Run `pytest tools/tests/test_lean_docs_v63.py::DocsV63Tests::test_the_public_pages_name_what_63_adds`: README's 6.3 paragraph does not name Cursor.

## Proposed Fix

Restore 'OpenCode or Cursor' in the 6.3 cost paragraph; keep the harness sentence as US1482 left it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** README's 6.3 cost paragraph names exactly the harnesses the token meter reads, and the README's harness sentence still names Grok Build as US1482 left it.
  - **Verify:** pytest tools/tests/test_lean_docs_v63.py::DocsV63Tests::test_the_public_pages_name_what_63_adds
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** Filing a finding turns no tools test red.
  - **Verify:** pytest tools/tests/test_lean_release_notes.py::FrozenNotesTests::test_filing_a_finding_reddens_no_test
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
