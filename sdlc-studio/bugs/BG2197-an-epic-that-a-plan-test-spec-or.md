# BG2197: An epic that a plan, test spec or change request names as its Epic is owed a close for good

> **Status:** Open
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/close_owed.py, .claude/skills/sdlc-studio/scripts/tests/test_close_owed.py
> **Origin:** gap (BG2133)
> **Evidence:** QA's second review of BG2133, sdlc-studio/reviews/verdicts/BG2133/0db2c57be43e-dc0dde71.txt; `close_owed.py`:508
> **Created:** 2026-12-23
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-23T18:37:01Z

## Summary

The close-owed check counts every artefact whose `Epic:` field names an epic as one of its children. A plan, a test spec or a change request is not a delivery unit, so no retro can cover it, and Complete is not a ruling that excuses it. The epic therefore stays owed after every close. The plan and test spec templates both write that field. The answer was the same before BG2133.

## Reach

- `.claude/skills/sdlc-studio/scripts/close_owed.py`

## Steps to Reproduce

1. Close an epic whose stories a retro covers.
2. Give a Complete plan an `Epic:` field that names the epic.
3. Run the close-owed check: the epic is listed, and no close clears it.

## Proposed Fix

In `_breakdown_child_ids`, set aside a child of a type that no retro batch can name, as it already does when only the breakdown names one.

## Acceptance Criteria

- [ ] **AC1 (invariant)** An epic is not owed a close because of a child that no retro can cover
- [ ] **AC2** The behaviour described is corrected: The close-owed check counts every artefact whose `Epic:` field names an epic as one of its children.
- [ ] **AC3** The proposed fix lands, pinned by a test: In `_breakdown_child_ids`, set aside a child of a type that no retro batch can name, as it already does when only the breakdown names one.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-23 | sdlc-studio | Filed |
