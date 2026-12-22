# BG2139: The review brief diffs an index or epic that quotes an external unit's title outside the fence

> **Status:** Open
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py
> **Origin:** pre-existing (2026-12, before US1391)
> **Severity:** Low
> **Points:** 2

## Summary

`critic.py brief` leaves an external unit's own artefact and its requests' out of the UNIT DIFF, but not a declared file that only copies its title. A `_index.md` row or an epic breakdown line quoting the title, committed after the base, prints outside the fence. The diff printed it before US1391 too.

The same happens in the brief of the project's own unit: when its Affects names `stories/_index.md`, its diff prints an external unit's index row unfenced. The qa goal seat reproduced this at the close of RUN-01MAE0K0.

## Reach

- .claude/skills/sdlc-studio/scripts/critic.py

## Steps to Reproduce

1. Stamp US0001 `Provenance: external` and give it Affects `src/widget.py, sdlc-studio/stories/_index.md`.
2. Commit an index row quoting its title after the run's base.
3. Run `critic.py brief --unit US0001 --seat qa --tier light`: the row prints in the UNIT DIFF, outside the fence.

## Proposed Fix

Fence the UNIT DIFF of an external unit's workspace files, or leave out every declared path under `sdlc-studio/` for such a unit.

## Acceptance Criteria

- [ ] **AC1 (invariant)** No text copied from an external unit or its request prints outside the fence in a review brief

No acceptance criterion could be derived from this finding's evidence: `summary`, `steps`, `fix` carries fewer than 5 words of substance, so nothing here states what fixed would look like. Whoever picks this up agrees the contract with the author before starting - this is a stated gap, not a criterion to tick.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-22 | Claude (orchestrator) | Widened: an ordinary unit's brief shows the same leak |
