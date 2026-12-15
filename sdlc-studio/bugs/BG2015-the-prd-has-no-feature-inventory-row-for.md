# BG2015: The PRD has no Feature Inventory row for whole-defect bug filing and understates the worklist plan

> **Status:** Fixed
> **Severity:** Low
> **Points:** 1
> **Affects:** sdlc-studio/prd.md
> **Origin:** gap (US1445)
> **Evidence:** RV0032 PRD-1, PRD-2 (re-checked at 97b10571f: 67569a9d9 changed only the annex row and revision rows)
> **Created:** 2026-12-15
> **Created-by:** sdlc-studio file
> **Raised-by:** sdlc-studio; agent; v1
> **Raised-in-batch:** none open - raised outside a delivery batch, 2026-12-15T11:25:38Z

## Summary

sdlc-studio/prd.md moved by one Environment Variables row (PATH) and the annex version since v6.6.2, while CR0787 shipped five user-facing capabilities with no Feature Inventory row: reach, invariant and origin on every filed bug (`file_finding.py` file, artifact.py new and batch); the bug-reach, bug-invariant and bug-origin errors in validate.py check; the operator summary's origin count; Reach-scoped review with the all-pre-existing REJECT counting as cover; and `command_audit.py` examples. The Validate row still reads as skill, instructions and seat hygiene checks, and the Command-surface audit row does not mention examples. The Handoff guide row says sprint plan --worklist RPTxxxx plans the remaining work, but since US1443 it plans only the Medium and higher items and needs --include-low for the Low ones; the core-loop paragraph does not state the next-run versus backlog split.

## Reach

- sdlc-studio/prd.md section 3 Feature Inventory (Bug tracking, Validate, Command-surface audit and Handoff guide rows)
- sdlc-studio/prd.md core-loop paragraph (lines 60-74)

## Steps to Reproduce

1. git diff v6.6.2..97b10571f -- sdlc-studio/prd.md: only the PATH row, the annex version and two changelog rows changed.
2. grep -n -E "invariant|include-low|bug-reach|bug-origin|examples" sdlc-studio/prd.md: only the PATH row matches.
3. Read the Handoff guide row in section 3 and the core-loop paragraph (around lines 60-74).

## Proposed Fix

Add one Feature Inventory row for whole-defect bug filing and its three validate rules (EP0409, US1440 to US1446, BG2013's shape rule and `adopt_after` exemption), add examples to the Command-surface audit row, amend the Handoff guide row to say the plan takes Medium and higher items and --include-low adds the Low ones, state the stop rule in the core-loop paragraph, and add a revision row.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every user-facing capability CR0787 shipped has a PRD Feature Inventory statement that matches what the tools do
  - **Verify:** shell grep '^| Whole-defect bug filing |' sdlc-studio/prd.md | grep 'bug-origin' | grep 'adopt_after' | grep 'all pre-existing covers the unit' | grep -q 'counts a run.s filed bugs by origin' && grep '^| Command-surface audit |' sdlc-studio/prd.md | grep -q 'command_audit.py examples' && grep '^| Handoff guide |' sdlc-studio/prd.md | grep -q 'include-low'
  - **Verified:** yes (2026-12-15)
- [ ] **AC2** The Feature Inventory has a row naming --reach, --invariant and --origin on the bug creators and the bug-reach, bug-invariant and bug-origin validate errors
  - **Verify:** manual read sdlc-studio/prd.md section 3: one row covers the three fields, their writers and the three validate errors with the shape rule and adopt_after exemption
- [ ] **AC3** The Command-surface audit row names `command_audit.py` examples
  - **Verify:** manual read the Command-surface audit row in sdlc-studio/prd.md
- [ ] **AC4** The Handoff guide row and the core-loop paragraph state that a worklist plan takes Medium and higher items and --include-low adds the Low ones
  - **Verify:** manual read the Handoff guide row and the core-loop paragraph in sdlc-studio/prd.md

## Impact

A reader of the PRD alone cannot learn that bugs carry reach, invariant and origin or that validate now errors on them, and expects a worklist plan to replan every handed-over item. No behaviour is wrong: help pages and --help text are correct.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-15 | sdlc-studio | Filed |
