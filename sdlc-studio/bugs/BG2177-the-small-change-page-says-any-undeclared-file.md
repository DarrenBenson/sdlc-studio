# BG2177: The small-change page says any undeclared file rules a change out, and the check counts production files only

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-sprint.md, .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py, changelog.d/BG2177.md
> **Origin:** gap (US1048)
> **Evidence:** qa seat's goal judgement at the close of RUN-01MAESWE
> **Created:** 2026-12-22
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAESWE - raised during the run, 2026-12-22T21:30:37Z

## Summary

`reference-sprint.md` gives `outgrew-declaration` as files outside `Affects` changed since the base. The check, and US1048 AC5, count production files only. An undeclared test or document committed on the path does not rule the change out. The review brief names it only when the commit's subject or `Refs:` line names the unit, so one in a commit that names no unit is neither shown nor named, and the page does not say so.

## Reach

- .claude/skills/sdlc-studio/reference-sprint.md

## Steps to Reproduce

1. Start a small change on BG0001 and commit an undeclared `tests/test_app.py` and `README.md` under a message that names no unit.
2. Run `small_change.py check --unit BG0001`: it fits. `critic.py brief --unit BG0001` names neither file.

## Proposed Fix

Say on the page which files rule a change out, which the brief names, and which nothing shows.

## Acceptance Criteria

- [ ] **AC1 (invariant)** The page claims no check of an undeclared file that the path does not make
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_the_page_says_which_undeclared_files_are_caught
  - **Verified:** yes (2026-12-22)
- [ ] **AC2** The behaviour described is corrected: `reference-sprint.md` gives `outgrew-declaration` as files outside `Affects` changed since the base.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_the_page_says_which_undeclared_files_are_caught
  - **Verified:** yes (2026-12-22)
- [ ] **AC3** The proposed fix lands, pinned by a test: Say on the page which files rule a change out, which the brief names, and which nothing shows.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_small_change_disqualifiers.py::SmallChangeDisqualifierTests::test_the_page_says_which_undeclared_files_are_caught
  - **Verified:** yes (2026-12-22)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-22 | sdlc-studio | Filed |
| 2026-12-22 | Claude (v6.8 run 5) | Groomed: each criterion given its test |
| 2026-12-22 | Claude (v6.8 run 5) | Round 1 REJECT answered: the page says a file under `sdlc-studio/`, and one another unit of the commit declares, is not named, and the test runs each clause |
