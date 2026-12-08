# US1433: The sprint report leads with one readiness verdict, and its HTML page reads DRAFT while the run is not ready to sign

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0774
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, changelog.d/US1433.md, .claude/skills/sdlc-studio/scripts/sprint.py
> **Epic:** EP0404
> **Points:** 3
> **Persona:** Abena Osei

## User Story

**As a** Abena Osei
**I want** the sprint report to say first, in one line, whether the run is ready to sign, and its HTML page to read DRAFT until it is
**So that** I am never shown an incomplete report as one to sign, and the verdict `sprint sign` holds is the one I read (CR0774, D0703)

## Acceptance Criteria

### AC1: One readiness verdict leads the report, counting every unwaived outstanding or expired item

- **Given** a checklist holding one NOT RUN compulsory stage, one UNANSWERED compulsory item, one EXPIRED item and one not-measured row, none waived
- **When** `sprint_report.readiness(ck)` is read and the report is rendered to markdown (the render `sprint report` prints and the close files)
- **Then** the verdict is not ready and names the three item ids; the report's first line after its title reads `NOT READY TO SIGN: 3 item(s): <ids>` and names the waiver command; the checklist section says each item holds the sign and no longer says the close refuses; and with a checklist waiver recorded for each item the line reads `READY TO SIGN` and no other row changes. One function computes the verdict, so US1434's sign reads the same one. A row the run gives nothing to measure (`not measured`: no priced history to forecast from, no CI remote, no release cut) is listed in the appendix and never counted, so a project without them can still reach READY. Fails on: an EXPIRED item left out of the count; a waived item still counted; a not-measured row counted; the verdict anywhere but first.
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReadinessVerdictTests::test_verdict_leads_the_report_and_counts_every_unwaived_item
- **Verified:** yes (2026-12-08)

### AC2: The HTML page reads DRAFT until the run is ready to sign

- **Given** the same not-ready report, and a ready one with each item waived
- **When** `sprint_report.render_html` renders each
- **Then** the not-ready page's `<title>` begins `DRAFT - not ready to sign`, and a banner before the goal carries the verdict line and each item id, drawn from a template repeat section in `templates/reports/sprint-report.html` (as the invalidation banner is) rather than markup built in Python; the ready page carries neither. Fails on: a DRAFT mark left on a ready page; a not-ready page with no banner.
- **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py::ReadinessVerdictTests::test_html_page_reads_draft_until_ready
- **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-07 | orchestrator | Groomed from CR0774 under D0703 |
