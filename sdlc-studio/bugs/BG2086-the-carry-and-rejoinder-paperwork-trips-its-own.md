# BG2086: The carry and rejoinder paperwork trips its own refusals

> **Status:** Open
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py,.claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** gap (run 3 (RUN-01MA0PHX))
> **Evidence:** BG2031-qa.txt:642; BG2077-BG2079 accepts; stranded BG2048 QA verdict
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:23Z

## Summary

Three defects in the cap-carry flow: `critic.py brief --rejoinder` prints `BRIEF: <stem>` with no trailing newline, so it runs into the self-check header and reviewers copy a truncated stem; the carry bug's AC1 (invariant) has no Verify line, so lane accept refuses the carry's APPROVE until one is added by hand; and a QA rejoinder brief is issued for a unit whose carry the record then accepts only from the engineering seat, stranding the QA verdict (BG2048).

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/scripts/sprint.py

## Steps to Reproduce

Carry a unit at the cap and brief its rejoinder: read the BRIEF line. Accept the carry bug's APPROVE: refused for AC1. Brief BG2048-shaped rejoinder at the qa seat: record refuses it.

## Proposed Fix

End the BRIEF line; write a manual Verify line under the carry's AC1; brief --rejoinder names (or refuses all but) the seat whose REJECT was carried.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every brief and bug the carry flow writes is accepted by the record and accept steps that read it, unedited.
- [ ] **AC2** The behaviour described is corrected: Three defects in the cap-carry flow: `critic.py brief --rejoinder` prints `BRIEF: <stem>` with no trailing newline, so it runs into the self-check header and...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Carry a unit at the cap and brief its rejoinder: read the BRIEF line.
- [ ] **AC4** The proposed fix lands, pinned by a test: End the BRIEF line; write a manual Verify line under the carry's AC1; brief --rejoinder names (or refuses all but) the seat whose REJECT was carried.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
