# US1251: The evidence pack groups changes by risk class, high-risk first, each with its second seat verdict

> **Status:** Done
> **Risk-class:** elevated
> **Delivers:** CR0704
> **Created:** 2026-11-17
> **Created-by:** sdlc-studio new
> **Raised-by:** sdlc-studio; agent; v1
> **Affects:** .claude/skills/sdlc-studio/scripts/evidence_pack.py, .claude/skills/sdlc-studio/help/gate.md, .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py, changelog.d/US1251.md
> **Epic:** EP0345
> **Points:** 5
> **Persona:** Abena Osei

## User Story

**As** Abena Osei, head of engineering in an audited organisation who signs the sprint reports
**I want** the release evidence pack to group its changes by risk class, high-risk first, each high-risk change stating its second seat's verdict
**So that** a change board approves a release from one document read in order of risk

## Acceptance Criteria

- **AC1:** Given signed reports whose delivered units carry `Risk-class` high, elevated and standard in their committed files, listed in the reports in another order, when `release_cut.py evidence-pack --version X.Y.Z --reports ...` writes the pack, then the changes sit under one heading per class in the order high, elevated, standard, each unit under its own class and once only, and a class with no change has no heading. Fails on: report order kept, a unit listed under two classes, or a high-risk change below a standard one
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_changes_are_grouped_by_class_with_high_first
  - **Verified:** yes (2026-12-16)
- **AC2:** Given a high-class unit whose committed ledger holds an independent verdict from each of two seats, and a standard unit reviewed by one, when the pack is written, then the high-risk entry names the second seat, its verdict and its date on a line of its own, and the standard entry carries no such line. Fails on: the second seat's verdict folded into the general review line, or the first seat's verdict printed twice
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_a_high_risk_change_states_its_second_seat_verdict
  - **Verified:** yes (2026-12-16)
- **AC3:** Given a high-class unit whose committed ledger holds one independent seat's verdict, or a second verdict that `critic.independence` does not accept, when the pack is written, then the entry states that no second seat verdict is recorded, and the pack is still written. Fails on: the line left out, so a change board reads a high-risk change as doubly reviewed when it was not
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_a_missing_second_seat_verdict_is_stated
  - **Verified:** yes (2026-12-16)
- **AC4:** Given a delivered unit whose committed file carries no `Risk-class`, and another whose class is edited in the working tree after the commit, when the pack is written at that commit, then the first is listed under standard and named as carrying no recorded class, and the second is grouped by its committed class. Fails on: an unclassed unit dropped from the pack, or an uncommitted edit moving a change between groups
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_pack_risk_groups.py::RiskGroupTests::test_an_unknown_class_reads_standard_and_the_commit_decides
  - **Verified:** yes (2026-12-16)

## Summary

From CR0704 AC1. Probed 2026-12-16: `evidence_pack.build_pack` (delegated to by `release_cut.py evidence-pack`) lists changes in report order under one `## Changes` heading, each with one `Independent review:` line of every independent seat (`_independent_reviews`); it reads no `Risk-class` (`sdlc_md.RISK_CLASS_FIELD`). The second seat is the one `critic.hold_for_second_seat` and `critic.second_seat_owed` (US1154, Done) define. help/gate.md describes the pack and gains the grouping.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-11-17 | sdlc-studio | Created via `new` (deterministic) |
| 2026-12-16 | Claude Opus 5.5 (grooming, run 2 of D0732) | Groomed: criteria kept and restated in the US1438 form; premises re-probed; help/gate.md added to Affects; Points 5 kept |
