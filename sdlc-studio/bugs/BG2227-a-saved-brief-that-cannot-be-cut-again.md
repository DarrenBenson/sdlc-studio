# BG2227: A saved brief that cannot be cut again is kept when the batch spells its unit id another way

> **Status:** Superseded
> **Superseded-by:** US1491
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/lanes.py, .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py, changelog.d/BG2227.md
> **Origin:** pre-existing (before 2026-12-25)
> **Evidence:** the qa review of BG2218, fd9cd3bc7a62-289b21d6
> **Distinct-from:** BG2218
> **Created:** 2026-12-25
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAHA74 - raised during the run, 2026-12-25T16:33:02Z

## Summary

When a project first holds outside text, `lanes.refence` cuts each saved review brief again, and deletes one it cannot cut. It finds the file by the normalised id, but `_unbrief` deletes by the id as the batch spells it. With `us0001` in the batch and the file at `US0001-engineering-seat.txt`, a failed cut leaves the old unfenced brief, and `sprint._saved_brief` still returns it. `batch add` and `batch swap` write the normal spelling, so a real run needs a run state edited by hand.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/lanes.py

## Steps to Reproduce

1. In a stamped project, save an unfenced `US0001-engineering-seat.txt` under `.local/briefs/`.
2. Make `critic.py brief` fail, and call `lanes.refence` for a batch that holds `us0001`.
3. The file is still there, with no fence. With `US0001` in the batch it is deleted.

## Proposed Fix

Delete the files that `saved_briefs` found, not one named from the raw id.

## Acceptance Criteria

- [ ] **AC1 (invariant)** A saved brief that could not be cut again is never handed to a reviewer, however the batch spells the unit id
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_second_seat.py::RecutBriefTests::test_a_brief_that_cannot_be_cut_again_is_deleted_however_the_id_is_spelled

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-25 | sdlc-studio | Filed |
| 2026-12-26 | Claude (v6.9 run 1) | Groomed for the run: criteria given their tests, and the files it touches named |
| 2026-12-26 | Claude (v6.9 run 1) | Taken out of run 1. D0763 has every brief mark all project text in every project, which should make this unnecessary, since the code it mends serves only a mark that is conditional. To be confirmed and closed in v6.9 run 3 |
| 2026-12-28 | Claude (v6.9 run 3) | Superseded by US1491 (D0763): its own steps no longer reproduce it. The named test was not written, as the code it would test is gone |
