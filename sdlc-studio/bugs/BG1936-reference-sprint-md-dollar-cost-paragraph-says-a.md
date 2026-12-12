# BG1936: `reference-sprint.md` Dollar cost paragraph says a request-billed Copilot run drops the shared id's price, but a unit row follows its own harness

> **Status:** Fixed
> **Created:** 2026-12-11
> **Created-by:** sdlc-studio new
> **Raised-by:** Darren Benson; human; v1
> **Affects:** .claude/skills/sdlc-studio/reference-sprint.md, changelog.d/
> **Severity:** Low
> **Points:** 1

## Summary

Found by the BG1901 review. The Dollar cost paragraph in `reference-sprint.md` states the harness-billing caveat for the Dollar cost row. A unit row is priced by `_unit_harness`, the harness of that unit's own delegated records, so the sentence is true for the run row but reads as true for every row.

## Steps to Reproduce

Read the paragraph, then `sprint_report._unit_harness`.

## Proposed Fix

Reword the sentence to say which row follows the run's harness and which follows the unit's.

## Acceptance Criteria

- [ ] **AC1** The paragraph states that a unit row is priced by the harness of its own delegated records and the Dollar cost row by the run's
  - **Verify:** manual read the Dollar cost paragraph in reference-sprint.md and confirm it separates the run row from the unit row

## Impact

The reference tells an operator the wrong price rule for a unit row.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-11 | Darren Benson | Created via `new` (deterministic) |
