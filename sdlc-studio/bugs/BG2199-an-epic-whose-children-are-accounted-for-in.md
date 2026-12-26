# BG2199: An epic whose children are accounted for in different ways stays owed a close until a retro names it

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_small_change_terminal.py, changelog.d/BG2199.md
> **Origin:** gap (BG0210)
> **Evidence:** QA's review of BG2197, sdlc-studio/reviews/verdicts/BG2197/4c53427a15de-46fcd798.txt
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T19:04:40Z

## Summary

The close-owed check excuses an epic when a retro covers every child, or when a small change accounts for at least one. An epic outside both, with one child a retro covers and another that the baseline forgives, that is Won't Implement, or that is itself an epic whose stories a retro covers, stays owed although no close is missing. Naming the epic in a retro's `Batch` clears it. The answer was the same before BG2133 and BG2197.

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`

## Steps to Reproduce

1. Give a Done epic two stories, one Done and named in a retro, one Won't Implement.
2. Run the close-owed check: the epic is listed.

## Proposed Fix

Judge each child once by the rule `_closed_by_the_path` applies, covered, forgiven, ruled out or accounted for by the path, whether or not a small change is among them, and judge a child epic by its own children.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An epic is owed a close only while a child of it is open or has had no close: each child is judged once, as covered by a retro, forgiven by the baseline, ruled out, or accounted for by the small-change path, whatever the mix
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py::EpicChildrenTests::test_an_epic_is_owed_only_for_a_child_with_no_close
  - **Verified:** yes (2026-12-26)
- [ ] **AC2** A child that is itself an epic is judged by its own children, and an epic with one child that is open or unaccounted for is still listed
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py::EpicChildrenTests::test_a_child_epic_is_judged_by_its_own_children
  - **Verified:** yes (2026-12-26)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
| 2026-12-23 | Claude (v6.8 run 5) | Left for v6.9, with BG2152. BG2133, BG2197 and this bug each came out of the review of the fix before it, so the epic-close check needs one look at the whole rule, not another patch |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
