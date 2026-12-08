# BG1830: The sprint report shows a ULID unit's id in its normalised key spelling in the unit tables

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/BG1830.md
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:04:10Z

## Summary

`sprint_report` keys units by `sdlc_md.norm_id` (`sprint_report.py`:160, :295, :1082-1085) and prints that key, so a v3 project's Estimates and Delivered tables read `US01M9830C` while the same report's close-gap rows read `US-01M9830C`, the artefact's own id. The same class as BG1821 and BG1823, a different writer. Seen in a consumer's RUN-01M989VK HTML report. Reported by a consumer on GitHub Copilot CLI (v6.6.0; the meter, `run_state` token paths and retro capture are unchanged on main), triaged 2026-12-07 at main b4b339a2d by execution in a fixture.

## Steps to Reproduce

Close a run over ULID-id stories in a schema v3 project and render the report: the unit rows show the id without its dash.

## Proposed Fix

Display the unit's own id (as the file spells it) and keep `norm_id` for matching only.

## Acceptance Criteria

- [ ] **AC1** Given a schema v3 run whose batch holds ULID-id stories, when the report is rendered to markdown and HTML, then every unit row shows each id with its dash as its file spells it, and a sequential-id run's rows are unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::UlidUnitDisplayIdTests::test_unit_rows_show_the_id_as_the_file_spells_it
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
