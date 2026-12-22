# BG2129: US1392 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/reference-story.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py, tools/test-noise-baseline.json, changelog.d/BG2129.md, .claude/skills/sdlc-studio/scripts/lib/sdlc_md.py, .claude/skills/sdlc-studio/scripts/tests/test_external_text_fence.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, .claude/skills/sdlc-studio/scripts/tests/test_critic.py
> **Origin:** regression (US1392)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:22:10Z

## Summary

US1392 was rejected at round 2, the review cap, by Claude (qa), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [regression] an external unit whose `Delivers` sits on an inline metadata run, or on a line with no blockquote mark, now enters a run unnamed (critic.py:5601, `_delivered_requests` matches only a line opening with the mark and the field). Executed with `> **Points:** 2 · \*\*Delivers:\*\* CR0001` and with `**Delivers:** CR0001`, CR0001 stamped external: `plan --write` refuses both at 16a729ef6 and opens the run at 165c764dc, and `batch add` admits the unit too. `sdlc_md.extract_field`, the project's field reader, documents both shapes and still reads CR0001 from them, so AC1 fails on a supported form; [new] an ordinary unit is refused as external when its `Delivers` line holds another id no file carries (critic.py:5601). `CR0002 · \*\*Epic:\*\* EP0077` is refused for EP0077, and `CR0002 (absorbing CR0050, see US0044)` for CR0050 and US0044, though CR0002 is on disk and unstamped. It fails closed, so it does not block, and reading each value up to the next field fixes the first form; [gap] after `boundary --confirm-external US0002` the stop still lists US0002 among units nobody confirmed (sprint.py:15530), though the lines above it name only US0003; [gap] a mutant that makes `_external_refusal` ignore `held` survives, so no test pins that a re-plan needs no second confirmation. The code does this correctly when run

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/scripts/critic.py
- .claude/skills/sdlc-studio/reference-story.md
- .claude/skills/sdlc-studio/reference-scripts-surface.md
- `.claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py`
- tools/test-noise-baseline.json
- changelog.d/US1392.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1392 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1392 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1392 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [regression] an external unit whose `Delivers` sits on an inline metadata run, or on a line with no blockquote mark, now enters a run unnamed (critic.py:5601, `_delivered_requests` matches only a line opening with the mark and the field). Executed with `> **Points:** 2 · **Delivers:** CR0001` and with `**Delivers:** CR0001`, CR0001 stamped external: `plan --write` refuses both at 16a729ef6 and opens the run at 165c764dc, and `batch add` admits the unit too. `sdlc_md.extract_field`, the project's field reader, documents both shapes and still reads CR0001 from them, so AC1 fails on a supported form
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_delivers_on_a_metadata_run_or_with_no_mark_or_dashless_names_its_request
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [new] an ordinary unit is refused as external when its `Delivers` line holds another id no file carries (critic.py:5601). `CR0002 · **Epic:** EP0077` is refused for EP0077, and `CR0002 (absorbing CR0050, see US0044)` for CR0050 and US0044, though CR0002 is on disk and unstamped. It fails closed, so it does not block, and reading each value up to the next field fixes the first form
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_a_delivers_value_ends_at_the_next_field_and_a_note_is_not_a_request
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] after `boundary --confirm-external US0002` the stop still lists US0002 among units nobody confirmed (sprint.py:15530), though the lines above it name only US0003
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_the_boundary_stop_does_not_list_a_unit_this_call_confirms
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] a mutant that makes `_external_refusal` ignore `held` survives, so no test pins that a re-plan needs no second confirmation. The code does this correctly when run
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_a_re_plan_of_a_unit_the_run_holds_needs_no_second_confirmation
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1392 AC1 still passes: The plan names and refuses each unit of external provenance
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_the_plan_names_and_refuses_each_external_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1392 AC2 still passes: Confirming admits only the units named, and the run records it
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_a_confirmation_admits_only_its_unit_and_is_recorded
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** US1392 AC3 still passes: A preview says it, and a batch with no external unit is unchanged
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_plan_external_provenance.py::PlanExternalProvenanceTests::test_the_preview_says_it_and_an_ordinary_batch_is_silent
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
