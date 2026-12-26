# BG2231: The installer's auto setting does not find Grok Build, and the install pages still call it Cursor

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** install.sh, install.ps1, llms.txt, docs/INSTALL.md, docs/enterprise.md, README.md, tools/tests/test_install_copilot_global.py, changelog.d/BG2231.md, tools/tests/test_lean_docs_v63.py
> **Origin:** gap (US1482)
> **Escaped:** yes
> **Shipped-in:** v6.8.0
> **Escaped-via:** US1482
> **Evidence:** run against tag v6.8.0, 2026-12-25, after the release
> **Distinct-from:** BG2123
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-25T22:13:14Z

## Summary

With `cursor` on PATH, `install.sh --target auto` picks the `agents` target. With only `grok` it does not: it picks `claude` alone where Claude Code is present, and ends "No installable targets resolved" where it is not. `install.ps1` tests for the same names. Grok Build's own page, <https://docs.grok.com/build/overview.md>, names the command `grok`. README's harness table and `docs/harnesses.md` say Grok Build. `llms.txt`, `docs/INSTALL.md`, `docs/enterprise.md` and the installers' own messages still say Cursor.

## Reach

- install.sh
- install.ps1

## Steps to Reproduce

1. Put an executable named `grok` in an empty folder, and run `install.sh --target auto --dry-run` with that folder on PATH and an empty HOME.
2. The targets do not include `agents`. Rename it `cursor` and they do.

## Proposed Fix

First check which skills folders Grok Build reads. Then detect `grok` in both installers and name Grok Build in the install pages. Keep "Cursor" where a page names the token meter or `--harness cursor` (BG2123).

## Root Cause

US1482 renamed Cursor to Grok Build in the harness table and `docs/harnesses.md`, and its criteria named those pages alone. Nothing asked where else the old name was in use, so the installers kept looking for the old command and the install pages kept the old name. A search of the shipped files for the name being retired, and an installer run with only `grok` on PATH, would have caught it.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On both installers, `auto` picks the `agents` target on a host whose only sign of a harness it serves is a `grok` command
  - **Verify:** pytest tools/tests/test_install_copilot_global.py::GrokBuildDetectionTests::test_auto_finds_grok_build_by_its_command
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** The install pages name Grok Build where they mean the harness, and keep Cursor where they name the token meter or `--harness cursor`
  - **Verify:** pytest tools/tests/test_install_copilot_global.py::GrokBuildDetectionTests::test_the_install_pages_name_grok_build_and_keep_the_meters_cursor
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
