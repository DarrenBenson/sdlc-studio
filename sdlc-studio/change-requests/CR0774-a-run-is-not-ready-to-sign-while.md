# CR-0774: A run is not ready to sign while compulsory checklist items are outstanding or expired: the verdict comes first, the page reads DRAFT, and sprint sign refuses without a waiver

> **Status:** In Progress
> **Decomposed-into:** EP0404
> **Priority:** P1
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/templates/reports/sprint-report.html, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:34:01Z

## Summary

Today an outstanding or expired compulsory item becomes a known issue: `sprint close` files the report and HTML, exits 0, and `sprint sign` never reads the checklist (sprint.py:12984-13110), so an operator can be shown, and can seal, a report whose closing review or tick verification never ran. The waiver machinery (`sprint_report.py`:900-913) is honoured only by the checklist. Operator ruling 2026-12-07: a report must be complete before it is presented for sign-off. Change: the report's markdown and HTML lead with a readiness verdict ('NOT READY TO SIGN: N outstanding') and mark the page DRAFT while any compulsory item is outstanding or expired and unwaived; `sprint report` shows the same verdict and says when cost or token figures were not supplied; `sprint sign` refuses, naming each item, until each is answered or waived per item (rule:sprint-checklist:<item>). Reported by a consumer (GitHub Copilot, v6.6.0, a fresh project's first sprint), triaged 2026-12-07 against main b4b339a2d (sprint.py and `sprint_report.py` differ from v6.6.0 by 19 lines, none here).

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
