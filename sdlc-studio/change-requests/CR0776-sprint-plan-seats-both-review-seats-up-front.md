# CR-0776: sprint plan seats both review seats up front and flags planning-tier units and unowned seams in the batch

> **Status:** Superseded
> **Closed reason:** Merged under the backlog ruling of 27/12/2026 (D0775)
> **Superseded by:** CR0775
> **Priority:** P3
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:34:16Z

## Summary

A consumer found three things only at close: a round needs two review seats, planning-tier stories cannot reach Done until `artifact.py promote --to full` (transition.py:828-840, by design), and seams no unit owns. Plan could say each before the run starts. Reported by a consumer (GitHub Copilot, v6.6.0, a fresh project's first sprint), triaged 2026-12-07 against main b4b339a2d (sprint.py and `sprint_report.py` differ from v6.6.0 by 19 lines, none here).

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
