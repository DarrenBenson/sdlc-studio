# BG1920: `check_links` reads a definition from the raw line unpinned and still skips angle-bracket and escaped-quote titled links

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** tools/check_links.py, tools/tests/test_check_links.py, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1897 review. `tools/check_links.py` `check_help_page_links` reads a reference definition from the raw line (`raw_lines[i - 1]`) so a label in a code span is not dropped, but no test fails when it reads the blanked line instead. The test docstring says the pass reads "every form", yet `_TITLED_LINK_RE` still skips angle-bracket targets and titles with escaped quotes.

## Steps to Reproduce

1. Put `[`x`]: gone.md` in a help page. 2. Swap the raw line for the blanked line in the pass: no test fails. 3. Link `](<gone.md> "t")`: it is not checked.

## Proposed Fix

Pin the raw-line read with a code-span-label case, read the angle-bracket and escaped-quote forms (or narrow the docstring to the forms read), and name each in a test.

## Acceptance Criteria

- [ ] **AC1** A definition whose label holds a code span is checked, and a test fails if the definition is read from the blanked line
  - **Verify:** pytest tools/tests/test_check_links.py::HelpPassFormsTests::test_a_code_span_label_definition_is_checked
  - **Verified:** yes (2026-12-12)
- [ ] **AC2** An angle-bracket target and an escaped-quote titled link are checked, or the test docstring names only the forms read
  - **Verify:** pytest tools/tests/test_check_links.py::HelpPassFormsTests::test_angle_bracket_and_escaped_quote_links_are_checked
  - **Verified:** yes (2026-12-12)

## Impact

A broken help-page link in an unread form passes the link check.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
