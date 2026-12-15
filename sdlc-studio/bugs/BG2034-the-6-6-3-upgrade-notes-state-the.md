# BG2034: The 6.6.3 upgrade notes state the bug reach rule by filing date and miscount CR0787's items

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** docs/release-notes-v6.6.3.md, docs/existing-users.md, tools/tests/test_lean_release_cut_v663.py
> **Origin:** gap (US1447)
> **Evidence:** US1447 APPROVE (round 1), four [gap] findings
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01M9WQJZ - raised during the run, 2026-12-15T12:20:35Z

## Summary

US1447's APPROVE recorded four gaps in the 6.6.3 notes. The Upgrading from 6.6.2 paragraph (docs/release-notes-v6.6.3.md) and item 2 of From 6.6.2 to 6.6.3 (docs/existing-users.md) state the bug reach rule by filing time, the framing BG2013 removed, and omit the `conformance.adopt_after` remedy reference-upgrade.md names: an old-shape bug added after the upgrade is not judged, and a pre-upgrade bug given a ## Reach heading is. The shape sentence is unpinned, since `BOTH_SAY` in `tools/tests/test_lean_release_cut_v663.py` pins only the phrase filed before the upgrade. The notes say RUN-01M9T50K delivered all six of CR0787's items, where CR0787 numbers five and EP0409 delivers seven stories. Item 3 of the upgrade page omits that a top-risk-class bug still waits for its second seat (BG2017).

## Reach

- docs/release-notes-v6.6.3.md Upgrading from 6.6.2 and opening paragraph
- docs/existing-users.md From 6.6.2 to 6.6.3 items 2 and 3
- `tools/tests/test_lean_release_cut_v663.py` `BOTH_SAY`

## Steps to Reproduce

1. Read docs/release-notes-v6.6.3.md's Upgrading from 6.6.2 bold paragraph and docs/existing-users.md item 2 against `validate.py` `written_under_reach_rule` and `_under_reach_rule`.
2. Read the notes' opening paragraph against CR0787's numbered items.

## Proposed Fix

State the rule by shape with the `adopt_after` remedy on both pages, count CR0787's five items in seven stories, name the second seat in item 3, and pin the shape sentence in `test_lean_release_cut_v663.py`.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every 6.6.3 upgrade page states the bug reach rule as validate.py applies it, by shape with the `adopt_after` exemption
  - **Verify:** shell grep -q "keys on a bug's shape, not its date" docs/release-notes-v6.6.3.md && tr -s ' \n' ' ' < docs/existing-users.md | grep -q "keys on a bug's shape, not its date" && grep -q 'conformance.adopt_after' docs/existing-users.md
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The notes and the upgrade page say the rule keys on shape, not date, and name `conformance.adopt_after`, and the notes count CR0787's five items in seven stories
  - **Verify:** pytest tools/tests/test_lean_release_cut_v663.py::ReleaseCutTests::test_the_notes_and_pins_name_663
  - **Verified:** yes (2026-12-15)
- [ ] **AC3** Item 3 of From 6.6.2 to 6.6.3 says a top-risk-class bug still waits for its second seat
  - **Verify:** shell grep -q 'top-risk-class bug still waits for its second seat' docs/existing-users.md
  - **Verified:** yes (2026-12-15)

## Impact

An upgrading project reads a date rule the code does not apply and misses the remedy for a bug it wants exempt.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
