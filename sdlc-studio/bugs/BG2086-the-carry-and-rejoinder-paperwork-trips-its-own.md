# BG2086: The carry and rejoinder paperwork trips its own refusals

> **Status:** Fixed
> **Severity:** Low
> **Points:** 3
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py,.claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2086.md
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

- [ ] **AC1 (invariant)** Every brief and bug the carry flow writes is accepted, unedited, by the record and accept steps that read it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::RejoinderTests::test_the_carry_flows_brief_and_bug_are_accepted_unedited
  - **Verified:** yes (2026-12-19)
- [ ] **AC2** The behaviour described is corrected: `critic.py brief --rejoinder` ends its `BRIEF: <stem>` line with a newline, so the stem stands alone on its line and does not run into the self-check header.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::RejoinderTests::test_rejoinder_brief_line_ends_with_a_newline
  - **Verified:** yes (2026-12-19)
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: the carry bug's AC1 (invariant) carries a `manual` Verify line as written, so lane accept takes the carry's APPROVE without a hand edit.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::CarryBugAffectsTests::test_the_carry_bugs_invariant_criterion_carries_a_verify_line
  - **Verified:** yes (2026-12-19)
- [ ] **AC4** The proposed fix lands, pinned by a test: `brief --rejoinder` names, or refuses all but, the seat whose REJECT was carried, so a QA rejoinder brief for an engineering-seat carry (the BG2048 shape) is refused at brief time rather than stranded at record.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic.py::RejoinderTests::test_rejoinder_brief_refuses_a_seat_other_than_the_carried_rejects
  - **Verified:** yes (2026-12-19)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
| 2026-12-18 | Claude (grooming) | Groomed: a Verify line under each criterion; criteria tightened from the bug body |
