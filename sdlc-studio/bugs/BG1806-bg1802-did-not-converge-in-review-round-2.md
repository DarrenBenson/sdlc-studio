# BG1806: BG1802 did not converge in review: round 2 REJECT findings

> **Status:** Won't Fix
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py, changelog.d/BG1802.md, tools/tests/test_test_census.py
> **Created:** 2026-12-02
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M8SNP2 - raised during the run, 2026-12-02T22:37:13Z

## Summary

BG1802 was rejected at round 2, the review cap, by qa-seat-BG1802-a9e793b66cc4bc824 (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] the minima still let a real load change flip the AC2 test, because `min()` picks the one sample a quiet moment lands on, so a dip that hits ONE rebuild sample and no reference lowers the selection side alone (test\_lean\_test\_selection.py:333-347): a continuous real-load stream of the shipped AC2 child commands timed by the shipped `_child_cpu`, replayed through the repaired estimator (ROUNDS and GRAPH\_RATIO\_BOUND read from the class), had 1 of 16 four-round windows fail, references 4.50/4.60/5.06/2.31s against rebuilds 10.35/10.47/9.41/3.90s, ratio 1.69 under the 1.75 bound, when the other project's load dipped at load 9.8, and the two neighbouring windows read 1.77\; the four real AC2 samples from round 1 give 1.24 through the same arithmetic, and the builder's own 1 failure in 23 during a load change matches it, so the comment's "a load change must hit every sample of one side to move it" (lines 309-311), the docstring's "a load spike must hit every sample of one side" (lines 353-355) and the changelog's "a change in load between samples no longer moves the ratio" (changelog.d/BG1802.md:3) hold for an upward spike only. By symmetry a dip during one reference build inflates AC1 the same way, which no run here caught. GRAPH\_RATIO\_BOUND, ROUNDS and the AC2 test first appear in 123619d64 and 60d560e5b (git log -S); RULINGS: Round-1 finding "the CPU-ratio bound still turns the push gate red from load alone, in both directions" is OVER-CLAIMED as closed: the repair does close the upward-spike case (a spike must now inflate all four samples of a side, and every placed or live spike here left the ratio at 1.18 and 2.12-2.21), but a downward dip, the cause of two of round 1's three AC2 failures, needs to hit only one sample, and it flipped AC2 live in round 2. Niced synthetic load did not move CPU per build at all (4.2-4.7s with 16 loops on, load 25), so it cannot stand in for the real load's changes. Green here: verify\_ac --dry-run pass=2 (154s wall for both tests at load 11-15, against about 30s before the repair), the step driver's four runs, and 15 of 16 stream windows. A repair that survives a dip: pair each reference with its adjacent selection, take the per-pair ratio, and bound the MEDIAN of an odd number of pairs, so a transient in either direction moves one pair and not the verdict. No test pins ROUNDS or the estimator, as 123619d64 with one sample passed 44 runs at steady load.

## Steps to Reproduce

1. Read the round 2 REJECT of BG1802 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG1802 again in a later run.

## Acceptance Criteria

- [ ] **AC1** The round 2 REJECT finding no longer holds: BLOCKING: [new] the minima still let a real load change flip the AC2 test, because `min()` picks the one sample a quiet moment lands on, so a dip that hits ONE rebuild sample and no reference lowers the selection side alone (test\_lean\_test\_selection.py:333-347): a continuous real-load stream of the shipped AC2 child commands timed by the shipped `_child_cpu`, replayed through the repaired estimator (ROUNDS and GRAPH\_RATIO\_BOUND read from the class), had 1 of 16 four-round windows fail, references 4.50/4.60/5.06/2.31s against rebuilds 10.35/10.47/9.41/3.90s, ratio 1.69 under the 1.75 bound, when the other project's load dipped at load 9.8, and the two neighbouring windows read 1.77; the four real AC2 samples from round 1 give 1.24 through the same arithmetic, and the builder's own 1 failure in 23 during a load change matches it, so the comment's "a load change must hit every sample of one side to move it" (lines 309-311), the docstring's "a load spike must hit every sample of one side" (lines 353-355) and the changelog's "a change in load between samples no longer moves the ratio" (changelog.d/BG1802.md:3) hold for an upward spike only. By symmetry a dip during one reference build inflates AC1 the same way, which no run here caught. GRAPH\_RATIO\_BOUND, ROUNDS and the AC2 test first appear in 123619d64 and 60d560e5b (git log -S)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC2** BG1802 AC1 still passes: The selection-speed test bounds the selector's CPU time and passes while the machine is under heavy load
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_is_fast_on_this_repository
- [ ] **AC3** BG1802 AC2 still passes: Rebuilding the whole repository's import graph inside the selection still fails the selection-speed test
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_lean_test_selection.py::SelectionTests::test_selection_cpu_bound_catches_a_graph_rebuild

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-02 | sdlc-studio | Filed |
