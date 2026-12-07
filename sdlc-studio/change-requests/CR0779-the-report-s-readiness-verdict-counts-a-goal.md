# CR-0779: The report's readiness verdict counts a goal panel left unanswered beside the author's goal verdict

> **Status:** In Progress
> **Decomposed-into:** EP0405
> **Priority:** P2
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
> **Date:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T14:04:13Z

## Summary

A consumer's report stamps 'Judged achieved' at the top while its appendix shows the goal panel UNANSWERED with all three seats silent and says 'The close refuses on none of them'. The checklist's goal-judged stage is satisfied by the author's `--goal-verdict` alone, so CR0774's readiness verdict (US1433) would still read READY. An unanswered goal panel should count against readiness, or be waived per item like the rest. Reported by a consumer on GitHub Copilot CLI (v6.6.0; the meter, `run_state` token paths and retro capture are unchanged on main), triaged 2026-12-07 at main b4b339a2d by execution in a fixture.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Raised |
