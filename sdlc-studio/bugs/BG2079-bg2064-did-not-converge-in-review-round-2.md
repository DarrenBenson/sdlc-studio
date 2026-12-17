# BG2079: BG2064 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/help/status.md, .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py, changelog.d/BG2079.md
> **Origin:** gap (BG2064)
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T02:37:57Z

## Summary

BG2064 was rejected at round 2, the review cap, by qa-seat-BG2064-claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] AC1 (invariant) is still unmet, and the repair moved the remaining drift under the wrong heading. The new "### Bugs and backlog" subsection was inserted between the Reviews table and the review-state fallback, so the "IMPORTANT - Fallback when review-state.json is missing" block and "Stale detection" now sit under Bugs and backlog (help/status.md:170-199). That block says the dashboard "MUST NOT report 0% reviews" and is "Reported as which reviews exist and which are stale" (help/status.md:181,192). `status.py dashboard` prints only "Review files: N" and "Latest: yes", with no percentage and no staleness, which contradicts the repair's own line at help/status.md:168. The fix is to move the Bugs and backlog subsection below that block and reword or remove the fallback and staleness prose; [gap] test\_help\_tables\_name\_only\_lines\_the\_dashboard\_prints pins a deny-list of the round-1 phrases only (test\_status\_dashboard.py:250-265). Nothing ties a section's prose to its heading, and nothing refuses a staleness or percentage claim about reviews, so the drift above passes green; [gap] the Discovery backlog and Delivery backlog rows give their source only as "sdlc-studio/" (help/status.md:176-177), although status.py derives them from the per-type backlog partition (status.py:186-209: RFC/CR/Issue versus epics, stories and bugs); [pre-existing] the page documents `/sdlc-studio status --full` and a quick-mode cache (help/status.md:19,44,267-292), but `status.py dashboard` has only --root and --brief. This text was present at base c5da8133e

## Reach

- .claude/skills/sdlc-studio/help/status.md
- `.claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py`
- changelog.d/BG2064.md

## Steps to Reproduce

1. Read the round 2 REJECT of BG2064 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver BG2064 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of BG2064 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] AC1 (invariant) is still unmet, and the repair moved the remaining drift under the wrong heading. The new "### Bugs and backlog" subsection was inserted between the Reviews table and the review-state fallback, so the "IMPORTANT - Fallback when review-state.json is missing" block and "Stale detection" now sit under Bugs and backlog (help/status.md:170-199). That block says the dashboard "MUST NOT report 0% reviews" and is "Reported as which reviews exist and which are stale" (help/status.md:181,192). `status.py dashboard` prints only "Review files: N" and "Latest: yes", with no percentage and no staleness, which contradicts the repair's own line at help/status.md:168. The fix is to move the Bugs and backlog subsection below that block and reword or remove the fallback and staleness prose
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] test\_help\_tables\_name\_only\_lines\_the\_dashboard\_prints pins a deny-list of the round-1 phrases only (test\_status\_dashboard.py:250-265). Nothing ties a section's prose to its heading, and nothing refuses a staleness or percentage claim about reviews, so the drift above passes green
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] the Discovery backlog and Delivery backlog rows give their source only as "sdlc-studio/" (help/status.md:176-177), although status.py derives them from the per-type backlog partition (status.py:186-209: RFC/CR/Issue versus epics, stories and bugs)
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC5** The round 2 REJECT finding no longer holds: [pre-existing] the page documents `/sdlc-studio status --full` and a quick-mode cache (help/status.md:19,44,267-292), but `status.py dashboard` has only --root and --brief. This text was present at base c5da8133e
  - **Verify:** manual - the independent review of the redelivery re-checks this finding
- [ ] **AC6** BG2064 AC1 still passes: help/status.md shows only figures and sections that `status.py dashboard` prints.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::HelpPageTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC7** BG2064 AC2 still passes: Given help/status.md, when its Visual Dashboard example and Code table are read, then neither shows a lint verdict, TODO count or coverage figure that `status.py dashboard` does not print, and the example's section headings equal the tool's
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py::HelpPageTests::test_help_example_matches_the_dashboard_sections
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Filed |
