# BG2273: Drive step names the wrong unit or none when it cannot place a reviewer's hand-back

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/lib/drive.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py
> **Origin:** pre-existing (before 2026-12-26)
> **Evidence:** Found in the second review of BG2263, 2026-12-28
> **Distinct-from:** BG2240
> **Created:** 2026-12-28
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAYEFF - raised during the run, 2026-12-28T15:06:01Z

## Summary

Three refusals of `sprint.py drive step --after <reviewer>` without `--unit` are correct to stop but mislead. With one reviewer's verdict written and another unit's REJECT recorded by hand with no file, the second reviewer's hand-back names the first one's unit. On a high-class unit carried by the other seat's REJECT, a written qa verdict stops with `no unit awaits a verdict` and does not name the unit. And an agent whose transcript cannot be read is told no unit awaits a verdict, though the unread transcript is the cause; only `--unit` says so.

## Reach

- .claude/skills/sdlc-studio/scripts/lib/drive.py

## Steps to Reproduce

Record a REJECT of US0102 by hand with no verdict file while US0101's verdict file is written, then run `drive step --after` with US0102's reviewer and no `--unit`: it exits 2 naming US0101.

## Proposed Fix

In the refusal, name every unit that could be meant and why each was not taken, an unread transcript included.

## Acceptance Criteria

- [ ] **AC1 (invariant)** On every path listed under Reach, the defect this bug reports no longer occurs: Three refusals of `sprint.py drive step --after <reviewer>` without `--unit` are correct to stop but mislead.
- [ ] **AC2** A refused hand-back names each unit it could belong to and the reason none was taken
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint_drive_step.py::RefusedHandBackTests::test_the_refusal_names_each_unit_it_could_mean

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-28 | sdlc-studio | Filed |
