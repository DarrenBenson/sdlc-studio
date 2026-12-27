# CR-0775: sprint plan refuses a repository with no commit, whose empty base ref makes tick verification unanswerable, and an unreviewed Sprint Goal unless told to skip

> **Status:** Proposed
> **Supersedes:** CR0776
> **Priority:** P2
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/run_state.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_run_state.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:34:09Z

## Summary

`sprint plan --write` in a repository with no commit records `base_ref` '' (`run_state.py`:2586) and only advises; the close's tick verification then reads NOT RUN 'no base ref' and cannot be answered after the fact (`sprint_report.py`:1521-1527). A Sprint Goal no seat reviewed is advised at plan (sprint.py:13860-13862) and EXPIRES at close. Both are unrecoverable once the run opens, so plan is the only place to stop them. Reported by a consumer (GitHub Copilot, v6.6.0, a fresh project's first sprint), triaged 2026-12-07 against main b4b339a2d (sprint.py and `sprint_report.py` differ from v6.6.0 by 19 lines, none here).

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
