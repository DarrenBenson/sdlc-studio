# BG2064: help/status.md still shows the old four-pillar Visual Dashboard example and a Code table that status.py dashboard no longer prints

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py, changelog.d/BG2064.md
> **Origin:** gap (US1449)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Distinct-from:** BG1898
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:05Z

## Summary

US1449 made status.py dashboard print the Visual Dashboard from the values pillars computes, with CODE saying lint, type-check and coverage are run live. help/status.md still carries the old example (a 'Lint: Passing' verdict, a TODO count, 'four pillars') and a Code (TRD Status) table of Lint/TODO/coverage metrics, so the page and the tool disagree.

## Reach

- .claude/skills/sdlc-studio/help/status.md
- .claude/skills/sdlc-studio/scripts/status.py dashboard

## Steps to Reproduce

1. Read help/status.md '## Visual Dashboard' (line 77) and '### Code (TRD Status)' (line 138).
2. Run `python3 .claude/skills/sdlc-studio/scripts/status.py dashboard`.
3. The page example prints a lint verdict and a TODO count; the tool prints neither.

## Proposed Fix

Replace the example with the layout `render_dashboard` prints, reword the Code section to say lint, type-check and coverage are run live, and pin the example's section headings to the tool's.

## Acceptance Criteria

- [ ] **AC1 (invariant)** help/status.md shows only figures and sections that `status.py dashboard` prints.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::HelpPageTests
- [ ] **AC2** Given help/status.md, when its Visual Dashboard example and Code table are read, then neither shows a lint verdict, TODO count or coverage figure that `status.py dashboard` does not print, and the example's section headings equal the tool's
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::HelpPageTests::test_help_example_matches_the_dashboard_sections

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
