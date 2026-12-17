# BG2077: BG2047 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, changelog.d/BG2077.md, .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py
> **Origin:** gap (BG2047)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T02:11:14Z

## Summary

BG2047 was rejected at round 2, the review cap, by qa-seat-BG2047-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] a trailing-tag finding on its own line after a LEADING-tagged finding is still swallowed into it and recorded under the first finding's tag (critic.py:1992 `_split_after_trailing_tag` cuts only after a line that ENDS in a tag, and critic.py:1996 returns any item that opens with a tag whole). Executed at c96ce10fa: ISSUES '[pre-existing] slow gate' then a newline then 'closed run ignored [new]', with BLOCKING naming the second, parses as ONE pre-existing finding, blocking\_findings 0 and only\_pre\_existing True, so the REJECT covers the unit (critic.py:3379). Same result at a1a3a2d14^, so the shape predates the unit, but it is a tag on a new line, the bug's own Reach (critic.py record ISSUES/BLOCKING parser), and it makes the changelog sentence "including one finding per line with no `;` between them, each keeping its own tag" FALSE for a mixed list (changelog.d/BG2047.md:3). Suggested fix: also cut BEFORE a line that ends in a tag when the item so far already carries a tag, or refuse an item holding two origin tags across a line break; [gap] mutant deleting the leading-tag guard in `_split_after_trailing_tag` (critic.py:1996) survives all 7 VerdictFormInvariantTests: no test has a leading-tagged finding whose line ends in a quoted tag followed by another line; [gap] a trailing tag followed by an LC code or evidence ('x [new] [LC-001]', 'x [new] (critic.py:12)') is still refused as unclassified, which fails closed, but the brief asks reviewers to put an LC code after the tag

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py
- `.claude/skills/sdlc-studio/scripts/tests/test_critic.py`
- changelog.d/BG2047.md
- `.claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py`

## Steps to Reproduce

1. Read the round 2 REJECT of BG2047 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2047 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2047 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] a trailing-tag finding on its own line after a LEADING-tagged finding is still swallowed into it and recorded under the first finding's tag (critic.py:1992 `_split_after_trailing_tag` cuts only after a line that ENDS in a tag, and critic.py:1996 returns any item that opens with a tag whole). Executed at c96ce10fa: ISSUES '[pre-existing] slow gate' then a newline then 'closed run ignored [new]', with BLOCKING naming the second, parses as ONE pre-existing finding, blocking\_findings 0 and only\_pre\_existing True, so the REJECT covers the unit (critic.py:3379). Same result at a1a3a2d14^, so the shape predates the unit, but it is a tag on a new line, the bug's own Reach (critic.py record ISSUES/BLOCKING parser), and it makes the changelog sentence "including one finding per line with no `;` between them, each keeping its own tag" FALSE for a mixed list (changelog.d/BG2047.md:3). Suggested fix: also cut BEFORE a line that ends in a tag when the item so far already carries a tag, or refuse an item holding two origin tags across a line break
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] mutant deleting the leading-tag guard in `_split_after_trailing_tag` (critic.py:1996) survives all 7 VerdictFormInvariantTests: no test has a leading-tagged finding whose line ends in a quoted tag followed by another line
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] a trailing tag followed by an LC code or evidence ('x [new] [LC-001]', 'x [new] (critic.py:12)') is still refused as unclassified, which fails closed, but the brief asks reviewers to put an LC code after the tag
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** BG2047 AC1 still passes: A verdict written in the form the refusal message recommends is recorded
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_critic_record_shapes.py::VerdictFormInvariantTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC6** BG2047 AC2 still passes: an escaped semicolon in a verdict file keeps one finding
  - **Verify:** manual record a verdict file with 'x\; y' and a newline-separated finding and see both accepted
- [ ] **AC7** BG2047 AC3 still passes: a finding on a new line after a semicolon keeps its tag
  - **Verify:** manual same file, see the tag counted

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
