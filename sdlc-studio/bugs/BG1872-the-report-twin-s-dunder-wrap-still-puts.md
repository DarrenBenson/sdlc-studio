# BG1872: the report twin's dunder wrap still puts backticks inside a typed mailto or ftp autolink

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_md_dunder.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG1872.md
> **Evidence:** BG1870 round-two QA review (RUN-01M9CSD6 follow-up), advisory [new] note
> **Distinct-from:** BG1870
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T11:40:42Z

## Summary

BG1870 made `sprint_report`'s Markdown twin wrap a bare double-underscore name in a code span, skipping code spans and http(s) autolinks. A cell that already carries a typed autolink of another scheme, such as a mailto address whose local part holds a dunder or an ftp address to an `__init__.py` path, is not skipped, so the wrap inserts backticks inside the angle brackets and breaks the link target. No committed report holds one.

## Steps to Reproduce

Call `sprint_report._md_dunders` on an ftp autolink to an `__init__.py` path: it returns the address with backticks around `__init__.py` inside the angle brackets.

## Proposed Fix

Skip any CommonMark autolink (<scheme:...> with a URI scheme) as the http(s) autolink is skipped, and pin an ftp and a mailto case.

## Acceptance Criteria

- [ ] **AC1** A dunder inside a typed autolink of any URI scheme is left as it is in the Markdown twin
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_md_dunder.py::AnyAutolinkSchemeTests
  - **Verified:** yes (2026-12-10)

## Impact

A report whose record carries such an address would commit a twin with a broken link; markdownlint does not flag it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
