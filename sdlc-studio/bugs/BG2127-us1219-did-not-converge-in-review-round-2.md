# BG2127: US1219 did not converge in review: round 2 REJECT findings

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/scripts/sprint.py, .claude/skills/sdlc-studio/reference-sprint-toolchain.md, .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_sprint.py, changelog.d/BG2127.md, .claude/skills/sdlc-studio/reference-scripts-surface.md, .claude/skills/sdlc-studio/help/sprint.md, .claude/skills/sdlc-studio/scripts/critic.py, .claude/skills/sdlc-studio/templates/agents/sdlc-reviewer.md, .claude/agents/sdlc-reviewer.md
> **Origin:** gap (US1219)
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAE0K0 - raised during the run, 2026-12-22T07:21:47Z

## Summary

US1219 was rejected at round 2, the review cap, by Claude (product), so it was carried as a known issue rather than reviewed again. Filed at Low rather than the carry's default Medium: the release bar (`review.blocking_priority`) bars Medium, and Low is the most severe level it allows. The findings still open: BLOCKING: [new] `lane review` still labels a saved brief with a seat it does not brief, once the repair round is under way (sprint.py, `_owed_seats`). It infers the seat of `<unit>-qa.txt` from the last ledger row and never reads the file, and it drops the repair branch as soon as the last row is an APPROVE. Driven in a throwaway project: qa APPROVE, product REJECT, repair landed, product APPROVE recorded, qa still owed. The dispatch then printed "qa seat: saved brief sdlc-studio/.local/briefs/US0001-qa.txt", a file that opens "You are the product review seat", and "product seat: brief it with `critic.py brief --unit US0001 --seat product`", a seat that had just approved. It never named the qa brief `lane land` had saved at US0001-qa-seat.txt. Followed as written, the extra product review was refused by `lane accept` with exit 2, and the qa reviewer was sent to the product seat's verdict file, so both seats' rows cite one brief and one file. The same fault shows between a REJECT and the landing of its repair: "product seat: saved brief US0001-qa.txt" is the old qa brief, and "saved brief US0001-qa-seat.txt" does not exist. help/sprint.md says the command prints "the seats a high-risk unit still owes, with the brief each is to read", which is false in both states, and the bare command it documents takes the whole run batch, so units part way through review are included as a matter of course; [gap] the four cases of test\_a\_high\_risk\_repair\_names\_the\_seats\_the\_landing\_saved stop at an empty ledger or a last row of REJECT, and none checks that the named brief file exists or opens at the named seat, so neither state above is covered (test\_sprint.py, ReviewBatchDispatchTests); [gap] an id typed with a dash is still taken as a second unit: `lane review --units US0002 US-0002` prints both in one batch, the second with "brief NOT WRITTEN", because ids are only upper-cased and not passed through `sdlc_md.norm_id` (sprint.py, `review_batches`); [gap] the shipped sdlc-reviewer definition still says "You review one unit" and hands back one unit's verdict, which disagrees with a batched dispatch (templates/agents/sdlc-reviewer.md:9)

## Reach

- .claude/skills/sdlc-studio/scripts/sprint.py
- .claude/skills/sdlc-studio/reference-sprint-toolchain.md
- .claude/skills/sdlc-studio/reference-sprint.md
- `.claude/skills/sdlc-studio/scripts/tests/test_sprint.py`
- changelog.d/US1219.md
- .claude/skills/sdlc-studio/reference-scripts-surface.md
- .claude/skills/sdlc-studio/help/sprint.md

## Steps to Reproduce

1. Read the round 2 REJECT of US1219 in the verdict ledger.

## Proposed Fix

Fix each finding above, then deliver US1219 again in a later run.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every finding the round 2 REJECT of US1219 raised is closed on every path listed under Reach, not only where the reviewer saw it; each finding is its own criterion below
  - **Verify:** manual - the independent review of the redelivery re-checks every finding on every Reach path
- [ ] **AC2** The round 2 REJECT finding no longer holds: BLOCKING: [new] `lane review` still labels a saved brief with a seat it does not brief, once the repair round is under way (sprint.py, `_owed_seats`). It infers the seat of `<unit>-qa.txt` from the last ledger row and never reads the file, and it drops the repair branch as soon as the last row is an APPROVE. Driven in a throwaway project: qa APPROVE, product REJECT, repair landed, product APPROVE recorded, qa still owed. The dispatch then printed "qa seat: saved brief sdlc-studio/.local/briefs/US0001-qa.txt", a file that opens "You are the product review seat", and "product seat: brief it with `critic.py brief --unit US0001 --seat product`", a seat that had just approved. It never named the qa brief `lane land` had saved at US0001-qa-seat.txt. Followed as written, the extra product review was refused by `lane accept` with exit 2, and the qa reviewer was sent to the product seat's verdict file, so both seats' rows cite one brief and one file. The same fault shows between a REJECT and the landing of its repair: "product seat: saved brief US0001-qa.txt" is the old qa brief, and "saved brief US0001-qa-seat.txt" does not exist. help/sprint.md says the command prints "the seats a high-risk unit still owes, with the brief each is to read", which is false in both states, and the bare command it documents takes the whole run batch, so units part way through review are included as a matter of course
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_high_risk_repair_names_the_seats_the_landing_saved
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The round 2 REJECT finding no longer holds: [gap] the four cases of test\_a\_high\_risk\_repair\_names\_the\_seats\_the\_landing\_saved stop at an empty ledger or a last row of REJECT, and none checks that the named brief file exists or opens at the named seat, so neither state above is covered (test\_sprint.py, ReviewBatchDispatchTests)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_high_risk_repair_names_the_seats_the_landing_saved
  - **Verified:** yes (2026-12-22)
- [ ] **AC4** The round 2 REJECT finding no longer holds: [gap] an id typed with a dash is still taken as a second unit: `lane review --units US0002 US-0002` prints both in one batch, the second with "brief NOT WRITTEN", because ids are only upper-cased and not passed through `sdlc_md.norm_id` (sprint.py, `review_batches`)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_repeated_or_lowercase_id_is_one_unit
  - **Verified:** yes (2026-12-22)
- [ ] **AC5** The round 2 REJECT finding no longer holds: [gap] the shipped sdlc-reviewer definition still says "You review one unit" and hands back one unit's verdict, which disagrees with a batched dispatch (templates/agents/sdlc-reviewer.md:9)
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_reviewer_definition_names_each_unit_of_a_batch
  - **Verified:** yes (2026-12-22)
- [ ] **AC6** US1219 AC1 still passes: A wave's small units are grouped three to a reviewer
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_small_units_are_grouped_three_to_a_reviewer
  - **Verified:** yes (2026-12-22)
- [ ] **AC7** US1219 AC2 still passes: A batch never reaches a reviewer who wrote one of its units
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_batch_names_every_units_author_as_excluded
  - **Verified:** yes (2026-12-22)
- [ ] **AC8** US1219 AC3 still passes: One unit, or a unit with no points, is dispatched alone and the grouping is stable
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_a_single_or_unsized_unit_is_alone_and_the_grouping_is_stable
  - **Verified:** yes (2026-12-22)
- [ ] **AC9** US1219 AC4 still passes: The runbook and the sprint reference state the batch rule
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_sprint.py::ReviewBatchDispatchTests::test_the_references_state_the_review_batch_rule
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 4) | Resized to 1 point: the carry copied its parent's size, and what is left is a small fix |
