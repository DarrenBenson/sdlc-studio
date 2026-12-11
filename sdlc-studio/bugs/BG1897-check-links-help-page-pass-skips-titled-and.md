# BG1897: `check_links`' help-page pass skips titled and reference-style links and does not read help subdirectories

> **Status:** Fixed
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** tools/check_links.py, tools/tests/test_check_links.py, changelog.d/
> **Severity:** Low
> **Points:** 1
> **Evidence:** BG1566 review (RUN-01M9G9F2), gap
> **Distinct-from:** BG1566

## Summary

`tools/check_links.py` `check_help_page_links` (~290) globs `help/*.md` only, so a page under a help subdirectory is never read, and matches with `_LINK_RE` (`link_refs.LINK_RE`), which takes `](path.md)` alone: a titled link `[x](a.md "t")` and a reference-style definition are skipped. The `--staged` path for the help pass and its new success wording are unpinned, and the `_LINK_RE` comment (~106) still says the skill tree is not scanned for bare links, which the help pass now does.

## Steps to Reproduce

1. Add `[x](missing.md "title")` to a help page.
2. `python3 tools/check_links.py`: it passes.

## Proposed Fix

Read help pages recursively, accept a link title and reference-style definitions (reusing `link_refs`), correct the comment, and pin the staged path and wording.

## Acceptance Criteria

- [ ] **AC1** Given a help page with a titled link or a reference-style definition to a missing file, when `check_links` runs, then it fails naming the link
  - **Verify:** pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_titled_and_reference_links_are_checked
  - **Verified:** yes (2026-12-11)
- [ ] **AC2** Given a broken link in a page under a help subdirectory, then it fails
  - **Verify:** pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_help_subdirectories_are_read
  - **Verified:** yes (2026-12-11)
- [ ] **AC3** Given --staged, the help pass reads the staged tree and prints its success wording
  - **Verify:** pytest tools/tests/test_check_links.py::HelpPageLinkTests::test_staged_help_pass_and_wording
  - **Verified:** yes (2026-12-11)

## Impact

A broken link on a help page can ship because of the form it was written in.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Created via `new` (deterministic) |
