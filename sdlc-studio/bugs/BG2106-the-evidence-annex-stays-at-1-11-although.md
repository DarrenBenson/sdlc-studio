# BG2106: The evidence annex stays at 1.11 although BG2094 added the `dollar_basis` envelope mark, which the Versioning rule says raises the minor version

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** .claude/skills/sdlc-studio/reference-evidence-schema.md, .claude/skills/sdlc-studio/scripts/sprint_report.py, .claude/skills/sdlc-studio/scripts/tests/test_cost_dollars_lead.py, .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_pack.py, .claude/skills/sdlc-studio/scripts/tests/test_report_trend_basis.py, .claude/skills/sdlc-studio/scripts/tests/test_sprint_report_review_yield.py, sdlc-studio/prd.md, sdlc-studio/trd.md, changelog.d/BG2106.md
> **Origin:** regression (BG2094)
> **Distinct-from:** BG2103, BG1844, BG1900
> **Created:** 2026-12-20
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** RUN-01MAAV49 - raised during the run, 2026-12-20T23:33:17Z

## Summary

reference-evidence-schema.md's Versioning section says a new envelope mark raises the annex minor version. 1.11 shipped in v6.7.0 (077e12f7e) without `dollar_basis`; BG2094 (9ed0a4c0b, in no tag yet) added the mark and BG2103 its row, with no bump, so a page stamped `evidence_schema` 1.11 may or may not carry the mark. Found by the qa review of BG2103 as pre-existing.

## Reach

- .claude/skills/sdlc-studio/reference-evidence-schema.md
- `.claude/skills/sdlc-studio/scripts/sprint_report.py`

## Steps to Reproduce

1. Read reference-evidence-schema.md's Versioning section.
2. `git log -S dollar_basis` shows BG2094 and BG2103 added the mark and its row with the version left at 1.11.

## Proposed Fix

Raise the annex and `sprint_report.EVIDENCE_SCHEMA_VERSION` to 1.12 with a version-history line naming `dollar_basis`, and update the tests that pin 1.11.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every envelope mark added since a released annex version is covered by a later annex version than the one that release shipped.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py
  - **Verified:** yes (2026-12-21)
- [ ] **AC2** AC2: The annex and `EVIDENCE_SCHEMA_VERSION` read 1.12, the version history names `dollar_basis`, and the annex tests pass.
  - **Verify:** pytest .claude/skills/sdlc-studio/scripts/tests/test_evidence_annex_report.py
  - **Verified:** yes (2026-12-21)

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-20 | sdlc-studio | Filed |
