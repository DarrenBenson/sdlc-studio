# BG2263: US1379 did not converge in review: round 3 REJECT findings

> **Status:** Fixed
> **Supersedes:** US1379
> **Severity:** Medium
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, changelog.d/BG2263.md
> **Origin:** gap (US1379)
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAWE1G - raised during the run, 2026-12-28T08:24:59Z

## Summary

US1379 was rejected at round 3, the review cap, by Sam Eriksson (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. Raised to Medium the same day, so that the tag waits for it. The findings still open: BLOCKING: [new] a faithfully transcribed REJECT is refused as recorded when a finding holds a pipe character or a bare URL: `recorded_verdict` compares the ledger row's findings with the file's as written (lib/lanes.py:2434), but the ledger's writer has changed them, turning each pipe into a slash and putting a bare URL in a code span (critic.py `_clean`). Executed: the reviewer's file holds one blocking finding quoting a shell pipe, `critic.py record` is given that file's own findings with `--issues` by qa-by-hand, or a copy of the file with `--from-verdict`, then `drive step --after ra` exits 2 with round 2 of the unit re-checks the fixes to qa-by-hand's REJECT, and no repair prompt is printed. At 9c8349dec the same `--issues` run exits 0 with the repair prompt, and with no pipe in the finding it still does here. AC1 fails on the refusal as already recorded. 68 of this repository's 1808 verdict files hold a pipe. Putting the file's findings through the same cleaning before comparing would settle it; [gap] a transcription that marks a different finding BLOCKING than the file does still counts as the written verdict, since the label is dropped from both sides (lib/lanes.py:2426)

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py`
- .claude/skills/sdlc-studio/scripts/lib/lanes.py
- changelog.d/US1379.md

## Steps to Reproduce

1. Read the round 3 REJECT of US1379 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1379 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** `drive step --after` takes a REJECT as already recorded only where recording the reviewer's file would write a row whose findings and blocking findings equal one the ledger holds for this round; any other written REJECT is recorded or stops the step by name, so no finding is dropped
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RecordedRejectTests::test_a_written_finding_is_never_dropped
- [ ] **AC2** A REJECT recorded by hand, with `lane accept` or `critic.py record`, leads to the repair prompt's path with nothing recorded again, a finding that holds a pipe or a bare URL included, and at the round cap the step says the unit is carried (US1379 AC1)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RecordedRejectTests::test_a_reject_recorded_by_hand_leads_to_the_repair_prompt
- [ ] **AC3** A transcription that marks a different finding BLOCKING than the file does is not the written verdict
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RecordedRejectTests::test_a_different_blocking_finding_is_another_verdict

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
| 2026-12-28 | operations | Severity Low to Medium: review findings can be lost. The unit's code was taken out of the tree at this run's close; its last build is in commit 664458eaf |
| 2026-12-28 | Claude (v6.9 run 3) | Groomed for the run |
