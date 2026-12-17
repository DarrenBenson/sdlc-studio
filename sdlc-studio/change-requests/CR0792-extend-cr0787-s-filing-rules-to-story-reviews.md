# CR-0792: Extend CR0787's filing rules to story reviews so a non-blocking gap is not filed as a bug

> **Status:** In Progress
> **Decomposed-into:** EP0415
> **Priority:** Medium
> **Type:** Improvement
> **Size:** S
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report.py
> **Date:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T02:39:51Z

## Summary

Operator authority: Darren Benson, 17/12/2026 02:34 UTC, answered "Yes" to "If you'd like, I can have run 3 look at tightening feature reviews too", after asking why run 2 still filed 13 bugs when CR0787 was meant to cut bugs raised during fixing. CR0787 (decomposed into EP0409) scoped bug-fix reviews only: its reach rule lives in `critic.py` `_reach_block`, which returns nothing for a unit that is not a bug. Run 2 (RUN-01M9ZQN0, a feature run of 21 units, RPT0065) filed 13 new Low bugs from its reviews, 12 of origin gap: `sprint.py lane accept` lists a story's non-blocking `[gap]` findings as owed (`lib/lanes.py`, `review.gap_hold: off`) and says nothing of where they go, so the orchestrator filed them through `file_finding.py` (BG2064 to BG2068 among them).

Proposed change, extending CR0787's rules to story (feature) reviews:

1. Route a story's `[gap]`. A reviewer's non-blocking `[gap]` on a story is repaired in-round when it falls inside the unit's own criteria; otherwise it stays recorded once, on the unit's APPROVE row, which the run report counts. It is filed as a bug only when it is a real defect a user would hit (a regression, a wrong output, an over-claim in shipped docs), and then with its reach and an invariant criterion, as a bug fix is. The story review brief and `lane accept`'s owed-gap listing both say so.
2. Stop re-raising. A gap an open bug already records is `[pre-existing]`, citing that bug, and is not filed again.
3. Do not hide real defects: anything user-facing is still filed, by the existing `file_finding.py` route, unchanged.
4. Measure. The run report's Review yield section states the bugs the run filed per unit its reviews judged, and the `[gap]` findings left recorded rather than filed, so run 3's figure reads against run 2's 13 per 21 units (0.62).

The "run report's notes" of item 1 are the verdict ledger row and the Review yield count; no new notes section is added. Total size 5 points (two stories); nothing cut.

Requirements it interacts with: CR0787 and EP0409 (US1442's bug-only reach block, unchanged for bugs); `review.gap_hold` (unchanged; the route is printed under either setting); the release bar (unchanged); the evidence annex (one minor bump for the new Review yield figures).

## Impact

Cuts the Low bugs a feature run files from its own reviews (run 2: 13 per 21 units) without hiding user-facing defects.

## Acceptance Criteria

_None yet: add them here, or on the stories `refine` decomposes this into._

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | sdlc-studio | Raised |
