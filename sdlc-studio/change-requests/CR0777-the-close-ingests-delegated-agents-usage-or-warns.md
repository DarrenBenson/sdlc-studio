# CR-0777: The close ingests delegated agents' usage, or warns that it is missing, instead of needing --delegated flags on retro accuracy

> **Status:** Proposed
> **Priority:** P3
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:34:24Z

## Summary

Delegated tokens and minutes count only when passed to `retro.py accuracy` as --delegated-* flags; on a closed run that means reopening it, and nothing at close says the figure is missing. Harnesses with no readable transcript (Copilot) need the warning most. Reported by a consumer (GitHub Copilot, v6.6.0, a fresh project's first sprint), triaged 2026-12-07 against main b4b339a2d (sprint.py and `sprint_report.py` differ from v6.6.0 by 19 lines, none here).

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
