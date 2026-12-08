# BG1826: retro accuracy --write on a closed run replaces the retro's stated priced cost with 'not stated'

> **Status:** Fixed
> **Severity:** Medium
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/retro.py, .claude/skills/sdlc-studio/scripts/tests/test_retro.py, changelog.d/BG1826.md, .claude/skills/sdlc-studio/scripts/tests/test_velocity_priced_basis.py
> **Created:** 2026-12-07
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M96Y8T - raised during the run, 2026-12-07T12:37:27Z

## Summary

When `retro.py accuracy --write` reuses the recorded token actual (`SOURCE_UNCHANGED`), it forces the priced capture to None with the reason 'reused, not re-captured ... the row keeps the Priced/pt it was recorded with' (retro.py:4517-4552), and `_priced_lines` (:2362-2366) then rewrites the retro's 'Priced cost: <total>' paragraph and its component lines as 'Priced cost: not stated'. The message promises the figure is kept; the committed retro loses it. Consumer evidence: RETRO0001 at e3309f7 stated 1,500,676 priced tokens with five component lines; at 987afba it reads 'Priced cost: not stated', while the report row still shows $2.88. Reported by a consumer (GitHub Copilot, v6.6.0, a fresh project's first sprint), triaged 2026-12-07 against main b4b339a2d (sprint.py and `sprint_report.py` differ from v6.6.0 by 19 lines, none here).

## Steps to Reproduce

In a project whose closed run's retro states a priced cost with component lines (recorded by an earlier `retro.py accuracy --write`), run `python3 .claude/skills/sdlc-studio/scripts/retro.py accuracy --id <RETRO> --write` again so it reuses the recorded actual; the retro's priced paragraph now reads 'Priced cost: not stated' and the component lines are gone (consumer: RETRO0001, e3309f7 -> 987afba).

## Proposed Fix

On a reused actual, keep the retro's existing priced paragraph and component lines verbatim rather than re-rendering them from an empty capture.

## Acceptance Criteria

- [ ] **AC1** Given a retro whose accuracy section states a priced cost and its component lines for a recorded actual, when retro.py accuracy --write is run again and reuses that actual, then the priced total and every component line are unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_retro.py::AccuracyReusedActualTests::test_rewrite_keeps_the_stated_priced_lines
  - **Verified:** yes (2026-12-08)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-07 | sdlc-studio | Filed |
