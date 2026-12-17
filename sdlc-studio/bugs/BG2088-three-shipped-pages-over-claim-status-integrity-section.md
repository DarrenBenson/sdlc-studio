# BG2088: Three shipped pages over-claim: status INTEGRITY section, upgrade exceptions, report dollars

> **Status:** Open
> **Severity:** Low
> **Points:** 2
> **Affects:** .claude/skills/sdlc-studio/scripts/help/status.md,.claude/skills/sdlc-studio/scripts/reference-upgrade.md,.claude/skills/sdlc-studio/scripts/tests/test_status_dashboard.py
> **Origin:** pre-existing (v1.4.0 to run 3)
> **Evidence:** BG2064 rejoinder, BG2044 and BG2071 verdicts
> **Created:** 2026-12-17
> **Created-by:** sdlc-studio file
> **Raised-by:** Claude (run 3 close); agent; v1
> **Raised-in-batch:** RUN-01MA0PHX - raised during the run, 2026-12-17T11:53:28Z

## Summary

help/status.md:285-292 says the dashboard gains an INTEGRITY section status.py has never printed (since v1.4.0) and contradicts its own line 268; reference-upgrade.md:57-58 says a legacy id 'does not lift it out' but omits the two exceptions changelog.d/BG2032.md names; the BG2071 fragment says the sprint-report template states dollars, but the template says priced tokens and has no dollars column.

## Reach

- .claude/skills/sdlc-studio/scripts/help/status.md
- .claude/skills/sdlc-studio/scripts/reference-upgrade.md
- .claude/skills/sdlc-studio/scripts/templates/sprint-report.md

## Steps to Reproduce

Read each page beside the code it describes.

## Proposed Fix

Correct each page and pin the corrected sentence with a test.

## Acceptance Criteria

- [ ] **AC1 (invariant)** Every sentence these pages state about a command's output is true of the command.
- [ ] **AC2** The behaviour described is corrected: help/status.md:285-292 says the dashboard gains an INTEGRITY section status.py has never printed (since v1.4.0) and contradicts its own line 268...
- [ ] **AC3** Following the recorded steps no longer reproduces the defect: Read each page beside the code it describes.
- [ ] **AC4** The proposed fix lands, pinned by a test: Correct each page and pin the corrected sentence with a test.

## Revision History

| Date | Author | Change |
| --- | --- | --- |
| 2026-12-17 | Claude (run 3 close) | Filed |
