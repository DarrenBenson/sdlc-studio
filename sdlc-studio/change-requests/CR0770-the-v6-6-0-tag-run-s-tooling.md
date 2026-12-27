# CR-0770: The v6.6.0 tag run's tooling frictions: the review cap's carry path, the accept timeout, lane worktrees and self-referential criteria

> **Status:** Superseded
> **Closed reason:** Merged under the backlog ruling of 27/12/2026 (D0775)
> **Superseded by:** CR0762
> **Decomposed-into:** - (its epic moved to CR0762)
> **Priority:** Low
> **Type:** Improvement
> **Size:** M
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/file_finding.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
> **Evidence:** RUN-01M8XZ1C (RETRO0164), sdlc-studio/.local/run-notes-RUN-01M8XZ1C.md; D0685, D0686 (BG1808 rounds 3 and 4); D0690 (BG1809 AC2); carries BG1810 and BG1811
> **Date:** 2026-12-05
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8XZ1C - raised during the run, 2026-12-05T17:04:36Z

## Summary

Run thirty-one (the v6.6.0 tag run, 6 units, 12 points) met these frictions, carried as one change request under LC-043 rather than a bug each. (1) `lane accept`'s outer 1800 s cap ignores its own `--timeout`, so a long criteria run is stopped and finished by hand (BG1805). (2) At `review.max_rounds`, drive drops the unit and files a carry before the operator can rule on another round, `drive step`'s record refuses a REJECT past the cap (recorded by hand with `critic.py record --ruling`), and `batch add` resets drive's round count, so the drive prompt for round 3 is labelled round 1 (BG1808). (3) A carried unit admits its APPROVE only from the reviewer whose REJECT it carried, but the handover and the repair brief do not say to resume that reviewer. (4) `lane brief --repair` recreates the previous builder's worktree even when it says to start a fresh agent. (5) The in-flight warning in a later lane brief names a unit finished by hand (BG1805 in BG1809's brief). (6) Two reviewers given only private worktrees shared one scratch directory and ran each other's mutants. (7) A paperwork commit made by path skips the settle step. (8) BG1809's AC2 asked for `known_issues.py bar` inside BG1809's own delivery, which the bar counts until it is Fixed, so it could never pass (D0690); nothing refuses a criterion that judges a population its own unit belongs to. (9) `lane accept` printed 'moved to Fixed' and then 'blocked' on a red AC2 for BG1809, and the unit stayed Fixed: whether a red criterion after the move should hold the status was not established. (10) Three successive notes units (BG1809, BG1812, BG1813) each found the same stale claim on another page: a notes unit is scoped by file, not by claim.

## Impact

Every operator who runs a carried unit past the review cap, a long acceptance run, or a release-notes fix: hand steps, mislabelled rounds and follow-up units that a claim-scoped search or a refusal would have saved.

## Acceptance Criteria

- [ ] `lane accept` honours its `--timeout` for the criteria run, and the cap's carry path lets the operator rule on another round before drive drops the unit, with the round count carried across `batch add` and the brief naming the reviewer a carried unit must resume
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
- [ ] `lane brief --repair` creates no worktree for a fresh start, the in-flight warning omits a unit whose status is terminal, and every reviewer brief names a private scratch directory
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
- [ ] `file_finding.py` or `sprint plan` refuses a criterion that runs `known_issues.py bar` in the unit's own delivery while the unit is in the population the bar counts, naming the self-reference
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_file_finding.py
- [ ] `lane accept`'s behaviour when a criterion goes red after the move to Fixed is stated and tested: the status either holds at Fixed with the red run recorded, or returns, and the output says which
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py
- [ ] A unit that corrects a release-notes claim is briefed with every shipped page that states the same claim, found by searching for the claim, not only the files its Affects names
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-05 | sdlc-studio | Raised |
| 2026-12-06 | audit ruling | Refined under D0694: AC1 is delivered by US1378 and US1380 and AC2's in-flight warning by US1377 (CR0762), each amended at grooming; the rest is EP0401. |
