# BG1808: A fresh-start admission outlives the run that briefed it, and US1373's fresh-reviewer branches stay unpinned

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Created:** 2026-12-03
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-03T01:21:08Z

## Summary

US1373's round-2 review (sdlc-studio/reviews/verdicts/US1373/77c3c63b9119-69543124.txt) APPROVEd with one non-blocking [new] and three [gap]s. A fresh-start line in sdlc-studio/.local/agents.jsonl that names a REJECT never expires, so another qa agent in a later run answers that REJECT and transition.py set --status Done passes, where the line was meant to admit only the fresh reviewer briefed for it. `critic.fresh_admits` tests the reviewer against the APPROVE row's own author, not the author of the REJECT it answers. Two mutants survive the suite: the `reject_reviewer` match in `lanes.fresh_reviewer_for` replaced by True, and the fresh-start branch of `critic.answered_reject` turned off.

## Steps to Reproduce

In a fixture, record a qa REJECT and a fresh-start line naming it in run 1, close the run, then in run 2 record an APPROVE from another qa agent with critic.py record and run transition.py set --status Done: it passes. Apply either mutant named above and run test_resume_cache_warm.py and test_sprint_drive_step.py: both stay green.

## Proposed Fix

Bind a fresh-start line to the run that briefed it, so a later run's reviewer is not admitted by it; test `fresh_admits` against the REJECT's author as well as the APPROVE's; pin both branches with tests whose control lines differ in one field only.

## Acceptance Criteria

- [ ] **AC1** A fresh-start line admits a reviewer only within the run that briefed it: a later run's qa APPROVE leaves the REJECT unanswered and transition.py refuses Done
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)
- [ ] **AC2** `fresh_admits` refuses a reviewer who authored the REJECT's unit, checked against the REJECT row as well as the APPROVE row
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)
- [ ] **AC3** The `reject_reviewer` match and the fresh-start branch of `answered_reject` are each pinned: each mutant fails a test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_resume_cache_warm.py
  - **Verified:** yes (2026-12-04)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-03 | sdlc-studio | Filed |
