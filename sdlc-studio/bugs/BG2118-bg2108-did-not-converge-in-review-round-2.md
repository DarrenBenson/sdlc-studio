# BG2118: BG2108 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .githooks/commit-msg, tools/prd_changelog_row.py, tools/tests/test_prd_changelog_row.py, tools/tests/test_lean_prd_refresh.py, changelog.d/BG2118.md, tools/test-noise-baseline.json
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

- [ ] **AC1 (invariant)** The refusal holds with `sdlc.gateHost` set: the hook judges the real message and the staged PRD locally, so a gate host that receives neither cannot turn it into a pass. Fails on: the check living in a module the gate host runs over a wrapped commit
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowHookTests::test_the_refusal_holds_when_a_gate_host_is_configured
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** Running `test_lean_prd_refresh.py` by hand or at push with a PRD staged never reads a previous commit's message: the module judges committed history only
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowTests::test_a_stale_message_file_is_never_read
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** A `#` comment line in the message, before or after the subject, names no unit. Fails on: a mutant that keeps comment lines
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowTests::test_comment_lines_name_no_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** A PRD change whose message names no unit is refused with a reason its author can act on (name the unit in the subject), never a demand for a commit hash that does not exist yet
  - **Verify:** pytest tools/tests/test_prd_changelog_row.py::PrdChangelogRowTests::test_a_message_naming_no_unit_says_what_to_add
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-21 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Groomed for run 4: one executable criterion for each open finding, delivered with BG2108 |
