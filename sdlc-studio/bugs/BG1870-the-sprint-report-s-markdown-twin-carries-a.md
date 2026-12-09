# BG1870: the sprint report's Markdown twin carries a bare double-underscore name, so the close's paperwork cannot be committed

> **Status:** Open
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_md_dunder.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, CHANGELOG.md
> **Evidence:** RUN-01M9CSD6 close: RPT0054's twin row for BG1862 failed MD050 and lint-style at commit; the hand-corrected page read INVALID under `sprint_report` check
> **Created:** 2026-12-09
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-09T12:06:46Z

## Summary

`sprint_report.render_markdown` fills each row cell verbatim, so a batch reason naming a Python dunder (RUN-01M9CSD6's BG1862 row: 'after the `__main__` guard') reaches the committed twin bare. markdownlint reads the pair as strong emphasis (MD050) and the style lane refuses a bare double-underscore pair, so the commit carrying the close is blocked, and the page cannot be hand-corrected because `sprint_report` check refuses an edited twin.

## Steps to Reproduce

Close a run whose batch holds a unit added with a reason containing `__main__`, then commit the report twin: the markdown and style lanes fail on the unit-outcome row.

## Proposed Fix

In the Markdown rendering only, wrap a bare double-underscore name in a cell in a code span, leaving one already inside backticks as it is; then re-derive the twin from its JSON.

## Acceptance Criteria

- [ ] **AC1** A row cell holding a bare double-underscore name renders it inside a code span in the Markdown twin, and leaves one already in a code span unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_md_dunder.py

## Impact

A run whose record names a dunder cannot land its close without hand-editing a sealed page, which the report check refuses.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-09 | sdlc-studio | Filed |
