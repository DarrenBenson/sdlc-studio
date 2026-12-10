# BG1876: fourteen stories describe Abena Osei as running the skill's sprints, where her card says she reads the record and signs the runs

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/stories/US1354-a-review-finding-can-be-tagged-gap-a.md, sdlc-studio/stories/US1355-an-approve-whose-only-findings-are-gap-holds.md, sdlc-studio/stories/US1356-the-shipped-seat-cards-say-what-blocks-and.md, sdlc-studio/stories/US1357-a-re-review-brief-judges-the-repair-the.md, sdlc-studio/stories/US1358-a-high-risk-unit-s-second-seat-is.md, sdlc-studio/stories/US1359-the-sprint-report-shows-what-the-review-spend.md, sdlc-studio/stories/US1360-cut-v6-5-1.md, sdlc-studio/stories/US1361-builders-and-repair-agents-keep-their-prompt-cache.md, sdlc-studio/stories/US1362-an-irreversible-action-waits-for-the-operator-on.md, sdlc-studio/stories/US1363-an-approve-whose-only-findings-are-gap-s.md, sdlc-studio/stories/US1364-this-repository-reviews-at-the-shipped-v6-4.md, sdlc-studio/stories/US1365-a-review-brief-replays-the-author-s-recorded.md, sdlc-studio/stories/US1375-cut-v6-6-0.md, sdlc-studio/stories/US1437-cut-v6-6-1.md
> **Evidence:** RV0030 (v6.6.1 release review) PERSONA-5
> **Created:** 2026-12-10
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-10T12:05:13Z

## Summary

US1437 and thirteen earlier stories open 'As Abena Osei, head of engineering in an audited organisation who runs the skill's sprints'. Her persona card says she is seldom at the CLI now, reads the committed record and the sprint reports, and signs the runs. The stories put her in the operator's seat the card takes her out of. RV0030 PERSONA-5, pre-existing.

## Steps to Reproduce

grep "runs the skill's sprints" sdlc-studio/stories/*.md, then read sdlc-studio/personas/abena-osei-head-of-engineering.md's Proficiency and Usage lines.

## Proposed Fix

Correct each story's As-line to describe her as the card does (she reads the committed record and signs the runs), changing nothing else in those stories.

## Acceptance Criteria

- [ ] **AC1** No story describes Abena Osei as running the skill's sprints
  - **Verify:** shell ! grep -l "runs the skill's sprints" sdlc-studio/stories/*.md
  - **Verified:** yes (2026-12-10)

## Impact

Stories written against a misread persona; a later story copying the line inherits it.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-10 | sdlc-studio | Filed |
