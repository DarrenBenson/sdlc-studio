# BG2248: install.sh's header leaves out Grok Build, and US1319 still names Cursor among the harnesses

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** install.sh, sdlc-studio/stories/US1319-the-skill-md-description-and-compatibility-line-and.md, tools/tests/test_harness_matrix_doc.py, changelog.d/BG2248.md
> **Origin:** gap (US1484)
> **Evidence:** found while closing v6.9 run 1
> **Distinct-from:** BG2231
> **Created:** 2026-12-27
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-27T19:08:42Z

## Summary

US1484 took Cursor out of the supported harnesses and added Grok Build. The comment at the top of install.sh lists Claude Code, Codex, Gemini CLI, opencode and GitHub Copilot, without Grok Build. US1319's criterion still names Cursor.

## Reach

- install.sh

## Steps to Reproduce

Read line 3 of install.sh and US1319's first criterion beside the harness table in docs/harnesses.md.

## Proposed Fix

Name Grok Build in the header. Bring US1319's sentence up to date, with a dated row in its history.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The header of `install.sh` names every harness in the matrix of `docs/harnesses.md`, and none that is not there
  - **Verify:** pytest tools/tests/test_harness_matrix_doc.py::InstallHeaderTests::test_the_header_names_every_harness_in_the_matrix
  - **Verified:** yes (2026-12-28)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-27 | sdlc-studio | Filed |
| 2026-12-27 | Claude (v6.9 run 2) | Criteria written for v6.9 run 2 |
