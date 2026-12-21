# BG2118: BG2108 did not converge in review: round 2 REJECT findings

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/gate.py, tools/tests/test_lean_prd_refresh.py, changelog.d/BG2118.md, .claude/skills/sdlc-studio/scripts/tests/test_gate.py
> **Origin:** gap (BG2108)
> **Created:** 2026-12-21
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MABYM7 - raised during the run, 2026-12-21T14:03:49Z

## Summary

BG2108 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] On this repo's configured commit path the refusal is still a no-op. This clone sets `sdlc.gateHost` to devserver1, so `.githooks/commit-msg`:344-359 sends the selection to `tools/remote-gate.sh staged`. That script wraps the staged tree in a commit with its own fixed message (remote-gate.sh:367-369) and never sends the real message. On the host the PRD is committed, not staged, so staged\_prd\_problems returns [] (test\_lean\_prd\_refresh.py:1501), and judged\_commits drops that wrapped commit. I reproduced this in a throwaway clone at d1bf2427d: a staged PRD edit with no row and the message fix(BG9999) turned PrdCommitSelectionTests red when run locally (1 failed), but with remote-gate's wrapped commit checked out the whole module passed (36 passed). So the changelog fragment and the commit's claim that the commit "is refused" hold only for a clone with no gate host or with SDLC\_GATE\_LOCAL=1; [gap] staged\_prd\_problems reads COMMIT\_EDITMSG whenever the module runs, so a hand or pre-push run with a PRD staged judges it against the previous commit's message (test\_lean\_prd\_refresh.py:1505-1511); [gap] the fixture's message puts its comment line after the subject, so a mutant that keeps `#` lines (dropping the startswith filter at test\_lean\_prd\_refresh.py:1510) survives; [gap] a PRD commit whose subject names no unit is now always refused at commit with "names none of its hash", which it can never meet, since the hash does not exist yet (revision\_problems via staged\_prd\_problems)

## Reach

- .claude/skills/sdlc-studio/scripts/gate.py
- `tools/tests/test_lean_prd_refresh.py`
- changelog.d/BG2108.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2108 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2108 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2108 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] On this repo's configured commit path the refusal is still a no-op. This clone sets `sdlc.gateHost` to devserver1, so `.githooks/commit-msg`:344-359 sends the selection to `tools/remote-gate.sh staged`. That script wraps the staged tree in a commit with its own fixed message (remote-gate.sh:367-369) and never sends the real message. On the host the PRD is committed, not staged, so staged\_prd\_problems returns [] (test\_lean\_prd\_refresh.py:1501), and judged\_commits drops that wrapped commit. I reproduced this in a throwaway clone at d1bf2427d: a staged PRD edit with no row and the message fix(BG9999) turned PrdCommitSelectionTests red when run locally (1 failed), but with remote-gate's wrapped commit checked out the whole module passed (36 passed). So the changelog fragment and the commit's claim that the commit "is refused" hold only for a clone with no gate host or with SDLC\_GATE\_LOCAL=1
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] staged\_prd\_problems reads COMMIT\_EDITMSG whenever the module runs, so a hand or pre-push run with a PRD staged judges it against the previous commit's message (test\_lean\_prd\_refresh.py:1505-1511)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] the fixture's message puts its comment line after the subject, so a mutant that keeps `#` lines (dropping the startswith filter at test\_lean\_prd\_refresh.py:1510) survives
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] a PRD commit whose subject names no unit is now always refused at commit with "names none of its hash", which it can never meet, since the hash does not exist yet (revision\_problems via staged\_prd\_problems)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2108 AC1 still passes: A commit that changes a page a refresh rule guards runs that rule before it lands.
  - **Verify:** manual a PRD edit with no Changelog row is refused at commit in a throwaway clone
- [ ] **AC7** BG2108 AC2 still passes: AC2: Staging a PRD change selects `test_lean_prd_refresh` in gate.py --suite-decision --staged, and the commit is refused when the Changelog does not name its unit.
  - **Verify:** manual stage a PRD edit in a throwaway clone and read the --suite-decision output and the commit's refusal

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
