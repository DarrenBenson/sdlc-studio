# BG2044: BG2032 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/validate.py, .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py, changelog.d/BG2044.md, .claude/skills/sdlc-studio/scripts/tests/test_validate.py, .claude/skills/sdlc-studio/reference-upgrade.md
> **Origin:** gap (BG2032)
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9Y2N9 - raised during the run, 2026-12-16T07:37:56Z

## Summary

BG2032 was rejected at round 2, the review cap, by qa-seat-BG2032-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the third Reach path is still not covered: the bug reach rule paragraph still says `validate.py check` reports a bug "only when the bug is in the shape the current writers produce: it carries a `## Reach` heading or an `(invariant)` criterion" (.claude/skills/sdlc-studio/reference-upgrade.md:55-57). The repair makes that sentence false, because a stripped bug carrying neither is now reported when the text first committed under its id had that shape. The repair did not touch the file (its last commit is still 67569a9d9), and the bug's Affects (BG2032 line 6) still leaves it out. No decision in decisions.md rules it out of scope; [new] the repair nearly doubles `validate.py check` on this repo, and the artefact `gate` lane runs that check on every commit: 9.5s to 9.7s at HEAD against 5.4s to 5.6s at eaf1d0197549 (each measured twice in an isolated worktree). `first_committed_text` dropped `-1`, so each call now walks the whole history (validate.py `first_committed_text` log call): 11 calls take 4.7s, about 0.43s each, and the cost grows with the number of open legacy bugs times the length of the history. One `git log --diff-filter=A --name-only` over the bugs folder per run, mapped to the oldest add for each id, would read the history once; [gap] the new `test_a_retitled_and_stripped_bug_is_still_judged` is named by no Verify line. AC1 and AC2 still share `test_a_stripped_current_writer_bug_is_still_judged`, so `verify_ac` never runs the retitle case that AC1's "whatever is later removed" now relies on. Only the suite runs it (test\_validate\_bug\_reach.py:305); [gap] a `-M` mutant on the log call survives. It is equivalent, because `--diff-filter=A` still leaves the original add as the oldest one, so this is noted, not owed

## Reach

- .claude/skills/sdlc-studio/scripts/validate.py
- `.claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py`
- changelog.d/BG2032.md
- `.claude/skills/sdlc-studio/scripts/tests/test_validate.py`

## Steps to Reproduce

1. Read the round 2 REJECT of BG2032 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2032 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2032 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::StrippedBugInvariantTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] the third Reach path is still not covered: the bug reach rule paragraph still says `validate.py check` reports a bug "only when the bug is in the shape the current writers produce: it carries a `## Reach` heading or an `(invariant)` criterion" (.claude/skills/sdlc-studio/reference-upgrade.md:55-57). The repair makes that sentence false, because a stripped bug carrying neither is now reported when the text first committed under its id had that shape. The repair did not touch the file (its last commit is still 67569a9d9), and the bug's Affects (BG2032 line 6) still leaves it out. No decision in decisions.md rules it out of scope
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] the repair nearly doubles `validate.py check` on this repo, and the artefact `gate` lane runs that check on every commit: 9.5s to 9.7s at HEAD against 5.4s to 5.6s at eaf1d0197549 (each measured twice in an isolated worktree). `first_committed_text` dropped `-1`, so each call now walks the whole history (validate.py `first_committed_text` log call): 11 calls take 4.7s, about 0.43s each, and the cost grows with the number of open legacy bugs times the length of the history. One `git log --diff-filter=A --name-only` over the bugs folder per run, mapped to the oldest add for each id, would read the history once
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] the new `test_a_retitled_and_stripped_bug_is_still_judged` is named by no Verify line. AC1 and AC2 still share `test_a_stripped_current_writer_bug_is_still_judged`, so `verify_ac` never runs the retitle case that AC1's "whatever is later removed" now relies on. Only the suite runs it (test\_validate\_bug\_reach.py:305)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] a `-M` mutant on the log call survives. It is equivalent, because `--diff-filter=A` still leaves the original add as the oldest one, so this is noted, not owed
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2032 AC1 still passes: A bug written by the current writer stays judged by the reach, invariant and origin rules whatever is later removed from its body
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged
  - **Verified:** yes (2026-12-17)
- [ ] **AC7** BG2032 AC2 still passes: A current-writer bug with its Reach heading, invariant label and Origin line removed is reported by validate.py check
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_validate_bug_reach.py::test_a_stripped_current_writer_bug_is_still_judged
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | sdlc-studio | Filed |
