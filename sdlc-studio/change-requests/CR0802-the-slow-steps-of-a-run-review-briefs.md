# CR-0802: The slow steps of a run: review briefs, the plan and the paperwork close

> **Status:** Proposed
> **Priority:** Low
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/reconcile.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_reconcile.py
> **Date:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T00:45:43Z

## Summary

Measured in this run on this repository: a review brief takes 15 to 19 s, each paperwork step's derived close adds about 7.7 s, and sprint plan is slow for the same reason. Each reads the whole tracker again.

## Impact

A run of 27 units spends several minutes waiting on commands that read the same files.

## Acceptance Criteria

- [ ] A review brief on this repository takes under 5 s with the same text
- [ ] No command repoints or closes a different set of records than before

## Proposed Fix

Profile the three, then share one read of the tracker inside a command and between the commands of one step.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Raised |
