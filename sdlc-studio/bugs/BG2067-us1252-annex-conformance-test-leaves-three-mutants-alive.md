# BG2067: US1252 annex-conformance test leaves three mutants alive: no-priority issue form, the no-delivery Changes row, conditional rows

> **Status:** Fixed
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, changelog.d/BG2067.md
> **Origin:** gap (US1252)
> **Evidence:** QA findings of sprint run RUN-01M9ZQN0 (non-blocking), each read against the code before filing
> **Created:** 2026-12-16
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude Opus 5.5; agent; run 2 of D0732
> **Raised-in-batch:** RUN-01M9ZQN0 - raised during the run, 2026-12-16T22:06:14Z

## Summary

`test_a_written_pack_conforms_to_the_annex` does not pin (R4) the no-priority known-issue form: `_issue_text` (`evidence_pack.py`:523-526) keeping empty parentheses still passes, though the annex states the parentheses are left out; (M5) the '## Changes' annex row, since the fixture always delivers units and never writes the no-delivery heading; (M11) that a conditional annex row is absent when its condition does not hold, so a conditional Written cell changed to 'always' passes.

## Reach

- `.claude/skills/sdlc-studio/scripts/evidence_pack.py`::`_issue_text`
- .claude/skills/sdlc-studio/reference-evidence-schema.md evidence pack heading
- `.claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py`

## Steps to Reproduce

1. Mutate _issue_text to f'{iid} ({priority})' always; run the test: passes.
2. Delete the '## Changes' row from reference-evidence-schema.md: passes.
3. Change a conditional Written cell to 'always': passes.

## Proposed Fix

Add an exact assertIn on the no-priority issue line, a no-delivery pack read against the annex, and a check that each conditional row is absent from a pack whose condition fails.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Each claim the annex's evidence-pack tables make (issue form, always-written rows, conditional rows) fails the conformance test when the pack contradicts it.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests
  - **Verified:** yes (2026-12-17)
- [ ] **AC2** Given an issue with no priority, when the pack is written, then its line has no parentheses, asserted exactly
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_an_issue_without_a_priority_has_no_parentheses
  - **Verified:** yes (2026-12-17)
- [ ] **AC3** Given a pack for a release that delivers no units, when it is read against the annex, then the Changes row's no-delivery form is checked
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_a_pack_with_no_delivery_conforms_to_the_annex
  - **Verified:** yes (2026-12-17)
- [ ] **AC4** Given a pack whose condition for a conditional row fails, when read against the annex, then the row is absent
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py::PackAnnexGapTests::test_conditional_rows_are_absent_when_their_condition_fails
  - **Verified:** yes (2026-12-17)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-16 | Claude Opus 5.5 | Filed |
