# BG2091: The PRD and five help pages lag the v6.7 delta

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** sdlc-studio/prd.md,.claude/skills/sdlc-studio/help/sprint.md,.claude/skills/sdlc-studio/help/status.md,.claude/skills/sdlc-studio/help/repo-map.md,.claude/skills/sdlc-studio/help/start.md,.claude/skills/sdlc-studio/reference-sprint.md, changelog.d/BG2091.md
> **Origin:** gap (v6.7 runs 1-3)
> **Evidence:** sdlc-studio/reviews/RV0033 PRD leg
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (RV0033 five-leg review); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T12:59:35Z

## Summary

RV0033 PRD-1 to PRD-8: the PRD has no inventory row for the session-start digest and dashboard rework (US1449-US1455), `repo_map` blast and the brief blast note, or the lane QUESTION, GAP ROUTE and hand-back work, and still says spend is counted only in priced tokens though US1397/US1398 ship a dollar appetite; help/sprint.md omits --appetite-spend-usd and `appetite.spend_usd`; help/status.md describes a `Reconcile recommended because` line nothing prints; help and reference say `close --dry-run` with no run state 'says STOP' though it prints `close refused` and exits 2; help/repo-map.md lacks `blast`; help/start.md calls `status.py start` read-only though it writes .local/start-last-run.json; the PRD's Last Updated and revision rows are stale.

## Reach

- sdlc-studio/prd.md
- .claude/skills/sdlc-studio/help/sprint.md
- .claude/skills/sdlc-studio/help/status.md
- .claude/skills/sdlc-studio/help/repo-map.md
- .claude/skills/sdlc-studio/help/start.md

## Steps to Reproduce

Read each page beside the command it describes (RV0033 PRD leg).

## Proposed Fix

Add the PRD inventory rows and the dollar spend axis, correct each help page, and bump the PRD's Last Updated and revision history.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every sentence the PRD and help pages state about a shipped command's flags and output is true of the command at the tag.
  - **Verify:** manual - read the PRD and each help page beside the command it describes at the tag (RV0033 PRD leg)
- [ ] **AC2** The behaviour described is corrected: RV0033 PRD-1 to PRD-8: the PRD has no inventory row for the session-start digest and dashboard rework (US1449-US1455), `repo_map` blast and the brief blast...
  - **Verify:** manual - the independent review reads each corrected PRD row and help sentence beside the command it describes
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read each page beside the command it describes (RV0033 PRD leg).
  - **Verify:** manual - the independent review reads each corrected PRD row and help sentence beside the command it describes
- [ ] **AC4** The proposed fix lands, pinned by a test: Add the PRD inventory rows and the dollar spend axis, correct each help page, and bump the PRD's Last Updated and revision history.
  - **Verify:** manual - the independent review reads each corrected PRD row and help sentence beside the command it describes

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (RV0033 five-leg review) | Filed |
